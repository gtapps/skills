---
name: t3-plan-pipeline
description: In T3, take a proposal through grounding, optional independent critiques and a mandatory fresh final check to one approval. Stops at handoff.
argument-hint: "[issue or proposal]"
---

# Plan in T3

1. Confirm the ask and protected behavior. Use grilling for unresolved choices, investigating repository facts first. Use native questions or the owner's required decision route. Respect plan-mode edit restrictions. Keep a stable draft with issue or proposal identity.
2. Ask a fresh read-only agent to verify existing anchors by symbol, parent section and file line. Mark new additions clearly. Record alternatives, before/after behavior, cost and gain, project boundary, affected consumers and evidence or uncertainty for external premises.
3. Offer an independent design critique via t3-delegate-plan-review --verify. Honor a T3 model mention and supported effort or record the skip. Resolve material changes with the owner.
4. For a fresh executor use plan-implementation to capture settled decisions, scope, step checks, closing commands, declared verification rows and executor environment. Preserve the review trail and any declared planning lenses. Always state Live gates and their owners, even if none.
5. Offer a separate optional handoff critique through t3-delegate-plan-review --verify. Do not inherit the previous choice. Record both verdicts or skips.
6. Always run final-plan-check in a new context with only the plan and repository access. Use native fresh delegation, honoring provider requirements and read-only constraints. Record the verdict and accept or reject each concern with reasons. Apply accepted corrections within authority. Surface rejected items and changed decisions. Run the installed plan-implementation scripts/lint_plan.sh on an implementation handoff and then run python3 <installed-t3-worktree-ship>/scripts/verify.py --check-plan <plan> on the same draft. This parses the exact shipping format without executing commands. Require both to pass before approval and repeat after any revision.
7. Present the exact plan for one operator approval. On rejection resolve feedback before asking again. After edits repeat affected checks and obtain approval for changed scope. Record approved revision. Offer t3-worktree-ship for this thread or t3-delegate-ship for supervised delivery. Stop unless execution is separately authorized and the current mode permits it.
