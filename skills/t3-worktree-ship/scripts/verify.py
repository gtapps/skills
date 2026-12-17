"""Inspect a checkout and run the closing commands of a trusted, frozen plan."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


def commands(text):
    rows = []
    fence = None
    section = found = block = False
    for line in text.splitlines():
        if fence:
            if re.fullmatch(r" {0,3}" + fence + r"[ \t]*", line):
                fence = None
            elif section and line.strip() and not line.lstrip().startswith("#"):
                rows.append(line)
            continue
        if re.match(r"^ {0,3}#{1,2}(?:\s|$)", line):
            section = line.rstrip() == "## Closing verification"
            if section and found:
                raise ValueError("duplicate Closing verification")
            found |= section
        match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)", line)
        if match:
            marker, language = match.groups()
            if section and (block or marker != "```" or language.strip() not in ("", "sh", "bash", "shell")):
                raise ValueError("expected one shell block")
            block |= section
            fence = marker[0] + "{%d,}" % len(marker)
    if fence or not rows:
        raise ValueError("missing, empty or unclosed verification block")
    return rows


def evidence(root, base):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root).decode(errors="surrogateescape")

    if Path(git("rev-parse", "--show-toplevel").rstrip("\n")).resolve() != root:
        raise ValueError("expected worktree root")
    if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", base):
        raise ValueError("expected full base SHA")
    git("rev-parse", "--verify", base + "^{commit}")
    changed = git("diff", "--name-only", "-z", base, "--")
    others = git("ls-files", "-z", "--others", "--exclude-standard")
    return dict(base=base, head=git("rev-parse", "HEAD").strip(),
                staged=git("diff", "--cached", "--name-only", "-z").split("\0")[:-1],
                files=sorted(set((changed + others).split("\0")) - {""}),
                status=git("status", "--porcelain"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("digest", nargs="?")
    parser.add_argument("checkout", type=Path, nargs="?")
    parser.add_argument("base", nargs="?")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--implementation-only", action="store_true")
    mode.add_argument("--check-plan", action="store_true", help="validate syntax without execution")
    args = parser.parse_args()
    data = args.plan.read_bytes()
    if args.check_plan:
        if args.digest is not None:
            parser.error("--check-plan takes only the plan path")
        commands(data.decode())
        return 0
    if args.base is None:
        parser.error("verification requires digest, checkout and base")
    root = args.checkout.resolve()
    if hashlib.sha256(data).hexdigest() != args.digest:
        raise ValueError("plan digest mismatch")
    rows = commands(data.decode())

    def inspect():
        state = evidence(root, args.base)
        print(json.dumps(state), flush=True)
        if args.implementation_only and (
            state["head"] != args.base or state["staged"] or not state["files"]
        ):
            raise ValueError("expected unstaged implementation changes only")

    inspect()
    failed = False
    for row in rows:
        rc = subprocess.run(["bash", "-c", row], cwd=root, stdin=subprocess.DEVNULL).returncode
        print(f"{rc}  {row}", flush=True)
        failed |= rc != 0
    inspect()
    return int(failed)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
