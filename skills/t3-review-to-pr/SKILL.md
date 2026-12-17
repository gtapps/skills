---
name: t3-review-to-pr
description: In T3 Code, verify and commit finished work, obtain independent review, fix verified findings by default and open or update a PR. Use --no-fix to withhold review edits. Requires publication authority.
argument-hint: "[low|medium|high] [--no-fix] [with @model]"
---

# Review and publish in T3

Use for an explicit T3 shipping request. For review alone use the provider's review operation. Keep publication with the shipping thread. Read the installed commit, review-findings and open-pr skills. Use open-pr's preparation and publication rules with T3's forge tools.

## Prepare the candidate

1. Resolve the requested reviewer separately from the author. Default to the session model at high effort unless the caller supplied a policy. Honor T3 model mentions. Check provider capabilities before a cross-provider launch. Match the requested level to supported options (Codex reasoningEffort, Claude effort). Stop on unavailable models, unsupported levels or missing required permission controls. Never silently substitute.
2. Check repository, remote, base, branch, status, intended paths and existing PR. Stop on empty history, no change, uncertain ownership, unexpected destination or a closed/merged PR needing a new decision. Use the fetched remote comparison base even when local main is ahead.
3. Run approved closing checks and session-owned live gates or reuse evidence for this exact candidate. Without a plan use repository tests, typechecks and applicable declared verification rows. Report absent checks. Stop on red. Move off the base branch before committing. Commit only intended work via commit, skipping simplify if already done or edits are restricted. Reuse an existing clean implementation commit. Repeat checks after cleanup. Record base and candidate SHAs and unrelated local paths.

## Independent review

Request one fresh review of BASE_SHA...CANDIDATE_SHA. Give the range, relevant requirements and repository rules, without author history or expected answers. Verify both objects and the candidate HEAD in the review checkout. Never rely on dirty edits reaching a child.

Use the host's fresh native reviewer when supported. For a separate checkout, another provider or explicit T3 delegation use delegate_task with isolation worktree from the candidate thread. Check orchestrator_capabilities before the first T3 delegation. Follow next and completion notifications. Never poll. A review role adds prompt text and grants no read-only guarantee. Require verified controls when read-only access is required. Never use a persistent resident for independent review.

- Claude: use the built-in code-review skill with positional level and the explicit range. A provider slash command must start its message. In a role-prefixed task ask Claude to invoke the skill. Verify actual invocation. Only request native --fix in a separate checkout whose edits the owner can inspect and recover.
- Codex: use native review where available and able to target the exact comparison. Otherwise request an independent model review if allowed and label it accurately. Do not pass Claude flags to Codex. Stop if a required native operation is unavailable.
- Request file, line, failure scenario and evidence for each finding or an explicit clean verdict. No commit, push, posted comments or approvals by the reviewer. Reject incomplete, stale or failed results. Every recheck gets a fresh reviewer.

## Resolve and deliver

Verify each claim and remedy via review-findings. Inspect isolated edits including untracked files against the pinned SHA. Apply confirmed fixes and corrected portions of partial fixes to the shipping checkout by default. Check for siblings of each defect. With **--no-fix**, request findings only, never pass native --fix, invoke commit with --no-simplify, skip cleanup edits and leave findings unapplied. Hold publication on unresolved blockers. Never import an unchecked patch.

Compare the complete diff with approved intent, protected behavior and downstream impact even on a clean verdict. Probe plausible regressions against base. Hold contract-reversing edits out of commits, preserve them for a decision, and halt if inseparable. Record approved changes in the plan. Commit authorized corrections without repeating cleanup. Run final checks and affected live gates in a clean checkout pinned to the final commit SHA. Reuse evidence only from that exact clean tree. If unrelated edits, held changes or untracked inputs remain, use an isolated checkout of that SHA. Stop if unavailable. Confirm the branch still points to that SHA before pushing. Honor any required independent verification before publication. Report the review diff and stop on red.

Before any push, check for an existing PR and resolve draft requirements. For open operator gates or separable decisions require a draft with Decisions needed. If the existing PR is ready, obtain authority, convert it using pull_request_update with ready false, and confirm draft state before pushing. If conversion, authorization or confirmation fails, halt without pushing. For a new gated PR set draft true on creation. Never expose a gated head as ready, even temporarily.

Before every push run repository pre-push gates. A hold blocks even drafts. Prepare the intent-first PR body, template, validation, reviewer, dispositions and caller sections once. Use T3 pull_request_create (can push and link) with explicit base and head. Check existing PRs first, preserve human text, and use pull_request_update only as authorized. Check remote head and actual draft state. After rejection reconcile without force, refresh review for changed scope, verification and gates. Never merge.

Return URL, head, base, reviewer and effort, findings, changes, before/after command exits and outstanding gates. Delegated workers return watch responsibility to the parent. Only the parent watches when required.
