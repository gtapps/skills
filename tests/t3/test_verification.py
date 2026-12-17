import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


VERIFY = Path(__file__).resolve().parents[2] / "skills/t3-worktree-ship/scripts/verify.py"
HEADING = "## Closing verification\n"
PLAN = HEADING + "```bash\ntest -f ready\n```\n"


class Verification(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "checkout"
        self.root.mkdir()
        self.plan = self.root.parent / "plan.md"
        self.git("init", "-q")
        self.git("commit", "--allow-empty", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD")
        (self.root / "ready").touch()

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
             "-c", "commit.gpgsign=false", *args], cwd=self.root, text=True
        ).strip()

    def check(self, text=PLAN, *, ok=False, digest=None, base=None):
        self.plan.write_text(text)
        result = subprocess.run(
            [sys.executable, str(VERIFY), str(self.plan),
             digest or hashlib.sha256(text.encode()).hexdigest(),
             str(self.root), base or self.base, "--implementation-only"],
            capture_output=True, text=True
        )
        self.assertEqual(result.returncode == 0, ok, result)
        return result.stdout

    def test_check_plan_never_executes(self):
        plan = PLAN.replace("test -f ready", "touch sentinel")
        for extra, expected in [("", 0), ("```text\noutput\n```\n", 1)]:
            self.plan.write_text(plan + extra)
            result = subprocess.run(
                [sys.executable, str(VERIFY), "--check-plan", str(self.plan)],
                cwd=self.root, capture_output=True
            )
            self.assertEqual(result.returncode, expected, result)
            self.assertFalse((self.root / "sentinel").exists())

    def test_untracked(self):
        output = self.check(ok=True)
        self.assertEqual(json.loads(output.splitlines()[0])["files"], ["ready"])
        self.assertIn("0  test -f ready", output)

    def test_reject_staged_commit_and_empty(self):
        self.git("add", "ready")
        self.check()
        self.git("commit", "-qm", "unexpected")
        self.check()
        self.check(base=self.git("rev-parse", "HEAD"))

    def test_failures(self):
        self.check(base="a" * 40)
        self.check(digest="0" * 64)
        self.assertIn("1  false", self.check(PLAN.replace("test -f ready", "false\ntrue")))

    def test_reject_before_execution(self):
        sentinel = "```bash\ntouch sentinel\n```\n"
        for text in ("", HEADING + "```\n```", HEADING + "## Live gates\n" + sentinel,
                     HEADING + sentinel[:-4], HEADING + sentinel * 2, PLAN + HEADING + sentinel,
                     HEADING + "```\n```\n" + sentinel):
            with self.subTest(text=text):
                self.check(text)
                self.assertFalse((self.root / "sentinel").exists())
