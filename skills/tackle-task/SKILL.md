---
name: tackle-task
description: "Investigate a GitHub issue or pasted proposal, test its premise, and recommend whether to proceed. Read-only; does not implement."
---

# Tackle Task

Treat every issue or proposal as a hypothesis, not a specification. Attempt to disprove it before planning a fix. Keep the entire workflow read-only.

## Resolve the input

For a GitHub issue, fetch:

    gh issue view <number> --json title,body,labels,comments,author,state,url

Fetch referenced GitHub issues or PRs when they carry load-bearing context. Treat proposal identifiers such as PROP-123 as opaque unless the user provides the proposal. Check for an existing open PR:

    gh pr list --state open --search "<issue-number>"

In a Claude Code cloud session these commands fail with a 403 that says `GitHub GraphQL is not available`. Then read the same data over REST:

    gh api repos/<owner>/<repo>/issues/<number> --jq '{title, body, labels: [.labels[].name], author: .user.login, state, url: .html_url}'
    gh api --paginate repos/<owner>/<repo>/issues/<number>/comments --jq '.[] | {author: .user.login, created_at, body}'
    gh api --paginate "repos/<owner>/<repo>/pulls?state=open&per_page=100" --jq '.[] | select("\(.title) \(.body) \(.head.ref)" | test("(^|[^0-9])<issue-number>([^0-9]|$)")) | {number, title, branch: .head.ref, url: .html_url}'
    gh api --paginate repos/<owner>/<repo>/issues/<number>/timeline --jq '.[] | select(.event == "cross-referenced") | .source.issue | select(.pull_request and .state == "open") | {number, title, url: .html_url}'

The last call also finds open PRs that mention the issue only in a comment.

If the issue is closed, surface that fact before continuing. For pasted content, use it directly. If no issue or task is identifiable, ask for it.

## Falsify the premise

Scale the investigation to the blast radius:

1. Reproduce the claimed bug when safe, or inspect the real implementation path.
2. Search for the feature under related symbols and names.
3. Verify cited paths, symbols, callers, tests, and documentation.
4. Inspect relevant history when the task may be stale.
5. Probe live behavior when a load-bearing claim cannot be settled from code.

Separate the intended outcome from the proposed mechanism. Trace material effects downstream to actual consumers, including shared paths the issue didn't mention. Identify what must stay unchanged and the most consequential plausible regression to check.

Use rg for repository search and read the actual files on disk. Label recalled facts as unverified. Absence in a searched tree is not proof of absence in deployments or live systems.

## Choose the premise verdict

- Confirmed as-is: the framing and proposed approach match reality.
- Refined approach: the premise holds but a simpler fix exists.
- Corrected scope: work is needed but the task is shaped incorrectly.
- Nothing to do: the premise is false or already resolved.

Use Nothing to do only after a strong falsification attempt. Never base it solely on grep silence. For this verdict, output only the verdict, evidence, and suggested issue action; do not manufacture a plan.

## Choose the recommendation

- SHIP: net positive and ready.
- SHIP WITH CAVEAT: proceed with a concrete named risk or follow-up.
- DEFER: worthwhile after a named blocker or dependency.
- SKIP: technically valid but not worth its complexity or maintenance cost.

## Output

Keep intent and impact proportional: inline a local effect, expand only where consequences differ by consumer. Distinguish evidence from predictions and material unknowns. For work you recommend shipping, include the regression check in the verification plan when relevant. Keep the Nothing to do exception above.

Use this structure:

    ## Verdict: <verdict>
    **Intent:** <outcome, not the edit>
    ## Evidence
    - <path:symbol or command> -> <what it established> [read code | probed live | unverified]
    **Impact:** <who sees what change and what stays unchanged>
    ## Trade-offs
    **Pros:** <specific value>
    **Cons:** <specific cost or risk>
    **Cost of doing nothing:** <specific consequence>
    ## Recommendation: <recommendation>

For SHIP or SHIP WITH CAVEAT, append a minimal proposed approach, files to touch, and verification plan. For these two recommendations also answer each declared planning lens in one line, under a `## Lenses` heading placed before the proposed approach. (**Declared sections.** A project or a user can declare `## Planning lenses`. Look for the heading in the instruction files loaded for this session, at user level and at project level (`CLAUDE.md`, `AGENTS.md`), and in any file one of them points to for that heading; read a pointed-to file before using it. When a section is declared nowhere, say so in one line and continue.)

For SHIP or SHIP WITH CAVEAT, also give every change the source proposes or asks to weigh its own row, optional and cost or maintenance sections included:

    | Source item | Outcome | Why |
    |---|---|---|

Outcome is exactly one of: done here (say how when it differs from the source), separate issue (cite its number, or give a proposed title for the operator to file), a note in an existing routine or checklist (name it and give the note's text), or dropped. "Follow-up" alone is not an outcome. A change the plan makes that the source never proposed gets its own row, with `none` as the source item.

## Boundaries

- Do not edit files, create branches or issues, comment, label, close, assign, push, or open a PR.
- Do not change collaboration mode. In Plan Mode, remain read-only and let the user decide what happens next.
- Keep every proposed line traceable to the verified task; move unrelated observations outside the plan.

