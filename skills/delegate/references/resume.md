# Follow-up

Use `python3 <D>/scripts/delegate.py sessions` to resolve the requested topic, cwd and harness. Prefer a run path explicitly referenced in this conversation. Ask if ambiguous. Use only general sessions under delegate-runs/sessions. Return workflow-owned runs to their caller.

Read delegate.json and execution.json. Confirm the same workspace, session and authority still apply. Save the follow-up to a new private file. Use Shared launch with the original request.json and --follow <file>. Frozen settings win, including the native session ID in session.txt. Attachments are for the initial turn. Never use a CLI's most recent session fallback. A missing, expired or unavailable ID requires an explicitly new conversation. A running or interrupted state needs inspection before another launch.

For an abandoned CLI turn use the [status recovery procedure](status.md) before resuming.
The runner checks reported session IDs against the saved one and rejects missing confirmation.
