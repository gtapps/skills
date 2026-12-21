"""Audit T3 relay adapters on Linux and reconcile explicitly selected providers."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

VERSION = r"[0-9]+\.[0-9]+\.[0-9]+"
ADAPTER = re.compile(rf"(/[^\s]+/hermitd-relay/)({VERSION})/acp/hermit-acp\.mjs")
DOCKER = "/usr/bin/docker"


def runtime(config, index):
    args = config["commandArgs"]
    command = config["commandPath"]
    if index == 0 and command.startswith("/") and command.endswith("/node"):
        return None
    if (command == DOCKER and index == 6 and args[:4] == ["exec", "-i", "--user", "claude"]
            and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", args[4]) and args[5] == "/usr/bin/node"):
        return args[4]
    raise ValueError("unsupported invocation")


def output(*args):
    return subprocess.check_output(args, timeout=10, stderr=subprocess.DEVNULL, text=True)


def running_version(container, root):
    if container:
        rows = output(DOCKER, "top", container, "-eo", "pid,comm,args")
    else:
        rows = output("/usr/bin/ps", "-ww", "-u", str(os.getuid()), "-o", "pid,comm,args")
    server = re.compile(rf"{re.escape(root)}({VERSION})/server\.ts")
    versions = []
    for row in rows.splitlines():
        fields = row.split()
        if len(fields) != 4 or fields[1] != "bun" or Path(fields[2]).name != "bun":
            continue
        match = server.fullmatch(fields[3])
        if not match:
            continue
        if not container and not Path(f"/proc/{fields[0]}/ns/mnt").samefile("/proc/self/ns/mnt"):
            continue
        versions.append(match[1])
    version, = versions  # Never guess between residents sharing a cache.
    target = f"{root}{version}/acp/hermit-acp.mjs"
    if container:
        output(DOCKER, "exec", "--user", "claude", container, "/usr/bin/test", "-f", target)
        output(DOCKER, "exec", "--user", "claude", container, "/usr/bin/test", "-r", target)
    elif not Path(target).is_file() or not os.access(target, os.R_OK):
        raise ValueError("missing adapter")
    return version


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


def save(path, original, settings):
    data = (json.dumps(settings, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
    tmp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    staged = Path(tmp.name)
    try:
        with tmp:
            tmp.write(data)
        if path.is_symlink() or path.read_bytes() != original:
            raise ValueError("settings changed")
        os.replace(staged, path)
        if path.read_bytes() != data:
            raise ValueError("write conflict")
    finally:
        staged.unlink(missing_ok=True)


def reconcile(path, selected):
    if path.is_symlink() or not path.is_file() or path.stat().st_uid != os.getuid():
        raise ValueError("unsafe settings")
    original = path.read_bytes()
    settings = json.loads(original, object_pairs_hook=unique)
    pending = set(selected)
    changed = False
    blocked = False
    for name, provider in sorted(settings["providerInstances"].items()):
        if selected and name not in selected:
            continue
        config = provider.get("config") or {}
        args = config.get("commandArgs", [])
        if "hermit-acp.mjs" not in str(args):
            continue
        pending.discard(name)
        try:
            if (provider.get("driver") != "acpRegistry" or config.get("source") != "local"
                    or provider.get("enabled") is not True or not isinstance(args, list)):
                raise ValueError("unsupported provider")
            index, = [i for i, arg in enumerate(args) if "hermit-acp.mjs" in arg]
            match = ADAPTER.fullmatch(args[index])
            if not match or ".." in Path(args[index]).parts:
                raise ValueError("unsupported path")
            root, old = match.groups()
            live = running_version(runtime(config, index), root)
            if selected and live != selected[name]:
                raise ValueError("unexpected version")
        except (KeyError, ValueError, OSError, subprocess.SubprocessError, TypeError):
            print(json.dumps(name), "unverified")
            blocked = True
            continue
        print(json.dumps(name), "configured", old, "running", live)
        if old != live:
            changed = True
            args[index] = f"{root}{live}/acp/hermit-acp.mjs"
    if pending or blocked:
        return 2
    if not changed:
        return 0
    if not selected:
        return 1
    save(path, original, settings)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["audit", "update"])
    parser.add_argument("--settings", type=Path, default=Path.home() / ".t3/userdata/settings.json")
    parser.add_argument("--target", action="append", default=[], metavar="ID=VERSION")
    args = parser.parse_args()
    targets = {}
    for spec in args.target:
        name, _, version = spec.partition("=")
        if not name or name in targets or not re.fullmatch(VERSION, version):
            parser.error("expected unique ID=VERSION targets")
        targets[name] = version
    if bool(targets) != (args.mode == "update"):
        parser.error("only update requires and accepts targets")
    try:
        return reconcile(args.settings, targets)
    except (ValueError, KeyError, TypeError, AttributeError, OSError):
        parser.exit(2, "Cannot verify settings. Inspect the file before retrying.\n")


if __name__ == "__main__":
    raise SystemExit(main())
