# Review rounds

Keep one record across rechecks, retries and resumes. Count each batch of applied corrections as one fix round. A review alone costs no fix round. Respect stricter caller limits and any ban on edits.

Before applying findings, compare each with the previous fix diff. Tag every finding, including host findings, in both the round summary and the PR body.

- `introduced-by-fix` means the previous round's change caused the defect. Cite the change.
- `missed-earlier` covers the rest, including the first review and older defects first noticed after a fix.

If more than half are `introduced-by-fix`, report the count and recommend reducing the surface over another fix round. Keep recommendations separate from recovery hints. Hints state observed facts only, with no routing instructions.

Before adding a fallback, refusal path or routing behavior as a fix, flag it as new scope and check it against the approved intent. Hold unapproved additions for a decision.

Count each occurrence once, even if several reviewers report it. Stop automatic fixes and pause publication after two fix rounds or when two independently verified occurrences share a failure mechanism, even within one review. For a repeat, name the mechanism and recommend the smallest simplification that removes it.

Show these choices, recommend one by number, explain why and wait for the operator.

1. Ship as is.
2. Apply the agreed fixes once and ship without another review.
3. Reduce the surface, for example by moving the contract into one script verb with a unit test.

One final fresh review is always available, even after a stop or when no edits are planned. Skip this optional pass for choice 2. Request findings only. Report them under the same rules without restarting the fix loop. Keep all required checks, reviews and publication gates. If a choice conflicts with one, report the blocker.
