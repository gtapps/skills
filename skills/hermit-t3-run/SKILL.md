---
name: hermit-t3-run
description: Route an authorized Hermit resident assignment to T3 over external MCP and monitor it through hermitd. Requires t3-delegate and hermitd task and watch skills.
---

# Run T3 work from a Hermit

Only the resident routes work. Stay at the launch root. Use this route only when resident ownership and T3 dispatch are authorized. Stop on conflicting ownership or mandatory helper rules. Reuse the existing task or follow /hermitd:task intake through card and record creation only. T3 is the sole dispatch for this assignment. Follow task rules for decisions and closure. Keep the original record, card, requester and reply target with the resident. Use task notes in the open record, never direct file edits. Workers cannot route, decide, close or deliver.

Follow [t3-delegate](../t3-delegate/SKILL.md) for dispatch and completion. Preserve project helper eligibility and checkout rules, including isolation for writers and a worktree of its own for each issue investigation. Stop on missing authority or controls. Never substitute providers, models, options or permissions.

Before dispatch record a distinct clientRequestId, environment, project, verified checkout/base and requested settings per assignment. Launch via t3_thread_launch. On an uncertain reply reconcile using the same clientRequestId and identical request. Save the returned threadId, link and runId and confirm the actual checkout and settings before accepting work. Track each run independently.

## Local observation

Use /hermitd:watch only with explicit host CLI owner authority. Verify the Monitor and poll shells resolve trusted t3 and jq binaries and the same local T3 environment, project and exact thread as MCP. Test the projection against MCP first. Never put credentials in commands.

For linked-environment threads, skip the local CLI watch. Start one authorized background subagent per run with the recorded environmentId, launch-returned threadId and that run’s runId from launch or t3_thread_send. Never resolve by title. Repeat bounded t3_thread_wait calls with untilDelegatedWorkSettled: true until settled or blocked. Return one line identifying the run and outcome to wake the resident. On wake, reconcile through MCP below. If the waiter is unavailable or lost, including after a restart, check MCP, disclose the gap and use the foreground fallback until coverage is restored. Otherwise, do not assign a model to wait.

If the CLI or watch is unavailable or unreliable, disclose the gap. While the turn is open, cycle through outstanding runs using the bounded foreground MCP waits and reconciliation below. If waits are unavailable or disallowed, report monitoring unavailable. Foreground waits cannot wake the resident. Promise monitoring only after confirming coverage.

During ad-hoc registration use the generated watch ID and this stream command. Raw checks run only once. Replace both example literals before registration. Accept only a full match of `[A-Za-z0-9][A-Za-z0-9:._-]*` for the verified thread ID. Bind it inside the check so no caller variables need to survive.

```sh
.hermit/bin/hermitd-run watch-poll adhoc-1744460400-a3f2 --every 1m -- 'thread_id=mcp:launch:example; t3 thread show "$thread_id" --messages 0 --json | jq -ce '\''.thread | {status, latestRunId, pendingRequestCount}'\'''
```

Record watch ID and Monitor task ID against the run. Confirm registration and check MCP immediately to cover races. Treat initial output, changes and recovery as hints only. Silence proves nothing. On failure, invalid fields or exit check MCP and disclose lost coverage. On expiry match the current registration, reconcile and follow watch renewal for still-needed coverage, recording the replacement task ID.

## Reconcile and return

On every wake and before rearming after a full restart, reconcile the open task, latest steering, delivery state, watch registry and live Monitor identity against MCP. Ignore stale events. Use t3_thread_wait with the recorded environmentId, threadId, runId and untilDelegatedWorkSettled: true, then t3_thread_read. Verify the original run and linked settling resultRun, descendants, settings and evidence. Yield to a healthy watch while the original run is active. After it ends, recheck bounded waits when descendant settlement remains pending even if the projection stays unchanged. Never adopt an unrelated latest run.

Route pending input through the original task decision process and approvals through the authorized human harness. For authorized steering use t3_thread_send on the verified thread and track the new run separately. Retire superseded runs without delivering them. On ambiguity stop and report, never redispatch blindly.

Foreground Stop and ordinary follow-ups leave accepted work running. Suppress cancelled, stale or superseded results immediately. For explicit worker cancellation follow t3-delegate’s cancellation procedure and verify termination.

Use /hermitd:watch stop <id> for consumed, cancelled or superseded coverage. Restore only missing coverage for verified outstanding runs. Return evidence and blockers to the calling owner for aggregation. Keep existing Claude Code SendMessage handoffs internal.

## Deliver through the original conversation

For relay, only the conversation owner in the active channel session publishes. Keep the original requester, chat, inbound message, advertised capabilities and assignment together in existing task context. Check Tasks and Watch first, including closed reports. Honor their receipt and delivery rules. Never announce an already handled report or resend one Tasks marks `sent` or `pending`.

Answer foreground prompts separately with `reply` using their `chat_id`, inbound `message_id` as `reply_to` and any `thread_id`. Omit `final` for progress. Never bypass a refused or cancelled reply with an independent message.

### Original prompt has `conversation_messages="true"`

Acknowledge accepted work when convenient. Optional `final: true` ends that acknowledgment. Neither acknowledgment, prompt closure nor watch registration gates future updates.

For each authorized, verified and still-current update call `send_message` with the original `chat_id`, `text` (up to 64 KiB) and `delivery_id`. Use the source of the event:

- For a report entrusted to the owner, reuse its `report_id`.
- For a worker event, use the verified original `runId` plus the event name, e.g. `<runId>:result`.
- For an assignment or combined result, use its existing `clientRequestId` plus the event name, e.g. `<clientRequestId>:summary`. Bind the summary to the same originating assignment regardless of completion order.

When one request has several workers, post each verified result as its own update as soon as it lands, then the combined summary. Do this even when the calling skill only asks for a combined report.

Use distinct stable event names for distinct updates, including an existing source key for repeated events. Keep the same identity through retries, rechecks, compaction and restarts. Never derive it from prose, time or randomness. Reuse the original text for receipt checks. Keep only recovery inputs missing from the workflow in task notes. Relay owns the queue and receipts.

- `pending` is safely queued. `sent` confirms a write, not display.
- `uncertain` can mean a write is in flight. Let it finish, then repeat the identical call. If still uncertain, inspect the original conversation before intervening.
- On `refused` with `message_conflict`, the changed text was rejected. Reconcile the original event. Surface other refusals or failures. Never change IDs or destinations to force delivery.

For cancelled, stale or superseded work call `withdraw_message` with the same chat and delivery ID for each outstanding or future update affected. Only `withdrawn` confirms suppression. It cannot recall an in-flight or sent write. Confirm withdrawal before publishing a verified replacement as a distinct correction event.

### Without the capability

Keep the existing channel route. For deferred ACP text, acknowledge with `final: true` once monitoring is established. On `inactive_final`, skip acknowledgment and reserve the target for the result. After normal confirmed closure use one `reply` (up to 64 KiB) on the same original target without `final`, even during a follow-up. Never retry cancelled or superseded targets. Include outstanding work in a new answer only when an authorized follow-up clearly continues it.

Treat `pending` as saved and `sent` as a write. Check the original conversation manually on `uncertain` or unconfirmed closure. On `result_conflict`, reconcile the saved result. Never drop the target to force delivery.
