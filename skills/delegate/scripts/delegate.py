#!/usr/bin/env python3
"""Single-turn execution. Claude Code owns fan-out and workflow continuation."""

import sys

sys.dont_write_bytecode = True

import argparse
import fcntl
import json
import os
import platform
import re
import shutil
import signal
import subprocess
import tempfile
import time
from pathlib import Path

from drivers import HARNESSES, answer, command, session_id

ROOT = Path(__file__).resolve().parents[1]
RUNS = Path.home() / ".claude/delegate-runs"
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
STALL = 600


def load(path):
    return json.loads(path.read_text())


def write(path, value):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        f.write(value if isinstance(value, str) else json.dumps(value, indent=2) + "\n")
    os.replace(f.name, path)


def validate(value, schema):
    import jsonschema

    spec = load(schema)

    # Never fetch remote references from a caller-provided schema.
    def check(node):
        if isinstance(node, dict):
            for k, v in node.items():
                if k in ("$ref", "$dynamicRef", "$recursiveRef") and not str(
                    v
                ).startswith("#"):
                    raise ValueError("only local schema references are allowed")
                check(v)
        elif isinstance(node, list):
            for item in node:
                check(item)

    check(spec)
    validator = jsonschema.Draft7Validator
    validator.check_schema(spec)
    err = next(validator(spec).iter_errors(value), None)
    if err:
        raise ValueError(f"{schema.name}: {err.message[:200]}")


def settings(h, workflow=None):
    opts = {}
    for folder in [ROOT] + ([workflow] if workflow else []):
        for path in [folder / "config.json", CONFIG / folder.name / "config.json"]:
            if path.exists():
                opts.update(load(path).get(h, {}))
    return {k: opts.get(k) for k in ("model", "effort")}


def check_request(req, resume=False):
    validate(req, ROOT / "schemas/request.schema.json")
    if not Path(req["cwd"]).is_dir():
        raise ValueError("missing working directory")
    if req["backend"] == "agent":
        if (
            req["harness"] != "claude"
            or req["permissions"] not in ("native", "read-only")
            or req.get("web")
            or req.get("attachments")
        ):
            raise ValueError(
                "Claude agent supports inherited permissions or Plan review only"
            )
        if req.get("effort") not in (None, "low", "medium", "high", "xhigh", "max"):
            raise ValueError("unsupported agent effort")
    if resume:
        return
    for path in [req["prompt_file"], *req.get("attachments", [])]:
        if not Path(path).is_file():
            raise ValueError(f"missing input: {path}")


def prepare(a):
    req = settings(a.harness, a.workflow)
    for k in ("model", "effort", "name"):
        if getattr(a, k) is not None:
            req[k] = getattr(a, k)
    if a.run_dir:
        run = a.run_dir.resolve()
        run.mkdir(mode=0o700, parents=True, exist_ok=True)
    else:
        folder = RUNS / "sessions"
        folder.mkdir(parents=True, exist_ok=True)
        run = Path(tempfile.mkdtemp(prefix=a.harness + "-", dir=folder)).resolve()
    req.update(
        version=1,
        harness=a.harness,
        cwd=str(a.cwd.resolve()),
        run_dir=str(run),
        backend=a.backend,
        permissions=a.permissions,
        prompt_file=str(a.prompt.resolve()),
        web=a.web,
        raw=a.raw,
        attachments=[str(p.resolve()) for p in a.attachment],
    )
    if a.schema:
        req["output_schema"] = str(a.schema.resolve())
    check_request(req)
    request = run / "request.json"
    with request.open("x") as f:
        json.dump(req, f, indent=2)
    print(request)


def validate_id(sid):
    if not isinstance(sid, str) or not re.fullmatch(
        r"[a-zA-Z0-9][a-zA-Z0-9_.:-]*", sid
    ):
        raise ValueError("invalid native session id")


def remember(run, sid):
    validate_id(sid)
    path = run / "session.txt"
    if path.exists():
        if path.read_text().strip() != sid:
            raise ValueError("unexpected session change")
    else:
        write(path, sid + "\n")


