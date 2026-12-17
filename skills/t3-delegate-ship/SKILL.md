---
name: t3-delegate-ship
description: From a T3 orchestrator or authorized outside resident, dispatch full reviewed delivery of an approved plan to a T3 worker. Requires t3-delegate-plan and t3-worktree-ship.
argument-hint: "[plan] [executor @model] [review with @model] [--no-fix]"
---

# Delegate delivery

Confirm approval and publication authority, clean grounded HEAD, explicit frozen plan, SHA-256, steps, closing commands and live gates. Validate the frozen plan with python3 <installed-t3-worktree-ship>/scripts/verify.py --check-plan <plan> before dispatch. Stop in plan mode or on ambiguous ownership. Resolve the executor independently of the reviewer. Default to **Claude Opus at high effort** for review even with a different executor. Honor explicit overrides. Stop if unavailable.

Read references/dispatch.md in the installed t3-delegate-plan package. Use only its dispatch procedure. Launch one shipping worker with the assigned checkout and the following contract:

- Run t3-worktree-ship there through publication. Reuse the assigned checkout. Explicitly authorize independent review and verification subagents. Pass the reviewer policy, automatic verified fixes unless --no-fix, authorized push scope and reporting route.
- Require an independent check of the actual final candidate before push. Report the verification table, scope and step coverage, live gates, protocol smoke where applicable, reviewer findings, dispositions, blast radius, PR URL, head SHA and outstanding decisions. No merge or child PR watch.
- Return blockers to the owner. No change to protected behavior, approval or verification scope without a recorded decision.

Check actual checkout, final diff, verification evidence and PR head/state independently. Reject missing or stale results. Handle remaining questions and any required parent PR watch. Report outcomes and open gates on the original task. Keep the worktree available.
