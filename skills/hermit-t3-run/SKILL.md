---
name: hermit-t3-run
description: Route an authorized Hermit resident assignment to T3 over external MCP and monitor it through hermitd. Requires t3-delegate and hermitd task and watch skills.
---

# Run T3 work from a Hermit

Only the resident routes work. Stay at the launch root. Use this route only when resident ownership and T3 dispatch are authorized. Stop on conflicting ownership or mandatory helper rules. Reuse the existing task or follow /hermitd:task intake through card and record creation only. T3 is the sole dispatch for this assignment. Follow task rules for decisions and closure. Keep the original record, card, requester and reply target with the resident. Use task notes in the open record, never direct file edits. Workers cannot route, decide, close or deliver.

Follow [t3-delegate](../t3-delegate/SKILL.md) for dispatch and completion. Preserve project helper eligibility and checkout rules, including isolation for writers and the exact authorized Core root for read-only issue comparisons. Stop on missing authority or controls. Never substitute providers, models, options or permissions.

Before dispatch record a distinct clientRequestId, environment, project, verified checkout/base and requested settings per assignment. Launch via t3_thread_launch. On an uncertain reply reconcile using the same clientRequestId and identical request. Save the returned threadId, link and runId and confirm the actual checkout and settings before accepting work. Track each run independently.

## Local observation

Use /hermitd:watch only with explicit host CLI owner authority. Verify the Monitor and poll shells resolve trusted t3 and jq binaries and the same local T3 environment, project and exact thread as MCP. Test the projection against MCP first. Never put credentials in commands.

If the CLI or watch is unavailable or unreliable, disclose the gap. While the turn is open, cycle through outstanding runs using the bounded foreground MCP waits and reconciliation below. If waits are unavailable or disallowed, report monitoring unavailable. Foreground waits cannot wake the resident. Send a deferred acknowledgment only after establishing background monitoring. Do not assign a model to wait.

During ad-hoc registration use the generated watch ID and this stream command. Raw checks run only once. Replace both example literals before registration. Accept only a full match of `[A-Za-z0-9][A-Za-z0-9:._-]*` for the verified thread ID. Bind it inside the check so no caller variables need to survive.

```sh
.hermit/bin/hermitd-run watch-poll adhoc-1744460400-a3f2 --every 1m -- 'thread_id=mcp:launch:example; t3 thread show "$thread_id" --messages 0 --json | jq -ce '\''.thread | {status, latestRunId, pendingRequestCount}'\'''
```

Record watch ID and Monitor task ID against the run. Confirm registration and check MCP immediately to cover races. Treat initial output, changes and recovery as hints only. Silence proves nothing. On failure, invalid fields or exit check MCP and disclose lost coverage. On expiry match the current registration, reconcile and follow watch renewal for still-needed coverage, recording the replacement task ID.

## Reconcile and return

On every wake and before rearming after a full restart, reconcile the open task, latest steering, delivery state, watch registry and live Monitor identity against MCP. Ignore stale events. Use t3_thread_wait with the recorded environmentId, threadId, runId and untilDelegatedWorkSettled: true, then t3_thread_read. Verify the original run and linked settling resultRun, descendants, settings and evidence. Yield to a healthy watch while the original run is active. After it ends, recheck bounded waits when descendant settlement remains pending even if the projection stays unchanged. Never adopt an unrelated latest run.

Route pending input through the original task decision process and approvals through the authorized human harness. For authorized steering use t3_thread_send on the verified thread and track the new run separately. Retire superseded runs without delivering them. On ambiguity stop and report, never redispatch blindly.

Use /hermitd:watch stop <id> for consumed, cancelled or superseded coverage. Restore only missing coverage for verified outstanding runs. Record consumption and delivery per assignment and run to suppress duplicates. Return evidence and blockers to the calling owner for aggregation and one original reply.

## Deferred ACP replies via hermitd-relay 0.0.6+

Only the conversation owner sends these replies. Keep the original `chat_id` and use the inbound `message_id` as `reply_to` on both text replies. Once background monitoring is established, acknowledge with `final: true` to close the prompt immediately after streaming. Omit `final` for ordinary progress. On `inactive_final`, skip the acknowledgment and reserve the target for the result.

After normal acknowledgment closure, send one verified result (up to 64 KiB) without `final`, even during a follow-up. Answer that follow-up separately. If the original prompt was cancelled or superseded before completion, never retry it. Include outstanding work in a new answer only when an authorized follow-up clearly continues the request.

Treat `pending` as saved and `sent` as a write without proof of display. Check the conversation manually on `uncertain`. On `result_conflict`, the new text was not saved. Reconcile the existing result and never drop the target to force delivery.