def check_auto(stderr):
    if re.search(
        r"auto.{0,50}(unavailable|not available|disabled|not supported)|continuing in the default mode",
        stderr.read_text(),
        re.IGNORECASE,
    ):
        raise ValueError("CLI reported auto mode unavailable")


def frames(events, exited):
    while line := events.readline():
        if not exited and not line.endswith(b"\n"):
            events.seek(-len(line), os.SEEK_CUR)
            break
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            yield event


def execute(req, turn, sid, lock):
    h = req["harness"]
    run = turn.parents[1]
    prompt = turn / "prompt.md"
    out = turn / "last.txt"
    args = command(req, prompt, sid, out)
    log = turn / "executor.log"
    err = turn / "stderr.log"
    env = os.environ.copy()
    if h == "copilot" and req["permissions"] == "read-only":
        env.pop("COPILOT_ALLOW_ALL", None)
        env.pop("COPILOT_ASSISTED_APPROVAL", None)
    handshake = h == "agy" and req["permissions"] == "auto"
    with prompt.open("rb") as inp, log.open("w") as stdout, err.open("w") as stderr:
        stdin = inp if h in ("codex", "claude", "copilot") else subprocess.DEVNULL
        child = subprocess.Popen(
            args,
            cwd=req["cwd"],
            env=env,
            start_new_session=True,
            stdin=subprocess.PIPE if handshake else stdin,
            # Keep the lease if the supervisor is killed before the executor exits.
            pass_fds=(lock.fileno(),),
            stdout=stdout,
            stderr=stderr,
        )
        try:
            if "--session-id" in args:
                remember(run, args[args.index("--session-id") + 1])
            observed = None
            stalled = False
            with log.open("rb") as events:
                while True:
                    exited = child.poll() is not None
                    for event in frames(events, exited):
                        reported = session_id(h, event)
                        if reported and reported != observed:
                            remember(run, reported)
                            observed = reported
                        if handshake and event.get("event") == "init":
                            # AGY reports a downgrade on stderr before init. Only AGY
                            # itself runs under the right application security profile.
                            check_auto(err)
                            if not reported:
                                raise ValueError("missing AGY conversation ID")
                            message = {
                                "event": "user",
                                "message": {"content": inp.read().decode()},
                            }
                            child.stdin.write((json.dumps(message) + "\n").encode())
                            child.stdin.close()
                            handshake = False
                    if exited:
                        break
                    age = int(
                        time.time() - max(log.stat().st_mtime, err.stat().st_mtime)
                    )
                    if age >= STALL and not stalled:
                        print(
                            f"DELEGATE_STALL executor={h} idle={age}s log={log}",
                            flush=True,
                        )
                    stalled = age >= STALL
                    time.sleep(0.25)
        finally:
            if child.poll() is None:
                os.killpg(child.pid, signal.SIGTERM)
                try:
                    child.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGKILL)
                    child.wait()
            if child.stdin:
                child.stdin.close()
    if child.returncode:
        raise subprocess.CalledProcessError(child.returncode, h)
    if req["permissions"] == "auto":
        check_auto(err)
    if handshake or (sid and not observed):
        raise ValueError("CLI did not confirm the requested session")
    return answer(h, log, out, req.get("output_schema"), req["permissions"])


