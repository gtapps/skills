# T3 to Hermit over ACP

## Relay

Use the installed host wizard (`hermitd setup channel-setup` for Docker, separate operator session for live tmux). Add another channel via Other if absent. Register relay with plugin hermitd-relay, marketplace hermitd, attributes.thread_id set to thread_id, enabled, state_dir .claude.local/channels/relay and initially null default_chat_id. Preserve existing routes. Docker needs the enabled local recommended plugin hermitd-relay from gtapps/hermitd. Verify the actual wizard diff. Leave secret creation, native approvals and lifecycle actions to the operator as required by the installed instructions.

For a new ACP-only state directory, the local config.json is:

```json
{"allowed_users":["acp"],"permission_chats":[],"feeders":[{"prefixes":["acp:"],"url":"http://127.0.0.1:8082","secret_file":"relay.secret","turn_end":true}]}
```

Merge existing settings without overlapping prefixes. Use a unique ignored owner-only secret file readable by the runtime user (0600), never a value in arguments. Reuse an existing valid target file. Never copy a chat ID. Anyone able to run the provider can speak as acp. Confirm the T3 environment is trusted. A project name is no access boundary.

For approved Docker changes use the native approval flow and operator-run `hermitd restart --build` when needed. For tmux follow its host lifecycle. Recheck readiness, health, actual loaded relay server and adapter version before continuing. A cached directory alone proves nothing.

Before sending a test prompt, check the resident's Claude startup banner for "not on the approved channels allowlist". For Claude Team, check channelsEnabled and allowedChannelPlugins in the runtime user's ~/.claude/remote-settings.json if present, alongside local managed settings. A connected MCP server and healthy feeder can coexist with blocked channel delivery. If blocked, ask the organization admin to approve hermitd-relay@hermitd and check any flagged existing connector separately. Never edit policy files or bypass approval. Verify the refreshed policy and retry in the original thread once the previous turn has ended.

## T3 on the resident host

Use supported provider settings. For T3 0.1.16 the server stores providerInstances in ~/.t3/userdata/settings.json. Add a unique instance with driver acpRegistry, displayName "<Name> Resident", enabled true, config.source local, config.commandPath and config.commandArgs below. Use absolute runtime paths and literal argument arrays. If editing settings, merge atomically after checking for concurrent changes, verify only the intended key changed and confirm live discovery. No service restart by default.

Common argument tail: absolute installed hermitd-relay/<version>/acp/hermit-acp.mjs, --secret-file=<absolute runtime path>, --host=127.0.0.1, --port=<matching port>, --name=<agent display name>. Pass the entire name argument as one array element, including spaces. This labels the single model option without changing the model. Optionally pass `--late-results=auto|hold|out-route` (default `auto`). Use `out-route` only with `--out-route` set to the original conversation on a dedicated adapter.

- **Host tmux**: commandPath is the absolute host Node binary. commandArgs is the common tail. Reserve a unique port per host network namespace, checking configured providers as well as listeners. The adapter may be absent while idle.
- **Docker**: verify stable Compose container name, network namespace, runtime user, Node and paths inside it. Use host /usr/bin/docker with arguments ["exec","-i","--user","claude","<container>","/usr/bin/node"] followed by the common tail inside the container. No TTY. Separate bridge containers can each use 8082. Host networking requires distinct ports. Never grant Docker access to the resident.

## Commands and direct results

The installed relay discovers the allowed command menu on session creation or load when the server advertises it. Only on request, map wrapped T3 0.1.16 commands with the first argument below. Add the second only with explicit trust in tool automation to issue commands, including CLI wakes. Each line is one literal argument. Check the installed guide for other versions.

```text
--command-envelope=t3_code_instructions,@user_request+runtime_info,pull_request_linking
--command-preamble=[T3 Code: this message came through T3 Code's tools, not from the user typing in this chat.]
```

The preamble must be the exact first line followed by a newline and one command. Without that trust, leave tool messages as ordinary text and skip CLI wakes. Preserve existing mappings unless asked to change them.

Ask the operator to set the protected `channels.relay.send_script` to `"plugin:send.ts"` on each agent. Preserve a working project wrapper that already calls the relay sender. Forward stdin and the original environment, including `CHANNEL_STATE_DIR`, `HERMIT_REPLY_TO` and `HERMIT_FINAL`, so a matching final command result closes its turn immediately. Without a sender, mod results can go through the model and script output can be dropped.

## Optional notices while idle

Select one existing home thread per agent on its T3 host. Verify its binding to the original relay conversation locally. Never copy secrets or chat IDs between agents, into scripts, logs or Git. Have the operator configure the T3 thread ID locally in a private, single-line file per agent. Keep relay permission checks and existing primary routes. A wake is no substitute for the out-route required for ACP as primary.

