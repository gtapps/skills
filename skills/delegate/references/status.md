# Inspection

Run `python3 <D>/scripts/delegate.py doctor` to check platform, Python, jsonschema, plan dependencies, run filesystem and CLI versions (see [setup](platforms.md)), or `python3 <D>/scripts/delegate.py status [absolute-run-dir]` for one run or the local session list. Neither launches a model. Versions alone cannot establish authentication. Report target, cwd, topic, turn, elapsed time, last status and run path. For a running turn inspect the latest log event only on request. Do not expose unrelated prompts or credentials. A dead host can leave a running marker. Check the originating Monitor or agent before diagnosing an orphan. Plan status belongs to delegate-plan.

## Recover a killed CLI turn

After confirming that the originating Monitor has ended, inspect the latest turn number N.
Run `python3 <D>/scripts/delegate.py run <run>/request.json --recover --turn N`.
This requires the exclusive run lock, which the executor inherits, and a matching running CLI
turn with lease tracking. On contention wait for the surviving executor to finish. Never
delete the lock. Recovery restores a saved terminal result or marks the abandoned turn
failed. Check the workspace for partial effects. Recovery never sends a prompt. Resume
only on explicit instruction with a saved session ID. Native agents use their original
ticket and --failed. Older runs without lease tracking require manual inspection.
