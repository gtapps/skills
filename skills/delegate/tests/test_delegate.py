"""Offline regression suite. The five executables are synthetic, never paid clients."""

import concurrent.futures
import fcntl
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

D = Path(__file__).resolve().parents[1]
P = D.parent / "delegate-plan/scripts"
R = D.parent / "delegate-plan-review/scripts"
EXE = [sys.executable, str(D / "scripts/delegate.py")]

FAKE = r"""#!/usr/bin/env python3
import json, os, sys, time
from pathlib import Path
h = Path(sys.argv[0]).name
a = sys.argv[1:]
def option(key):
    return a[a.index(key)+1]
def event(**kw):
    print(json.dumps(kw), flush=True)
if h == "grok":
    text = Path(option("--prompt-file")).read_text()
elif h=="agy" and "--input-format" in a:
    if os.getenv("DOWNGRADE"):
        print("warning: --mode auto is not available",file=sys.stderr,flush=True)
    event(event="init",conversation_id="conversation")
    text=json.loads(sys.stdin.readline())["message"]["content"]
elif h=="agy":
    text = next(x.split("=",1)[1] for x in a if x.startswith("--print="))
else:
    text = sys.stdin.read()
Path(os.environ["HOME"], h+".argv").write_text(json.dumps(a))
if text != "no-id":
    thread = option("resume") if "resume" in a else "thread"
    if text=="changed":
        thread="wrong"
    event(type="system",thread_id=thread,session_id="session",conversation_id="conversation")
if text == "orphan":
    Path("child").write_text(str(os.getpid()))
    while not Path("release").exists():
        time.sleep(.05)
if text == "interrupt":
    time.sleep(20)
if text == "auth":
    print("not signed in",file=sys.stderr)
    sys.exit(7)
if text == "empty":
    sys.exit()
if text == "fallback":
    print("auto mode unavailable",file=sys.stderr)
if text == "bad":
    event(type="result",is_error=True,result="bad")
    sys.exit()
if "required by this schema" in text or "REQUIRED FINAL MESSAGE" in text or "--output-schema" in a or "--json-schema" in a:
    if "broken" in text:
        text = "{}"
    else:
        text = json.dumps(dict(status="done",stop_reason=None,blocked_command=None,steps=[],
                               closing_verification=[],files_touched=[],notes="ok"))
if h=="codex":
    Path(option("-o")).write_text(text)
elif h=="agy":
    event(event="result",result=dict(response=text,status="SUCCESS"))
elif h=="copilot":
    event(type="assistant.message",data=dict(content=text))
    event(type="result",sessionId=option("--session-id") if "--session-id" in a else next(x.split("=",1)[1] for x in a if x.startswith("--resume=")))
elif h=="grok" and "--json-schema" in a:
    event(type="result",structured_output=json.loads(text))
else:
    event(type="result",result=text)
"""


