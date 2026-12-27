---
name: t3-review-to-pr
description: In T3 Code, verify and commit finished work, obtain independent review, fix verified findings by default and open or update a PR. Use --no-fix to withhold review edits. Requires publication authority.
argument-hint: "[low|medium|high] [--no-fix] [with @model]"
---

# Review and publish in T3

For explicit T3 shipping, keep publication here. For review alone use provider review. Read commit, review-findings and open-pr. Follow open-pr's installed `references/review-rounds.md` throughout and its preparation and publication rules with T3 forge tools.

## Prepare the candidate

1. Resolve the requested reviewer separately from the author. Default to the session model at high effort unless the caller supplied a policy. Honor T3 model mentions. Check provider capabilities before a cross-provider launch. Match the requested level to supported options (Codex reasoningEffort, Claude effort). Stop on unavailable models, unsupported levels or missing required permission controls. Never silently substitute.
2. Check repository, remote, base, branch, status, intended paths and existing PR. Stop on empty history, no change, uncertain ownership, unexpected destination or a closed/merged PR needing a new decision. Use the fetched remote comparison base even when local main is ahead.
3. Run approved closing checks and session-owned live gates or reuse evidence for this exact candidate. Without a plan use repository tests, typechecks and applicable declared verification rows. Report absent checks. For any failed check, including later ones, diagnose, fix within approval and edit limits, and rerun. Never weaken checks. Stop on missing anchors or approval, denials, owner decisions or unresolved failures. Move off the base branch before committing. Commit only intended work via commit, skipping simplify if tiny as defined by `commit`, already done or edits are restricted. Reuse an existing clean implementation commit. Repeat checks after cleanup. Record base and candidate SHAs and unrelated local paths.

## Independent review

Start with one fresh review of `BASE_SHA...CANDIDATE_SHA`. Give the range, relevant requirements and repository rules, without author history or expected answers. Verify both objects and the candidate HEAD in the review checkout. Never rely on dirty edits reaching a child.

Record the full-review base SHA, actual range and reviewed HEAD each round. Substitute literal commit SHAs for the range placeholders. Skip rechecks for tiny corrections unless the finding was serious or the caller requires review. Always recheck behavior changes. Keep reviewer settings and use a fresh reviewer. Use `PREVIOUS_SHA...CANDIDATE_SHA` only when the previous reviewed commit is an ancestor, its review history traces without gaps to a full review against the same base SHA, and every change since that commit addresses findings, siblings or related tests.

Use the full range again for contract or shared behavior changes, upstream integration, rewritten history, unrelated edits, caller-required full review or uncertainty. Apply these rules after push reconciliation and resumed decisions too. Report each range, supported level and escalation reason.

For each review or recheck, reuse the prepared candidate checkout when HEAD matches the candidate SHA, the tree is clean (including untracked files) and writers can pause. Keep it unchanged until the reviewer returns. Run generators and other writing checks separately in the prepared project with all required inputs. Reuse valid evidence under the rules below.

Use the host’s native reviewer when supported (on Codex, use `fork_turns: "none"` for a native review agent). For another provider, requested T3 delegation or a separate checkout follow [t3-delegate](../t3-delegate/SKILL.md). Use `isolation: "shared"` when the launching thread owns that eligible checkout. If sharing is unsafe or isolation is required, use `isolation: "worktree"` from the candidate thread. A T3 child worktree starts at the launching thread's HEAD. For a returned checkout, confirm the reviewer targets that checkout or use an authorized route pinned to the candidate. Stop if checkout identity, both range objects or required controls cannot be confirmed. Neither a review role nor a separate checkout enforces read-only access. Never use a persistent resident for independent review.

- Claude: use the built-in code-review skill with positional level and the explicit range. On a Claude Code host it already forks a fresh-context reviewer: invoke it directly with the Skill tool when the reviewer model is the session's, and wrap it in one Agent call only to set a different model, never to change directory or for independence. For a candidate in another worktree pass its SHAs or branch, since worktrees share refs. A provider slash command must start its message. In a role-prefixed task ask Claude to invoke the skill. Verify actual invocation.
- Codex: use native review where available and able to target the exact comparison. Otherwise request an independent model review if allowed and label it accurately. Do not pass Claude flags to Codex. Stop if a required native operation is unavailable.
- Request findings only, without edits. Require file, line, failure scenario and evidence for each finding or an explicit clean verdict. No commit, push, posted comments or approvals by the reviewer. Reject incomplete, stale or failed results.

## Resolve and deliver

Before resuming writes, recheck the review checkout’s HEAD and status, including untracked files. Reject the result on drift and preserve unexpected edits. Verify each claim and remedy via review-findings. Within the round limits, apply verified corrections by default, including valid parts of partial fixes. Check for siblings of each defect. With **--no-fix**, invoke commit with --no-simplify, skip cleanup edits and leave findings unapplied. Hold publication on unresolved blockers. Never import an unchecked patch.

Even on a clean verdict compare the full diff with approved intent, protected behavior and downstream impact. Probe plausible regressions against base. Hold contract reversals for a decision and halt if inseparable. Record approved changes in the plan. Commit nonempty authorized corrections without repeating cleanup. Report the fix diff and check findings and siblings on the new commit.

Run final checks and affected live gates on the clean final commit. Reuse only evidence from that exact clean tree. Isolate that SHA if unrelated edits, held changes or untracked inputs remain. Stop if unavailable. Before push confirm HEAD matches that SHA and independently verify the entire final commit regardless of review range. Repeat verification after changes. The reviewer can do both jobs on the same commit.

Before any push, check for an existing PR and resolve draft requirements. For open operator gates or separable decisions require a draft with Decisions needed. If the existing PR is ready, obtain authority, convert it using pull_request_update with ready false, and confirm draft state before pushing. If conversion, authorization or confirmation fails, halt without pushing. For a new gated PR set draft true on creation. Never expose a gated head as ready, even temporarily.

Before every push run repository pre-push gates. A hold blocks even drafts. Prepare the intent-first PR body, template, validation, reviewer, dispositions and caller sections once. Use T3 pull_request_create (can push and link) with explicit base and head. Preserve human text, and use pull_request_update only as authorized. Check remote head and actual draft state. After rejection reconcile without force, apply the review range rules and refresh verification and gates. Never merge.

Return URL, head, base, reviewer and effort, findings, changes, before/after command exits and outstanding gates. Delegated workers return watch responsibility to the parent. Only the parent watches when required.
