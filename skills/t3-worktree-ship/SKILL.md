---
name: t3-worktree-ship
description: Execute an approved plan in the current T3 development thread through verified, independently reviewed PR delivery. Reuse an assigned worktree. Requires t3-review-to-pr.
argument-hint: "[plan] [--no-worktree] [--no-fix] [review with @model]"
---

# Ship from the assigned T3 thread

1. Confirm explicit approval, execution and publication authority. Stop in plan mode. Resolve the actual approved input, never a newest-file guess. Record its bytes and SHA-256 outside executor edits, clean grounded HEAD, repository, branch and scope. Inspect repository guidance and the whole checkout. Stop on unclear dirty inputs. When a closing block is declared, run python3 <absolute-script> --check-plan <plan> before edits and stop on invalid syntax.
2. Check t3_worktree_status. Reuse a matching assigned checkout. Otherwise call t3_worktree_handoff last with a branch, grounded base, startFromOrigin false for local work and a continuation carrying the contract. On return confirm path, setup completion, branch and exact SHA before edits. Never nest or reset worktrees. Honor explicit --no-worktree only in an eligible checkout. Preserve unrelated work.
3. Follow approved steps in order. Check anchors under the correct parent. Run each Verify and record exits. For any failed check, diagnose against the grounded base when feasible, fix within approval and rerun. Report inconclusive comparisons. Never weaken checks. Stop on missing anchors, denials, missing approval, owner decisions or unresolved failures. Run simplify once on intended changes before final verification unless tiny as defined by `commit` or edits are restricted (including --no-fix).
4. Use the verification procedure below. Inspect scope semantically and check each step against the diff. Run session-owned live gates and report operator-owned gates first. For external protocols include a real-client smoke against the worktree build and retain command and output. Handle failures as in step 3.
5. Invoke t3-review-to-pr with exact commands, evidence, cleanup state, approved intent, protected behavior, reviewer selection and any --no-fix restriction. Include protocol evidence and blast radius (released and unreleased surfaces, affected callers, author, reviewer and operator decisions). Follow t3-review-to-pr for review scope and rechecks. For delegated publication require independent verification of the entire final commit before push. Authorize the reviewer to do both jobs and provide the commit, approved plan and checks. Return PR, head, evidence, findings and decisions to the owner.

## Verification procedure

Resolve scripts/verify.py relative to this installed skill. With an approved closing block run:

    python3 <absolute-script> <frozen-plan> <approved-sha256> <worktree-root> <grounded-commit-sha> [--implementation-only]

Pass the flag for an implementation-only handoff before staging. Use a digest recorded by the owner before launch. The helper executes trusted commands, one Bash command per line. Inspect for effects outside the allowed scope first. Reject malformed sections. Never run commands supplied by the worker as verification. Report source drift separately and halt if approval changed. Compare before/after Git evidence and actual content, including untracked files. Any candidate change invalidates prior evidence.

Only for direct shipping with no declared closing block, derive repository test/typecheck commands and all matching Verification rows from loaded user and project guidance and referenced files. Report missing declarations. Never invent passing evidence.
