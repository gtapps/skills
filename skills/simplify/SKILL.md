---
name: simplify
description: "Review and apply behavior-preserving cleanup to the recent or staged diff. Excludes feature redesign."
---

# Simplify

Preserve behavior, prefer clarity over brevity, and follow repository conventions. Treat behavior-changing ideas as rejected proposals, not cleanup.

## Select the scope

- Staged-only mode, when called by commit: capture git diff --staged and exclude all unstaged and untracked work.
- Standalone mode: capture git status --short and git diff HEAD, including the contents of relevant untracked files as additions.
- Optional focus: weight all review lenses toward the user's named concern.

If the diff is empty, fall back only to files explicitly mentioned or modified in the session. If no scope remains, report that there is nothing to simplify. For a single-concern diff under roughly twenty lines, use only the most relevant lens.

## Review

Read references/review-lenses.md completely before reviewing.

When subagents and capacity are available, launch the required independent read-only lenses in parallel. This skill explicitly requests those agents; a small repository is not a reason to skip them, only the single-concern diff under twenty lines above is. Use the running harness's exposed delegation tool: Codex's collaboration/spawn API, Grok's `spawn_subagent`, Copilot's `task`, or Antigravity's `invoke_subagent` (read-only `research` subagent). Use the tool's actual parameters.

For these lens calls only, honor explicit choices and cleanup-specific configuration first. Otherwise request Codex `gpt-6.2-sol` with a fresh context or Antigravity research with `Model: "Gemini Hydrogen (Medium)"` when the individual call supports it. Never request a lower Hydrogen effort. Keep Grok and Copilot defaults and Claude's bundled cleanup policy. If the preference is unavailable, omit the override and retain existing behavior. Never change general defaults, switch providers, weaken isolation or retry a permission denial.

Launch one reviewer per lens, and give each the cross-cutting rules, its own lens section, the JSON shape, the raw scoped diff and minimal repository context, not expected findings. Reviewers must report proposals and must not edit files.

Collect every reviewer's result using the harness's supported wait/output mechanism before applying changes. In a headless run, do not end the run while reviewers are pending. When agents or a usable completion mechanism are unavailable, review serially and disclose that the review was not independent. Scale the lenses to the actual diff; preserve behavior and staging boundaries.

## Resolve and apply

1. Parse and validate proposals.
2. Group them by file and target region.
3. Deduplicate equivalent edits.
4. Resolve conflicts using behavior preservation, clarity, and house conventions. When those principles do not select a winner, apply neither.
5. Detect overlapping edits. Prefer a safe local edit over a broad rewrite unless the broad edit clearly subsumes it without changing behavior.
6. Re-read each target region immediately before editing.
7. Apply accepted edits sequentially with the running harness's available editing tool. If an anchor is stale because an earlier edit subsumed it, skip it. In staged-only mode, preserve all pre-existing unstaged edits, including edits in the same file; do not replace the working file wholesale with the index version.
8. In staged-only mode, leave re-staging to the calling commit skill.

Never stop to ask about an ambiguous style preference. Record the proposal as not applied.

## Report

Report whether the lenses ran as independent agents or serially, the changes, material proposals not applied and why, suspected bugs the reviewers noted (for the code review, not fixed), and relevant verification. Disclose model fallbacks and distinguish requested models from confirmed selections. Omit empty bookkeeping categories.
