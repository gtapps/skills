---
name: t3-delegate-plan
description: Dispatch an approved implementation plan from T3 or an authorized outside T3 client. Verify the isolated result and stop before staging. Requires t3-delegate and t3-worktree-ship for verification.
argument-hint: "[plan] [with @model] [--no-fix]"
---

# Delegate implementation only

Confirm approval, execution mode, exact plan bytes and SHA-256, clean repository root, grounded HEAD and steps with runnable Closing verification. Run python3 <installed-t3-worktree-ship>/scripts/verify.py --check-plan <plan> before dispatch. Keep a private frozen copy under owner control. Preserve the plan's executor environment. Follow [t3-delegate](../t3-delegate/SKILL.md) for isolated execution with this brief. Include the definition of tiny from the installed `commit` skill.

- Work only in the assigned checkout. Check root, setup completion, branch, expected HEAD, plan digest and repository instructions before editing. Report mismatches. Never stage, commit, push, open a PR or change scope.
- Implement each step at its named anchors in order. Run each Verify before continuing. Diagnose failed checks, fix within scope, rerun and report all exits. Never weaken checks or retry denials. Stop on missing anchors or approval, denials, owner decisions or unresolved failures.
- Simplify intended changes once unless tiny or edits are restricted (including --no-fix). Explain skips. Run the approved closing checks and return the path, branch, SHA, changed files, per-step evidence, cleanup and any blocked, stopped or failed outcome. Preserve the checkout.

Inspect the returned checkout independently even after failure. Verify path and branch against the actual worktree list. Run the installed t3-worktree-ship verification procedure with --implementation-only on completed work. Validate semantic scope, untracked files and every step against the frozen plan. Compare source digest again. A green check cannot clear a stop. Classify failing commands against the grounded base when possible. Report inconclusive or pre-existing failure separately. Return command exits, deviations, outstanding gates and the verified checkout to the owner. Stop before staging or publication.