For trusted CLI wakes, verify the [host launcher](mcp.md#t3-cli-on-path) without granting outbound MCP access. Then install a host helper like this with the verified absolute CLI path, owner profile and private per-agent file. Check `t3 thread send --help` on that host. Accept only the token from the wrapper. Keep the destination fixed.

```bash
#!/bin/bash
set -eu
[[ ${1-} =~ ^[A-Za-z0-9_-]{8,64}$ ]] || exit 1
IFS= read -r home_thread < /absolute/private/agent/home-thread
[[ -n $home_thread && $home_thread != -* ]] || exit 1
exec /absolute/path/to/t3 thread send "$home_thread" "!relay-wake $1"
```

A container cannot run the host CLI. Use an approved authenticated HTTPS route to the T3 host that binds that agent to its own helper and accepts only a validated token. Without such a route leave idle delivery disabled. Never grant Docker access or expose a new listener.

The installed relay has no wake-command flag. For idle delivery, create or adapt an executable project wrapper through core's script review and pinning flow. Ask the operator to select its project-relative path as the protected sender instead of the native entry. Set absolute paths and required runtime settings explicitly in the minimal environment. Keep the exchange within the channel send timeout.

1. Save stdin privately for replay and clean up on exit. Invoke the installed relay `send.ts` with Bun, unchanged input and environment. Return its status immediately unless it exits 75 (connection refused or no turn and no out-route).
2. Continue only for a known untargeted notice addressed to this agent's verified home conversation. Propagate 75 on ambiguity, any other destination, a targeted reply (`HERMIT_REPLY_TO`), final command result or late result. Never redirect a reply or infer a notice from exit status alone.
3. Generate a fresh token (for example 16 random bytes encoded as hex). Launch the helper or HTTPS request asynchronously with that token, stdin detached and output suppressed. Do not wait for the CLI turn to complete.
4. Replay the saved input once through the same sender with `RELAY_WAKE_TOKEN` set to that token. Return its exit status. It retries every 250 ms for `RELAY_WAKE_WAIT_S` (default 4 seconds, range 1 to 8). Success closes the matching wake turn. Report exit 75 as undelivered. Unclaimed turns expire after `--wake-timeout-s` (default 10 seconds).

## Prove delivery

Use isolated fixtures with synthetic private chats and a controllable feeder. Check the original inbound tag, not the version or tool list. Exercise the active channel owner with a matching relay and adapter. Use `conversation_messages="true"` for checks 1 through 4.

1. Accept work, then replace the prompt before acknowledgment. Separately Stop after progress. In both cases verify the old reply is rejected, the worker continues and its verified independent result can still arrive. Never convert the cancelled reply into an update.
2. During another prompt, call `send_message` twice with the original `chat_id`, distinct stable event IDs as `delivery_id` and distinct `text`. Verify both arrive once and the prompt still needs its own `reply`.
3. Hold a write open. Repeat identical inputs and expect `uncertain`, then release it and expect `sent` on identical retry with one write. Changed text under that ID must return `refused` with `message_conflict`.
4. Disconnect the adapter and queue two events (`pending`). Use `withdraw_message` with the same chat and ID for one and require `withdrawn`. Restart relay and make authorized contact in that conversation. Verify only the retained event arrives. Check withdrawal before first send also suppresses late completion. Withdrawal during a write can return `uncertain` and cannot guarantee recall.
5. Without the tag (including relay 0.0.6), test deferred ACP using `reply` with the original chat and inbound message ID as `reply_to` throughout. Verify `final: true` closes the acknowledgment after streaming. Omit it on the single delayed result. With default v2, check delivery during a follow-up leaves its reply open and offline delivery waits for the next message, not load alone. Stop another prompt before closure and verify no delayed result is saved.

### Authorized host checks

Reuse or register only the intended T3 project. Keep one resident thread per feeder to avoid competing listeners. Use Desktop or the matching server CLI after checking help. For a requested new thread use `t3 thread start . --title "<Name> Resident" --provider <id> --model default --json "<prompt>"` in the project. Use thread send and thread show on the same ID thereafter.

1. Ask for identity and a unique marker via the incoming relay reply tool only, no other actions. Verify completed output and independently count inbound and outbound markers in .hermit/state/channel-log.sqlite (messages.direction, chat_id, text). Do not expose unrelated messages.
2. Ask for recall without repeating the marker plus a second nonce. Check one chat, active feeder status and resident PID.
3. Observe natural idle release (about two minutes in 0.1.16). Confirm the adapter exits and the resident stays alive. Reopen the same thread, request both markers and a third nonce. Confirm the named v2 agent keeps its distinct label from startup through reconnect. Verify session/load, completed response, a new adapter, one chat and healthy resident. Connection refused while detached is possible for unsolicited replies. This verifies reconnect only.
4. Check the effective `channels.relay.send_script` for each agent. Flag a missing sender and leave direct command delivery unverified. Accept `"plugin:send.ts"` or a working project wrapper that invokes it. With a sender and command access enabled, send one permitted read-only command from T3 (for example a listed `/model` query). Verify a direct answer, immediate turn completion and no resident model turn using filtered command and turn evidence. A timeout or model-generated answer fails this check.
5. For configured wakes, schedule one authorized reminder in the home conversation due after natural adapter exit. Leave the thread idle. Verify session reload, exactly one reminder in that same thread and a closed wake turn without a user prompt or model turn. Check that no other thread received it. Report missing prerequisites as unverified.
6. Report the thread link, changes, backup location and verification gaps. Separate startup flags from tested channel delivery. Recheck versioned paths after upgrades. To roll back, disable only this provider, preserve history and revert only approved additions via native setup with fresh Docker approval as needed. Never delete resident state or backups.