class Suite(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cwd = self.root / "test tree"
        self.cwd.mkdir()
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        for h in ("codex", "grok", "copilot", "claude", "agy"):
            f = bin_dir / h
            f.write_text(FAKE)
            f.chmod(0o700)
        self.env = dict(
            os.environ,
            HOME=str(self.root),
            XDG_CONFIG_HOME=str(self.root / ".config"),
            PATH=f"{bin_dir}:/usr/bin:/bin",
            DELEGATE_DIR=str(D),
        )
        self.prompt = self.root / "prompt"
        self.prompt.write_text("Exact multiline\n$(touch never) '$HOME' \n")

    def call(self, *args, fail=False):
        r = subprocess.run(
            args,
            cwd=self.cwd,
            env=self.env,
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(bool(r.returncode), fail, (r.returncode, r.stdout, r.stderr))
        return r.stdout.strip()

    def prepare(self, h="codex", *flags):
        return Path(self.call(*EXE, "prepare", h, self.prompt, *flags))

    def test_roundtrip(self):
        def run(h):
            req = self.prepare(
                h,
                "--permissions",
                "native" if h == "agy" else "read-only",
                "--model",
                "test",
                "--effort",
                "low",
                "--name",
                "topic",
            )
            self.call(*EXE, "run", req)
            first = req.parent / "turns/001/response.md"
            self.assertEqual(first.read_text(), self.prompt.read_text())
            follow = req.parent / "next"
            follow.write_text("next")
            self.call(*EXE, "run", req, "--follow", follow)
            self.assertEqual((req.parent / "turns/002/response.md").read_text(), "next")
            args = json.loads((self.root / (h + ".argv")).read_text())
            sid = (req.parent / "session.txt").read_text().strip()
            self.assertTrue(any(sid in arg for arg in args))
            self.assertIn("test", args)
            self.assertEqual(first.read_text(), self.prompt.read_text())
            self.assertEqual(req.parent.stat().st_mode & 0o077, 0)

        with concurrent.futures.ThreadPoolExecutor(5) as pool:
            list(pool.map(run, ["codex", "grok", "copilot", "agy", "claude"]))
        self.assertFalse((self.cwd / "never").exists())
        self.assertEqual(len(self.call(*EXE, "sessions").splitlines()), 5)

    def test_stale_and_failures(self):
        for h, failure in zip(
            ("codex", "grok", "copilot", "claude"), ("empty", "auth", "empty", "bad")
        ):
            req = self.prepare(h)
            self.call(*EXE, "run", req)
            follow = self.root / "follow"
            follow.write_text(failure)
            self.call(*EXE, "run", req, "--follow", follow, fail=True)
            meta = json.loads((req.parent / "execution.json").read_text())
            self.assertNotIn("response_file", meta)
            self.assertEqual(meta["status"], "failed")

    def test_policy_and_validation(self):
        req = self.prepare("agy")
        self.call(*EXE, "run", req, fail=True)
        self.assertFalse((self.root / "agy.argv").exists())
        self.prompt.write_text("fallback")
        req = self.prepare("claude", "--permissions", "auto")
        self.call(*EXE, "run", req, fail=True)
        req = self.prepare()
        req.write_text(
            json.dumps(dict(json.loads(req.read_text()), extra="--anything"))
        )
        self.call(*EXE, "run", req, fail=True)
        self.assertFalse((self.root / "codex.argv").exists())

    def test_lock(self):
        req = self.prepare()
        with (req.parent / "lock").open("a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            self.call(*EXE, "run", req, fail=True)
        self.assertFalse((req.parent / "execution.json").exists())

    def test_interrupt(self):
        self.prompt.write_text("interrupt")
        req = self.prepare()
        with subprocess.Popen(
            [*EXE, "run", req], cwd=self.cwd, env=self.env, stdout=subprocess.PIPE
        ) as p:
            for _ in range(100):
                if (req.parent / "session.txt").exists():
                    break
                time.sleep(0.05)
            p.send_signal(signal.SIGTERM)
            stdout, _ = p.communicate(timeout=6)
            self.assertIn(b"exit=143", stdout)

    def test_orphan_recovery_requires_child_exit(self):
        self.prompt.write_text("orphan")
        req = self.prepare()
        recover = [*EXE, "run", req, "--recover", "--turn", "1"]
        with subprocess.Popen([*EXE, "run", req], cwd=self.cwd, env=self.env) as proc:
            try:
                for _ in range(120):
                    if (req.parent / "session.txt").exists():
                        break
                    time.sleep(0.05)
                self.assertTrue((self.cwd / "child").exists())
                proc.kill()
                proc.wait(timeout=3)
                self.call(*recover, fail=True)
            finally:
                (self.cwd / "release").touch()
        self.call(*recover[:-1], "2", fail=True)
        self.call(*recover)
        self.call(*recover, fail=True)
        self.assertEqual(
            json.loads((req.parent / "execution.json").read_text())["exit_code"], 137
        )
        self.prompt.write_text("continued")
        self.call(*EXE, "run", req, "--follow", self.prompt)

    def test_resume_rejects_mismatched_or_missing_id(self):
        req = self.prepare()
        self.call(*EXE, "run", req)
        for text in ("changed", "no-id"):
            self.prompt.write_text(text)
            self.call(*EXE, "run", req, "--follow", self.prompt, fail=True)
            self.assertEqual((req.parent / "session.txt").read_text().strip(), "thread")
            self.assertNotIn(
                "response_file", json.loads((req.parent / "execution.json").read_text())
            )

    def test_agy_startup_guard(self):
        req = self.prepare("agy", "--permissions", "auto")
        self.env["DOWNGRADE"] = "1"
        self.call(*EXE, "run", req, fail=True)
        self.assertFalse((self.root / "agy.argv").exists())
        del self.env["DOWNGRADE"]
        req = self.prepare("agy", "--permissions", "auto")
        self.call(*EXE, "run", req)
        self.assertEqual(
            (req.parent / "turns/001/response.md").read_text(), self.prompt.read_text()
        )
        self.assertNotIn(self.prompt.read_text(), (self.root / "agy.argv").read_text())

    def test_workflow_config(self):
        config = self.root / ".config/delegate"
        config.mkdir(parents=True)
        (config / "config.json").write_text(
            '{"codex":{"model":"shared","effort":"low"}}'
        )
        cfg = config.parent / "delegate-plan"
        cfg.mkdir()
        (cfg / "config.json").write_text('{"codex":{"model":null}}')
        self.assertEqual(json.loads(self.prepare().read_text())["model"], "shared")
        req = self.prepare("codex", "--workflow", P.parent, "--effort", "high")
        self.assertIsNone(json.loads(req.read_text())["model"])
        self.assertEqual(json.loads(req.read_text())["effort"], "high")

    def test_agent_ticket(self):
        req = self.prepare("claude", "--backend", "agent")
        ticket = json.loads(self.call(*EXE, "run", req))
        self.assertEqual(ticket["turn"], 1)
        self.call(
            *EXE,
            "run",
            req,
            "--reply",
            self.prompt,
            "--turn",
            "2",
            "--agent-id",
            "abc",
            fail=True,
        )
        self.call(
            *EXE, "run", req, "--reply", self.prompt, "--turn", "1", "--agent-id", "abc"
        )
        next_ticket = json.loads(self.call(*EXE, "run", req, "--follow", self.prompt))
        self.assertEqual(next_ticket["agent_id"], "abc")
        self.call(*EXE, "run", req, "--failed", "--turn", "2", fail=True)

    def test_review_pipeline(self):
        for h in ("codex", "grok", "copilot", "claude"):
            req = Path(self.call("bash", R / "prepare.sh", h, self.prompt))
            data = json.loads(req.read_text())
            self.assertEqual(data["permissions"], "read-only")
            self.assertEqual(
                Path(data["prompt_file"]).read_text(),
                (R.parent / "prompt.md").read_text() + self.prompt.read_text(),
            )
            if h != "claude":
                self.call(*EXE, "run", req)
        self.call("bash", R / "prepare.sh", "agy", self.prompt, fail=True)
        self.assertIn(
            "delegate-plan-review", (D.parent / "plan-pipeline/SKILL.md").read_text()
        )

    def test_import_legacy(self):
        run = self.root / "legacy-run"
        run.mkdir()
        (run / "freeze.json").write_text(
            json.dumps(
                {
                    "executor": "codex",
                    "model": "frozen",
                    "effort": "low",
                    "worktree": str(self.cwd),
                    "run_dir": str(run),
                    "resumes": 0,
                    "max_resumes": 2,
                }
            )
        )
        for k, v in {
            "session.txt": "legacy-id",
            "git.json": "{}",
            "prompt.md": "original",
            "executor.log": "original log",
            "result.json": "old result",
        }.items():
            (run / k).write_text(v)
        self.call("bash", P / "import_legacy.sh", run)
        self.call("bash", P / "import_legacy.sh", run, fail=True)
        self.call("bash", P / "resume.sh", run)
        self.call(*EXE, "run", run / "request.json", "--follow", run / "follow.md")
        self.assertIn("legacy-id", json.loads((self.root / "codex.argv").read_text()))
        self.assertEqual((run / "legacy/result.json").read_text(), "old result")
        self.assertEqual((run / "legacy/executor.log").read_text(), "original log")

    def test_large_prompt_and_options(self):
        self.prompt.write_text("Z" * 200000)
        req = self.prepare("copilot", "--web", "--attachment", self.prompt)
        self.call(*EXE, "run", req)
        args = json.loads((self.root / "copilot.argv").read_text())
        self.assertIn("--attachment", args)
        self.assertIn("web_fetch", args)
        self.assertNotIn("--allow-all-tools", args)
        self.assertEqual(
            (req.parent / "turns/001/response.md").read_text(), self.prompt.read_text()
        )
        req = self.prepare("codex", "--web", "--attachment", self.prompt)
        self.call(*EXE, "run", req)
        args = json.loads((self.root / "codex.argv").read_text())
        self.assertIn("--image", args)
        self.assertIn('web_search="live"', args)

    def test_missing_and_invalid_sessions(self):
        req = self.prepare()
        self.call(*EXE, "run", req)
        sid = req.parent / "session.txt"
        sid.unlink()
        self.call(*EXE, "run", req, "--follow", self.prompt, fail=True)
        sid.write_text("--last")
        self.call(*EXE, "run", req, "--follow", self.prompt, fail=True)
        self.assertFalse((req.parent / "turns/002").exists())

    def test_stall_marker(self):
        req = self.prepare()
        code = (
            "import sys; sys.path.insert(0,sys.argv.pop(1)); import delegate; "
            "delegate.STALL=0; sys.exit(delegate.main())"
        )
        out = self.call(sys.executable, "-B", "-c", code, D / "scripts", "run", req)
        self.assertEqual(out.count("DELEGATE_STALL"), 1)
        self.assertEqual(out.count("DELEGATE_DONE"), 1)

    def test_plan_and_ship_evidence(self):
        self.call("git", "init", "-q")
        self.call(
            "git",
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "--allow-empty",
            "-qm",
            "fixture",
        )
        self.prompt.write_text(
            "## Steps\nAdd ready\n## Closing verification\n```bash\ntest -f ready\n```\n"
        )
        for h in ("codex", "grok", "copilot"):
            run = Path(self.call("bash", P / "setup_run.sh", h, self.prompt))
            req = run / "request.json"
            self.call(*EXE, "run", req)
            (self.cwd / "ready").touch()
            self.call("bash", P / "evidence.sh", run)
            self.assertEqual(
                json.loads((run / "git.json").read_text())["files_touched"], ["ready"]
            )
            self.assertEqual(
                json.loads((run / "result.json").read_text())["status"], "done"
            )
            self.assertIn("0  test", self.call("bash", P / "verify.sh", run))
            self.assertIn("finished", self.call("bash", P / "status.sh", run))
            self.call("bash", P / "resume.sh", run, "broken")
            follow = (run / "follow.md").read_text()
            self.assertEqual(self.call("bash", P / "resume.sh", run, "broken"), "2")
            self.call("bash", P / "resume.sh", run, "wrong", fail=True)
            self.assertEqual((run / "follow.md").read_text(), follow)
            self.assertTrue((run / "turns/001/git.json").exists())
            self.assertEqual(
                json.loads((run / "freeze.json").read_text())["resumes"], 1
            )
            self.call(*EXE, "run", req, "--follow", run / "follow.md", fail=True)
            self.call("bash", P / "evidence.sh", run)
            self.assertFalse((run / "result.json").exists())
            self.call(
                *EXE,
                "run",
                req,
                "--follow",
                run / "follow.md",
                "--turn",
                "2",
                fail=True,
            )
            self.call("bash", P / "resume.sh", run, "continue")
            self.call(*EXE, "run", req, "--follow", run / "follow.md")
            self.call("bash", P / "resume.sh", run, fail=True)
        self.assertIn(
            "scripts/verify.sh", (D.parent / "delegate-ship/SKILL.md").read_text()
        )


if __name__ == "__main__":
    unittest.main()
