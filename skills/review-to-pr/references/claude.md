---
name: review-to-pr
description: Claude Code workflow for review-to-pr. Verifies finished work, commits it locally, runs /code-review --fix in a fresh-context subagent on a chosen model, re-verifies, and opens or updates the PR, so no /clear or second session is needed.
---

# review-to-pr

The code is written and the operator wants it reviewed and published in one move. The review runs in a subagent with none of this session's history, because the session that wrote the code reads it with the author's assumptions. The same isolation `/clear` would give, without the round trip.

Arguments: `--level` is the `/code-review` effort level, default `high`. `--model` is the reviewer's model; when it is absent the reviewer inherits the session's model. Pass both through exactly as given. `--reviewer` is for the other hosts; here the reviewer is always the `/code-review` subagent.

A calling skill (worktree-ship, delegate-ship) may hand over its verification commands, extra PR body sections, and a goal it has already printed. Use them as given: its commands replace the ones step 1 would resolve, and its goal replaces this skill's goal line.

## Procedure

**1. Print the goal, then prepare.** Print this line so the operator can pin it:

    /goal The work on <branch> is shipped by review-to-pr: verification shown green before the review; the implementation committed locally before the review; /code-review <level> --fix ran in a subagent on <model>, and its own diff was shown; verification re-run green after it; the PR URL is shown. Or this session has halted for the operator: its last message is a red verification table, a draft PR whose body lists Decisions needed, a plan-contract question that could not be separated by file, or a question from commit, with no operator reply yet. Never reset --hard, amend or force-push; on push rejection fetch, rebase, re-verify, retry. Or stop after 25 turns.

When you halt for the operator, end the message with this goal line again, so the operator can re-pin it with their answer.

A dirty tree, or commits beyond the remote default branch, means there is something to ship. With neither, stop: there is nothing to ship.

Verification commands: the approved plan's `## Closing verification` block when the session holds one, else the repo's own test and typecheck commands (`CLAUDE.md` / `AGENTS.md`, else manifest scripts or CI). If the repo documents none, say so and continue. Don't invent any.

**2. Verify.** Run the commands and keep each command with its exit code. A red row stops here, with the output shown. If the caller already ran them green on this exact tree in this turn, quote that run instead of repeating it.

