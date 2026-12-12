#!/usr/bin/env python3
"""Single-turn execution. Claude Code owns fan-out and workflow continuation."""

import sys

sys.dont_write_bytecode = True

import argparse
import fcntl
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
from pathlib import Path

from drivers import HARNESSES, agy_auto_available, answer, command, session_id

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
        run = Path(tempfile.mkdtemp(prefix=a.harness + "-", dir=folder))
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


def remember(run, sid):
    if not isinstance(sid, str) or not re.fullmatch(
        r"[a-zA-Z0-9][a-zA-Z0-9_.:-]*", sid
    ):
        raise ValueError("invalid native session id")
    path = run / "session.txt"
    if path.exists() and path.read_text().strip() != sid:
        raise ValueError("unexpected session change")
    write(path, sid + "\n")


def execute(req, turn, sid):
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
    with prompt.open() as inp, log.open("w") as stdout, err.open("w") as stderr:
        child = subprocess.Popen(
            args,
            cwd=req["cwd"],
            env=env,
            start_new_session=True,
            stdin=inp if h in ("codex", "claude", "copilot") else subprocess.DEVNULL,
            stdout=stdout,
            stderr=stderr,
        )
        try:
            if "--session-id" in args:
                remember(run, args[args.index("--session-id") + 1])
            stalled = False
            with log.open("rb") as events:
                while True:
                    exited = child.poll() is not None
                    if not sid:
                        for line in iter(events.readline, b""):
                            if not line.endswith(b"\n"):
                                events.seek(events.tell() - len(line))
                                break
                            try:
                                e = json.loads(line)
                            except ValueError:
                                continue
                            if isinstance(e, dict):
                                sid = session_id(h, e)
                                if sid:
                                    remember(run, sid)
                                    break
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
    if child.returncode:
        raise subprocess.CalledProcessError(child.returncode, h)
    if req["permissions"] == "auto" and re.search(
        r"auto.{0,50}(unavailable|not available|disabled|not supported)|continuing in the default mode",
        err.read_text(),
        re.IGNORECASE,
    ):
        raise ValueError("CLI reported auto mode unavailable")
    return answer(h, log, out, req.get("output_schema"), req["permissions"])


def begin(run, req, follow):
    state = run / "execution.json"
    old = load(state) if state.exists() else {}
    if old.get("status") == "running":
        raise ValueError("turn is still marked running, inspect status before recovery")
    if bool(old) != bool(follow):
        raise ValueError("supply a follow-up only for an existing run")
    sid = (run / "session.txt").read_text().strip() if follow else None
    if follow:
        remember(run, sid)
    prompt = (follow or Path(req["prompt_file"])).read_bytes().decode()
    if not prompt.strip():
        raise ValueError("empty prompt")
    n = old.get("turn", 0) + 1
    turn = run / "turns" / f"{n:03}"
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
        "log_file": str(turn / "executor.log"),
    }
    write(state, meta)
    return turn, meta, sid


def dispatch(a):
    request = a.request.resolve()
    run = request.parent
    if request.name != "request.json":
        raise ValueError("expected <run>/request.json")
    with (run / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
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
            turn, meta, sid = begin(run, req, a.follow)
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
                response = execute(req, turn, sid)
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
        import importlib.util

        print(
            "agy auto namespace check:", "passed" if agy_auto_available() else "blocked"
        )
        print("jsonschema:", bool(importlib.util.find_spec("jsonschema")))
        for h in HARNESSES:
            path = shutil.which(h)
            version = (
                subprocess.run(
                    [path, "--version"],
                    check=False,
                    capture_output=True,
                    text=True,
                    timeout=15,
                ).stdout.strip()
                if path
                else "missing"
            )
            print(h, path, version)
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