def begin(run, req, follow, expected_turn):
    state = run / "execution.json"
    old = load(state) if state.exists() else {}
    if old.get("status") == "running":
        raise ValueError("turn is still marked running, inspect status before recovery")
    if bool(old) != bool(follow):
        raise ValueError("supply a follow-up only for an existing run")
    sid = (run / "session.txt").read_text().strip() if follow else None
    if follow:
        validate_id(sid)
        if old.get("session_id", sid) != sid:
            raise ValueError("saved session differs from last turn")
    prompt = (follow or Path(req["prompt_file"])).read_bytes().decode()
    if not prompt.strip():
        raise ValueError("empty prompt")
    n = old.get("turn", 0) + 1
    if expected_turn is not None and n != expected_turn:
        raise ValueError("unexpected turn, inspect the current run")
    turn = run / "turns" / f"{n:03}"
    if turn.exists():
        # A kill before publishing the running marker cannot have launched a child.
        turn.rename(turn.with_name(f"{turn.name}.incomplete-{time.time_ns()}"))
    turn.mkdir(parents=True)
    write(turn / "prompt.md", prompt)
    if not follow:
        if req.get("output_schema"):
            schema = run / "frozen.schema.json"
            write(schema, load(Path(req["output_schema"])))
            req["output_schema"] = str(schema)
        req["prompt_file"] = str(turn / "prompt.md")
        write(run / "delegate.json", req)
    for filename in ("executor.log", "stderr.log"):
        (turn / filename).touch()
        link = run / filename
        if link.is_symlink():
            link.unlink()
        if not link.exists():
            link.symlink_to(turn / filename)
    meta = {
        "version": 1,
        "harness": req["harness"],
        "turn": n,
        "started": time.time(),
        "status": "running",
        "leased": req["backend"] == "cli",
        "log_file": str(turn / "executor.log"),
    }
    write(state, meta)
    return turn, meta, sid


def recover(run, expected_turn):
    req = load(run / "delegate.json")
    meta = load(run / "execution.json")
    if (
        req["backend"] != "cli"
        or meta["status"] != "running"
        or meta["turn"] != expected_turn
        or not meta.get("leased")
    ):
        raise ValueError("no matching abandoned CLI turn")
    turn = run / "turns" / f"{expected_turn:03}"
    saved = turn / "execution.json"
    if saved.exists():
        meta = load(saved)
    else:
        meta.update(
            status="failed",
            exit_code=137,
            error="abandoned executor",
            duration_seconds=max(0, time.time() - meta["started"]),
        )
        write(saved, meta)
    write(run / "execution.json", meta)
    print(run / "execution.json")
    return 0