**3. Branch and commit locally.** Run `open-pr` Phase A only. It moves work off the default branch before anything is committed and returns the base, comparison ref, branch and remote; keep them for steps 4 and 6. It runs after verification so a red halt leaves no branch behind. Then invoke `commit` with its cleanup pass (or `commit --no-simplify` when the caller says its cleanup already ran, as delegate-ship does for an executor's tree). Its cleanup angles are ones the step 4 review skips when it runs as a single pass, as it did on Opus (probed on CC 2.1.283). Step 5's re-verification and the review both cover its edits. Skip this when the tree is clean and the branch already holds the commits. Run `git rev-parse HEAD` and keep the printed SHA as `<pre-review>`, used literally below: shell variables don't survive between Bash calls. Note any paths `git status --short` still lists: they are unrelated work, not this change's. A background `--fix` edits outside Claude Code's checkpoints, so this commit is what makes the review's own changes visible and revertible with git.

**4. Review in a fresh context.** `/code-review` is a `context: fork` skill: it runs in its own subagent, which never sees this session's history. Without `--model`, or when `--model` names the model this session already runs on, invoke it directly with the Skill tool, args `"<level> --fix <comparison-ref>...HEAD"`, and wait for its completion notification: the fork already inherits the session's model, so a wrapper would only add an agent layer. Only when `--model` differs from the session's model, make one Agent call and wait for its completion notification:

    Agent(subagent_type: "general-purpose",
          description: "code-review <level> on <branch>",
          model: <--model>,
          prompt: "Your cwd is <repo root>. Invoke the code-review skill with the Skill tool,
                   args \"<level> --fix <comparison-ref>...HEAD\". Do not review or edit
                   anything yourself. When its result arrives, reply with its findings verbatim,
                   each one marked fixed or not fixed.")

The wrapper is there only to set the model. A skill call takes no model argument, and `/code-review` reads extra words as its review target. The nested review inherits the wrapper's model: on CC 2.1.282 an `Agent(model: opus)` wrapper produced an Opus review from a Sonnet session. The explicit level stops `/code-review` from reusing the last level the operator typed. The range target keeps unrelated uncommitted work in the checkout out of the review.

**5. Check what the review did.** Print `git diff --stat <pre-review>`, leaving out the unrelated paths noted in step 3, and the diff itself when it is short. At `high` and above the review may apply findings it is less sure of, and this diff is where the operator sees them. Re-run verification and show the table again.
- Red after the review: stop with the table and the review diff. The operator decides whether to keep or revert.
- Findings left unfixed, with an approved plan in context: check each against the plan's Decisions, Ground rules and Out of scope. When the plan settles it, do what the plan says (fix it or leave it) and record one line: the finding, the plan line that settles it, what you did. Do not ask.
- Fixes that correct a class of mistake (a fixture assumption, a missing guard, a wrong path form): search the repository for the same shape, and fix or list every other hit before re-verifying.
- Findings the plan does not settle: do not stop here. Give each a recommendation (fix or skip, with the reason) and carry them to step 6 as `Decisions needed`.
- A fix the review applied that reverses a contract in an approved plan (a step's behavior, a verify command, the scope fence): neither commit it nor discard it. When it touches only files no other fix touches, hold those files back (`git stash push -u -m "review-to-pr-held-<branch>" -- <paths>`, then keep that entry's SHA from `git stash list --format='%H %gs'`; the stash stack is shared with other worktrees, so never a bare `git stash pop`), re-verify the tree that will be committed, make step 6's commit now, then `git stash apply <sha>` and drop that entry, and carry it to step 6 as `Decisions needed`. Those paths stay out of every later commit until the operator answers. When it cannot be separated by file, halt here for an explicit Yes and record the new contract in the plan file, as before.

Before publishing, reconcile the reviewed change with available intent as described in the skill entry point, even when there were no findings. Carry material discrepancies and evidence into Phase C.

**6. Publish.** If the review changed files, invoke `commit --no-simplify` for them (the review's fixes don't get a second cleanup pass), never for the unrelated paths noted in step 3. For a required recheck, save the old `<pre-review>` as the literal commit ID `<previous-review>` before updating `<pre-review>` to the new HEAD. Repeat steps 4 and 5 using `<previous-review>...HEAD` for eligible local fixes or the full comparison range otherwise, in both invocation forms. Keep the same level, model and authorized fix mode. Return here for any further corrections. Before any push, run the repo's documented pre-push gate if it has one (a release lock, a migration, schema or changelog check). A hold means print what the gate reported, don't push, and tell the operator to retry once it clears; never bypass or remove a gate. Then resume `open-pr` at Phase C with the context from step 3. It pushes, and it creates the PR or returns the one that already exists. The PR body states the review level and the reviewer model, and carries any sections the caller handed over.

With any `Decisions needed` item, or an operator-owned gate still open in the plan's `## Live gates`, ask `open-pr` for a draft PR when you resume it above (when it returns an existing PR that is not a draft, run `gh pr ready --undo <url>`) and add this section to the body:

    ## Decisions needed
    - D1: <finding or held-back fix>. Recommend: <fix | skip | accept the contract change>, because <reason>. If yes: <exact action>. If no: <exact action>.

Then halt with the PR URL and that list. On the operator's answer: apply it (commit the held files or restore them, apply or drop a finding), record an accepted contract change in the plan file, re-verify, push, and run `gh pr ready` once no item and no operator-owned gate is open.

**7. Report.** Lead with the PR URL. Then the verification tables from before and after the review, the reviewer model and level, the review's diff stat, and the findings with their fixed or skipped state. Pass through the follow-up lines open-pr prints, unchanged.

## Don't

- Don't review the diff in this session. The forked review's clean context is the point of this skill.
- Don't reimplement `commit`, `open-pr` or `code-review`; invoke them.
- Don't wait with sleep or status polls; the completion notification wakes you.
