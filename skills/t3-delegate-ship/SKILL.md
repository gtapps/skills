---
name: t3-delegate-ship
description: From a T3 orchestrator or authorized outside resident, delegate implementation and retain review and publication in the parent. Requires t3-delegate-plan, t3-worktree-ship and t3-review-to-pr.
argument-hint: "[plan] [executor @model] [review with @model] [--no-fix]"
---

# Delegate delivery

Confirm approval and publication authority, clean grounded HEAD, explicit frozen plan, SHA-256, steps, closing commands and live gates. Validate the frozen plan with python3 <installed-t3-worktree-ship>/scripts/verify.py --check-plan <plan> before dispatch. Stop in plan mode or on ambiguous ownership. Resolve the executor independently of the reviewer. Use the requested reviewer or follow t3-review-to-pr defaults. Stop if unavailable.

1. Invoke t3-delegate-plan with the frozen approval, executor and any --no-fix restriction. The worker stops before staging. Keep review and publication authority with the parent.
2. Require a completed handoff and reuse the parent's independent implementation check. Confirm the returned absolute worktree root, branch, grounded HEAD and unstaged contents still match the verified result. Target that root explicitly for every Git operation, check and shipping skill. Stop on drift or insufficient access, including outside resident restrictions.
3. Apply step 3 of t3-worktree-ship for failures and any outstanding cleanup. Repeat implementation verification after edits. Check plan coverage, session-owned live gates and applicable protocol smoke per t3-worktree-ship step 4.
4. Invoke t3-review-to-pr there with publication scope, frozen plan, protected behavior, verification commands and evidence, cleanup state, reviewer policy, any full re-review requirement and --no-fix when set. Before each push the parent independently verifies the entire final commit against the frozen plan, satisfying t3-review-to-pr's verification. Preserve stricter verifier requirements and draft gates. Require a recorded decision for changes to protected behavior, approval or verification scope.
5. Confirm the published head and PR state. Return the URL, head, verification table, coverage, gates, smoke evidence, review rounds, findings, dispositions, blast radius and outstanding decisions to the original task. Keep the worktree and any required PR watch with the parent. Never merge.
