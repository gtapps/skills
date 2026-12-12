"""CLI adapters. Never interpret prompt text as shell syntax."""

import json
import subprocess
import uuid
from pathlib import Path

HARNESSES = ("codex", "grok", "copilot", "agy", "claude")


def agy_auto_available():
    restricted = Path("/proc/sys/kernel/apparmor_restrict_unprivileged_userns")
    if restricted.exists() and restricted.read_text().strip() == "1":
        return (
            subprocess.run(
                ["unshare", "-Ur", "true"], check=False, capture_output=True
            ).returncode
            == 0
        )
    return True


def command(req, prompt, sid, output):
    h = req["harness"]
    policy = req["permissions"]
    auto = policy == "auto"
    read = policy == "read-only"
    chat = policy == "chat"
    web = req.get("web", False)
    if chat and (h != "claude" or web):
        raise ValueError("tool-free chat requires Claude CLI without web")
    if h == "agy" and read:
        raise ValueError("agy cannot guarantee a read-only workspace")
    if web and h == "agy":
        raise ValueError("agy has no verified web enable switch")
    model, effort = req.get("model"), req.get("effort")
    args = [h]
    if h == "codex":
        args += ["exec"] + (["resume", sid] if sid else [])
    if model:
        args += ["--model", model]
    if effort:
        if h == "codex":
            args += ["-c", "model_reasoning_effort=" + json.dumps(effort)]
        else:
            args += ["--reasoning-effort" if h == "copilot" else "--effort", effort]
    schema = req.get("output_schema")
    if schema and h != "copilot":
        if h == "codex":
            args += ["--output-schema", schema]
        else:
            args += ["--json-schema", Path(schema).read_text()]
    if not sid and req.get("attachments"):
        if h not in ("codex", "copilot"):
            raise ValueError("attachments require codex or copilot")
        flag = "--image" if h == "codex" else "--attachment"
        for path in req["attachments"]:
            args += [flag, path]

    if h == "codex":
        args += ["--skip-git-repo-check", "--json", "-o", str(output)]
        if auto:
            if sid:
                args += [
                    "-c",
                    'approvals_reviewer="auto_review"',
                    "-c",
                    'approval_policy="on-request"',
                    "-c",
                    'sandbox_mode="workspace-write"',
                ]
            else:
                args += ["--approve-for-me"]
            args += ["-c", "sandbox_workspace_write.network_access=true"]
        if read:
            args += [
                "-c",
                'sandbox_mode="read-only"',
                "-c",
                'approval_policy="never"',
                "-c",
                "mcp_servers={}",
            ]
        if web:
            args += ["-c", 'web_search="live"']
        args += ["-"]
    elif h == "grok":
        args += [
            "--prompt-file",
            str(prompt),
            "--cwd",
            req["cwd"],
            "--output-format",
            "streaming-messages-json",
        ]
        if sid:
            args += ["--resume", sid]
        if auto:
            args += ["--permission-mode", "auto"]
        if read:
            args += [
                "--permission-mode",
                "dontAsk",
                "--deny",
                "Write(*)",
                "--deny",
                "Edit(*)",
            ]
        if web:
            args += ["--allow", "WebSearch", "--allow", "WebFetch"]
    elif h == "copilot":
        args += ["--no-ask-user", "--no-auto-update", "--output-format", "json"]
        if sid:
            args += ["--resume=" + sid]
        else:
            args += ["--session-id", str(uuid.uuid4())]
        if auto or read:
            args += ["--disable-builtin-mcps"]
        if auto:
            # Preserve the implementation workflow's established headless policy.
            # Assisted approval alone can deny build commands in print mode.
            args += ["--allow-all-tools", "--allow-all-urls"]
            for verb in (
                "commit",
                "push",
                "add",
                "tag",
                "reset",
                "checkout",
                "merge",
                "rebase",
            ):
                for suffix in ("", ":*"):
                    args += ["--deny-tool", f"shell(git {verb}{suffix})"]
            args += ["--deny-tool", "shell(gh:*)", "--deny-tool", "shell(gh)"]
        if read:
            args += ["--available-tools", "view", "grep", "glob"] + (
                ["web_fetch", "web_search"] if web else []
            )
        if web:
            args += [
                "--allow-tool",
                "web_fetch",
                "--allow-tool",
                "web_search",
                "--allow-all-urls",
            ]
        # The caller supplies any schema instructions. Never rewrite a prepared prompt.
        # Piped stdin avoids argv size and visibility limits.
    elif h == "agy":
        if auto:
            if not agy_auto_available():
                raise ValueError("agy auto unavailable: user namespaces restricted")
            args += ["--mode", "auto"]
        if sid:
            args += ["--conversation", sid]
        if req.get("raw"):
            args += ["--disable-slash-commands"]
        args += [
            "--output-format",
            "stream-json",
            "--print=" + prompt.read_bytes().decode(),
        ]
    else:
        args += ["-p", "--output-format", "stream-json", "--verbose"]
        if sid:
            args += ["--resume", sid]
        if req.get("raw") and not (read or chat):
            args += ["--disable-slash-commands"]
        if auto:
            args += ["--permission-mode", "auto"]
        if read or chat:
            tools = ["Read", "Grep", "Glob"] if read else []
            if web:
                tools.extend(["WebSearch", "WebFetch"])
            args += [
                "--permission-mode",
                "dontAsk",
                "--strict-mcp-config",
                "--disable-slash-commands",
                "--tools",
                ",".join(tools),
            ]
        if web:
            args += ["--allowedTools", "WebSearch", "WebFetch"]
    return args


def session_id(h, event):
    if h == "codex":
        return event.get("thread_id")
    if h == "agy":
        return event.get("conversation_id")
    if h == "copilot":
        return event.get("sessionId") or event.get("data", {}).get("sessionId")
    return event.get("session_id")


def answer(h, log, output, schema, policy):
    result = None
    with log.open() as stream:
        for line in stream:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict):
                continue
            kind = event.get("type") or event.get("event")
            if (
                h == "claude"
                and policy == "auto"
                and kind == "system"
                and event.get("subtype") == "init"
                and event.get("permissionMode") != "auto"
            ):
                raise ValueError("Claude did not enter auto mode")
            if (
                kind in ("turn.failed", "session.error")
                or event.get("is_error")
                or event.get("exitCode")
            ):
                raise ValueError("executor reported failure")
            if h == "copilot" and kind == "assistant.message":
                result = event["data"].get("content")
            elif kind == "result" and h == "agy":
                frame = event["result"]
                if frame["status"] != "SUCCESS":
                    raise ValueError("agy execution failed")
                result = frame.get("structured_output", frame.get("response"))
            elif kind == "result" and h in ("claude", "grok"):
                result = event.get("structured_output") if schema else None
                if result is None:
                    result = event.get("result") or event.get("text")
    if h == "codex" and output.exists():
        result = output.read_text()
    if isinstance(result, dict):
        return json.dumps(result)
    if not isinstance(result, str) or not result.strip():
        raise ValueError("missing final response")
    return result
