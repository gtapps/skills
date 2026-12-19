---
name: t3-worktree-ship
description: Execute an approved plan in the current T3 development thread through verified, independently reviewed PR delivery. Reuse an assigned worktree. Requires t3-review-to-pr.
argument-hint: "[plan] [--no-worktree] [--no-fix] [review with @model]"
---

# Ship from the assigned T3 thread

1. Confirm explicit approval, execution and publication authority. Stop in plan mode. Resolve the actual approved input, never a newest-file guess. Record its bytes and SHA-256 outside executor edits, clean grounded HEAD, repository, branch and scope. Inspect repository guidance and the whole checkout. Stop on unclear dirty inputs. When a closing block is declared, run python3 <absolute-script> --check-plan <plan> before edits and stop on invalid syntax.
2. Check t3_worktree_status. Reuse a matching assigned checkout. Otherwise call t3_worktree_handoff last with a branch, grounded base, startFromOrigin false for local work and a continuation carrying the contract. On return confirm path, setup completion, branch and exact SHA before edits. Never nest or reset worktrees. Honor explicit --no-worktree only in an eligible checkout. Preserve unrelated work.
3. Follow approved steps in order. Check anchors under the correct parent. Run each Verify, record exits and stop on missing anchors, denials, failed checks or required decisions. Diagnose failures against the same grounded base where feasible. Report inconclusive comparisons. Never weaken a check. Run simplify once on intended changes before final verification unless --no-fix or another edit restriction applies.
4. Use the verification procedure below. Inspect scope semantically and check each step against the diff. Run session-owned live gates and report operator-owned gates first. For external protocols include a real-client smoke against the worktree build and retain command and output. Stop on red.
5. Invoke t3-review-to-pr with exact commands, evidence, cleanup state, approved intent, protected behavior, reviewer selection and any --no-fix restriction. Include protocol evidence and blast radius (released and unreleased surfaces, affected callers, author, reviewer and operator decisions). Follow t3-review-to-pr for review scope and rechecks. When a delegated worker publishes, require independent verification of the complete final commit before push. Explicitly authorize a fresh verifier in the brief, with access to the actual committed candidate, approved plan and checks. The independent reviewer may do both on an unchanged candidate. Repeat independent verification after any candidate change. Return PR, head, evidence, findings and decisions to the owner.

## Verification procedure

Resolve scripts/verify.py relative to this installed skill. With an approved closing block run:

    python3 <absolute-script> <frozen-plan> <approved-sha256> <worktree-root> <grounded-commit-sha> [--implementation-only]

Pass the flag for an implementation-only handoff before staging. Use a digest recorded by the owner before launch. The helper executes trusted commands, one Bash command per line. Inspect for effects outside the allowed scope first. Reject malformed sections. Never run commands supplied by the worker as verification. Report source drift separately and halt if approval changed. Compare before/after Git evidence and actual content, including untracked files. Any candidate change invalidates prior evidence.

Only for direct shipping with no declared closing block, derive repository test/typecheck commands and all matching Verification rows from loaded user and project guidance and referenced files. Report missing declarations. Never invent passing evidence.
