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
PROC = Path("/proc")


class Unverified(Exception):
    """Only fixed, non-sensitive diagnostic messages belong here."""


def runtime(config, index):
    args = config["commandArgs"]
    command = config["commandPath"]
    if index == 0 and command.startswith("/") and command.endswith("/node"):
        return None
    if (command == DOCKER and index == 6 and args[:4] == ["exec", "-i", "--user", "claude"]
            and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", args[4]) and args[5] == "/usr/bin/node"):
        return args[4]
    raise Unverified("unsupported invocation")


def output(*args):
    return subprocess.check_output(args, timeout=10, stderr=subprocess.DEVNULL, text=True)


def native_feeder(args):
    def option(key):
        values = [arg.removeprefix(key) for arg in args if arg.startswith(key)]
        if len(values) != 1 or not values[0]:
            raise Unverified("expected one secret file, host and port")
        return values[0]

    secret = Path(option("--secret-file="))
    if not secret.is_absolute():
        raise Unverified("expected absolute secret file path")
    url = f"http://{option('--host=')}:{option('--port=')}"
    return secret, url


def owns_feeder(pid, secret, url):
    proc = PROC / pid
    if not (proc / "ns/mnt").samefile(PROC / "self/ns/mnt"):
        return False
    # Match the relay's state directory and feeder without opening the secret.
    env = (proc / "environ").read_bytes().split(b"\0")
    state = next((os.fsdecode(e.split(b"=", 1)[1]) for e in env
                  if e.startswith(b"RELAY_STATE_DIR=")), None)
    if not state or not Path(state).is_absolute() or Path(state) != secret.parent:
        return False
    config = json.loads((secret.parent / "config.json").read_bytes(), object_pairs_hook=unique)
    return any("acp:" in f["prefixes"] and f["url"].rstrip("/") == url
               and secret.parent / f["secret_file"] == secret for f in config["feeders"])


def running_version(container, root, args):
    if container:
        rows = output(DOCKER, "top", container, "-eo", "pid,comm,args")
    else:
        feeder = native_feeder(args)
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
        if not container and not owns_feeder(fields[0], *feeder):
            continue
        versions.append(match[1])
    if len(versions) != 1:
        raise Unverified("multiple matching relays" if versions else "no matching relay")
    version = versions[0]
    target = f"{root}{version}/acp/hermit-acp.mjs"
    if container:
        output(DOCKER, "exec", "--user", "claude", container, "/usr/bin/test", "-f", target)
        output(DOCKER, "exec", "--user", "claude", container, "/usr/bin/test", "-r", target)
    elif not Path(target).is_file() or not os.access(target, os.R_OK):
        raise Unverified("missing or unreadable adapter")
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
    checked = 0
    for name, provider in sorted(settings["providerInstances"].items()):
        if selected and name not in selected:
            continue
        config = provider.get("config") or {}
        args = config.get("commandArgs", [])
        if "hermit-acp.mjs" not in str(args):
            continue
        pending.discard(name)
        if provider.get("enabled") is False:
            print(json.dumps(name), "disabled")
            if selected:
                blocked = True
            continue
        try:
            if (provider.get("driver") != "acpRegistry" or config.get("source") != "local"
                    or provider.get("enabled") is not True or not isinstance(args, list)):
                raise Unverified("unsupported provider")
            index, = [i for i, arg in enumerate(args) if "hermit-acp.mjs" in arg]
            match = ADAPTER.fullmatch(args[index])
            if not match or ".." in Path(args[index]).parts:
                raise Unverified("unsupported path")
            root, old = match.groups()
            live = running_version(runtime(config, index), root, args)
        except Unverified as error:
            print(json.dumps(name), "unverified:", error)
            blocked = True
            continue
        except (KeyError, ValueError, OSError, subprocess.SubprocessError, TypeError, AttributeError):
            print(json.dumps(name), "unverified: check runtime access and provider or feeder configuration")
            blocked = True
            continue
        checked += 1
        print(json.dumps(name), "configured", old, "running", live)
        if selected and live != selected[name]:
            print(json.dumps(name), "running version differs from requested", selected[name])
            blocked = True
            continue
        if old != live:
            changed = True
            args[index] = f"{root}{live}/acp/hermit-acp.mjs"
    for name in sorted(pending):
        print(json.dumps(name), "no matching relay provider")
    if not checked:
        print("No active relay adapters verified")
        return 2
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
