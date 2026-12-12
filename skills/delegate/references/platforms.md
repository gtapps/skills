# Delegation platforms

Claude Code orchestrates all five skills. Install the target CLI and authenticate it in the same environment as Claude Code. The shared runner needs Python 3.10+ and jsonschema. Plan workflows also use Bash 3.2+, Git and jq. Keep the skills, checkout, linked worktrees and private run directories on local filesystems with POSIX permissions, symlinks, advisory locks and atomic rename.

| Environment | Runner coverage | Harness coverage |
|---|---|---|
| Linux | Local offline regression suite and Ubuntu CI job | [Linux probes by CLI and policy](capabilities.md) |
| macOS arm64 and Intel | Separate [hosted runner jobs](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) with system Bash and synthetic CLIs | Live CLI availability and sandbox behavior unverified |
| WSL2 Ubuntu | Linux execution path, no WSL2 runner validation | Linux binaries required, live behavior unverified |

Check the current PR jobs for results. CI exercises adapters, session handling and shell workflows without credentials. It cannot certify a vendor sandbox or a live Claude Code workflow. Use only a policy the installed CLI supports. Stop on permission errors or fallback warnings. Never disable a sandbox or change to native access to get past a failure. AGY auto depends on the local sandbox and its startup handshake. AGY read-only is unsupported. Copilot auto grants broad access. Grok's effective auto mode remains unconfirmed.

## macOS

Install Git (Command Line Tools), Python 3.10+ and jq. For example, with Homebrew on either architecture use `brew install python jq`. Use a virtual environment for jsonschema.

```bash
python3 -m venv "$HOME/.venvs/delegate"
source "$HOME/.venvs/delegate/bin/activate"
python3 -m pip install jsonschema
```

Launch Claude Code from that environment. Ensure its Bash and Monitor commands see the same Python, jq and CLI paths. System Bash is sufficient. No GNU coreutils or standalone flock utility is needed.

## WSL2 Ubuntu

Confirm version 2 with `wsl -l -v` in PowerShell. Inside Ubuntu 22.04 or newer, run `sudo apt update && sudo apt install git jq python3 python3-jsonschema`. Install Claude Code and each delegate inside Ubuntu. Avoid Windows executables or wrappers that cross the process boundary. Keep HOME, plans, Git metadata and worktrees under the [Linux filesystem](https://learn.microsoft.com/en-us/windows/wsl/filesystems), for example `~/src`. Avoid `/mnt/c`, shared and network mounts where mode bits, case handling, symlinks and lock behavior can differ. Keep WSL running through completion. After a shutdown inspect [status and recovery](status.md) before resuming.

## Verify the installation

Run `/delegate doctor` from the target checkout. It checks versions and creates a temporary lock and symlink under the run root. A successful probe does not establish cross-process exclusion, authentication or auto approval. From the skills repository run `python3 -B -m unittest discover -v -s skills/delegate/tests` for offline execution, lock contention, termination and recovery checks on the system temporary filesystem.
