"""Portable filesystem operations for the plan scripts."""

import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path


def ages(run):
    now = time.time()

    def modified(name):
        try:
            return (run / name).stat().st_mtime
        except FileNotFoundError:
            return 0

    start = modified("prompt.md") or now
    last = max(modified("executor.log"), modified("stderr.log")) or now
    print(max(0, int(now - start)), max(0, int(now - last)))


def locked(bash, script, directory, *args):
    # Execute the heredoc with the original $0 and a canonical run directory.
    run = Path(directory).resolve(strict=True)
    with (run / "lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(f"Run locked: {run}", file=sys.stderr)
            sys.exit(2)
        os.set_inheritable(lock.fileno(), True)
        os.execv(
            bash,
            [bash, "-euo", "pipefail", "-c", sys.stdin.read(), script, str(run), *args],
        )


def evidence(worktree, base):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=worktree).decode()

    head = git("rev-parse", "--verify", "HEAD").strip()
    if not head:
        sys.exit("Missing worktree HEAD")
    touched = git("diff", "--name-only", "-z", base)
    others = git("ls-files", "-z", "--others", "--exclude-standard")
    files = set((touched + others).split("\0"))
    files.discard("")
    print(
        json.dumps(
            {
                "base_sha": base,
                "head_sha": head,
                "committed": head != base,
                "files_touched": sorted(files),
                "uncommitted": git("status", "--porcelain").rstrip("\n"),
            }
        )
    )


def render(wrapper, *args):
    keys = (
        "WORKTREE",
        "BRANCH",
        "BASE_SHA",
        "PLAN_SHA256",
        "RUN_DIR",
        "SIMPLIFY",
        "WAIT",
    )
    values = dict(zip(keys, args, strict=True))
    text = Path(wrapper).read_text(encoding="utf-8")
    sys.stdout.write(re.sub(r"{{(\w+)}}", lambda m: values[m[1]], text))


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "lock":
        locked(*args)
    elif action == "evidence":
        evidence(*args)
    elif action == "render":
        render(*args)
    elif action == "ages":
        ages(Path(args[0]))
    elif action == "resolve":
        print(Path(args[0]).resolve(strict=True))
    elif action == "sha256":
        print(hashlib.sha256(Path(args[0]).read_bytes()).hexdigest())
    else:
        sys.exit("Unknown plan operation")