def dispatch(a):
    request = a.request.resolve()
    run = request.parent
    if request.name != "request.json":
        raise ValueError("expected <run>/request.json")
    with (run / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if a.recover:
            return recover(run, a.turn)
        finishing_agent = bool(a.reply or a.failed)
        resume = bool(a.follow) or finishing_agent
        req = load(run / "delegate.json" if resume else request)
        check_request(req, resume)
        if str(run) != req["run_dir"]:
            raise ValueError("request must live in its run directory")
        agent = req["backend"] == "agent"
        if finishing_agent:
            meta = load(run / "execution.json")
            if not agent or meta["status"] != "running" or meta["turn"] != a.turn:
                raise ValueError("no matching pending agent turn")
            turn = Path(meta["log_file"]).parent
        else:
            turn, meta, sid = begin(run, req, a.follow, a.turn)
            if agent:
                print(
                    json.dumps(
                        dict(
                            req,
                            prompt_file=str(turn / "prompt.md"),
                            turn=meta["turn"],
                            agent_id=sid,
                        )
                    )
                )
                return 0
        rc = 1
        try:
            if a.failed:
                raise ValueError("agent failed")
            if agent:
                remember(run, a.agent_id)
                response = a.reply.read_text()
            else:
                response = execute(req, turn, sid, lock)
            if not response.strip():
                raise ValueError("empty response")
            write(turn / "raw.md", response)
            if req.get("output_schema"):
                parsed = json.loads(
                    re.sub(r"^\x60{3}(?:json)?\s*|\s*\x60{3}$", "", response.strip())
                )
                validate(parsed, Path(req["output_schema"]))
                response = json.dumps(parsed, indent=2)
            result = turn / "response.md"
            write(result, response)
            meta["response_file"] = str(result)
            rc = 0
        except KeyboardInterrupt:
            rc = 143
        except subprocess.CalledProcessError as e:
            rc = e.returncode if e.returncode > 0 else 128 - e.returncode
            meta["error"] = f"CLI exit {rc}, see {turn}/stderr.log"
        except Exception as e:  # noqa: BLE001 - record adapter failures before returning to Monitor
            meta["error"] = str(e)
        meta.update(
            status="completed" if rc == 0 else "failed",
            exit_code=rc,
            duration_seconds=round(time.time() - meta["started"], 2),
        )
        if (run / "session.txt").exists():
            meta["session_id"] = (run / "session.txt").read_text().strip()
        validate(meta, ROOT / "schemas/result.schema.json")
        write(turn / "execution.json", meta)
        write(run / "execution.json", meta)
        if "error" in meta:
            print(meta["error"], file=sys.stderr)
        print(
            f"DELEGATE_DONE executor={req['harness']} exit={rc} result={run}/execution.json"
        )
        return rc


def doctor():
    system = platform.system()
    release = platform.release()
    wsl = system == "Linux" and "microsoft" in release.lower()
    print("platform:", system, release, platform.machine(), "WSL" if wsl else "")
    print("python:", platform.python_version(), sys.executable, "(requires 3.10+)")
    try:
        from jsonschema import Draft7Validator

        print("jsonschema:", Draft7Validator.__name__)
    except ImportError as exc:
        print("jsonschema: unavailable", exc)
    print("runs:", RUNS.resolve())
    if wsl:
        print("WSL: use Linux CLIs and a Linux filesystem for home and worktrees")
        for path in (RUNS.resolve(), Path.cwd()):
            if re.match(r"^/mnt/[a-z]/", str(path)):
                print("warning: possible Windows drive:", path)
    try:
        RUNS.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=RUNS) as tmp:
            root = Path(tmp)
            with (root / "lock").open("a") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                (root / "link").symlink_to("lock")
                (root / "link").replace(root / "moved")
                if not (root / "moved").samefile(root / "lock"):
                    raise OSError("symlink mismatch")
        print("run filesystem: flock, symlink and rename OK")
    except OSError as exc:
        print("run filesystem: failed", exc)
    print("agy auto: checked at launch via CLI handshake")
    for tool in ("git", "bash", "jq", *HARNESSES):
        path = shutil.which(tool)
        if not path:
            print(tool, "missing")
            continue
        try:
            result = subprocess.run(
                [path, "--version"],
                check=False,
                capture_output=True,
                text=True,
                errors="replace",
                timeout=15,
            )
            version = (result.stdout or result.stderr).strip().splitlines()
            print(
                tool,
                path,
                version[0] if version else "unknown",
                "exit",
                result.returncode,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            print(tool, path, "version unavailable", exc)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("harness", choices=HARNESSES)
    p.add_argument("prompt", type=Path)
    p.add_argument("--permissions", default="read-only")
    p.add_argument("--backend", default="cli")
    p.add_argument("--cwd", type=Path, default=Path.cwd())
    for k in ("workflow", "schema", "run-dir"):
        p.add_argument("--" + k, type=Path)
    for k in ("model", "effort", "name"):
        p.add_argument("--" + k)
    p.add_argument("--raw", action="store_true")
    p.add_argument("--web", action="store_true")
    p.add_argument("--attachment", type=Path, action="append", default=[])
    p = sub.add_parser("run")
    p.add_argument("request", type=Path)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--follow", type=Path)
    group.add_argument("--reply", type=Path)
    group.add_argument("--recover", action="store_true")
    group.add_argument("--failed", action="store_true")
    p.add_argument("--turn", type=int)
    p.add_argument("--agent-id")
    sub.add_parser("doctor")
    p = sub.add_parser("status", aliases=["sessions"])
    p.add_argument("run", nargs="?", type=Path)
    a = parser.parse_args()
    if a.action == "prepare":
        prepare(a)
    elif a.action == "run":
        return dispatch(a)
    elif a.action == "doctor":
        doctor()
    else:
        paths = [a.run / "delegate.json"] if a.run else RUNS.glob("**/delegate.json")
        for path in paths:
            req = load(path)
            state_path = path.parent / "execution.json"
            if not state_path.exists() and not a.run:
                continue
            state = load(state_path)
            print(
                json.dumps(
                    dict(
                        state,
                        run_dir=req["run_dir"],
                        cwd=req["cwd"],
                        name=req.get("name"),
                    )
                )
            )


def interrupt(*_):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    try:
        sys.exit(main())
    except (
        ValueError,
        KeyError,
        OSError,
        ImportError,
        subprocess.SubprocessError,
    ) as error:
        print(f"delegate: {error}", file=sys.stderr)
        sys.exit(2)
