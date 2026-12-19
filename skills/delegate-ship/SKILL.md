---
name: delegate-ship
description: Claude Code only. Take an approved contract-level plan through delegate-plan (executor codex, grok, agy, copilot or a claude subagent), independent re-verification, code-review --fix, commit, and a PR with a blast-radius section, in one move. Trigger on "/delegate-ship", "delegate and ship", "grok implements then PR it", "have codex build the plan and open the PR", "have a claude subagent build it and PR it". Do NOT use for planning (plan-pipeline), for this session implementing the plan itself (worktree-ship), or for a PR from work already committed (open-pr).
---

# delegate-ship

For Linux, macOS and WSL2 Ubuntu setup and validation limits, see the installed delegate skill’s `references/platforms.md`.

Requires Claude Code with delegate-plan and delegate v1 installed.

Resolve `<name-skill-dir>` to the absolute installed directory of the named skill before executing the commands below.

**The plan is approved. Every joint from here to a Copilot-clean PR is yours. Stop only for a finding the operator must decide.** One command: the operator pastes the goal line and comes back for the PR URL.

## Procedure

**1. Print the goal, resolve the inputs.** Print this line first so the operator can paste it:

    /goal <PLAN> is shipped by delegate-ship: DELEGATE_DONE shown; the plan's Closing verification re-run by me in the worktree after the last commit (verify.sh table shown, every row exit 0); session-owned live gates run with each result shown; review-to-pr ran /code-review high --fix in an Opus subagent and re-verified; any contract change the operator accepted was recorded in the plan file; the PR URL is shown with a blast-radius section. Or this session has halted where delegate-ship requires the operator: its last message is a draft PR whose body lists Decisions needed, a contract-change question that could not be separated by file, or a red verification table, with no operator reply yet. Never reset --hard; on push rejection fetch, rebase, retest, retry. Or stop after 30 turns.

The goal evaluator is binary: a halt satisfies the goal and clears it, which keeps it from pushing past a decision that belongs to the operator. So every time you halt for the operator, end the message with this goal line again, so they can re-pin it with their answer.

Then resolve `<executor>` (codex, grok, agy, copilot or claude), the optional `--model <m>` and `--effort <e>`, and `<plan>` (a path, else the newest file under `~/.claude/plans/` by mtime; say which one you picked). Pass the two flags through to delegate-plan exactly as given and never fill them in yourself: its `config.json` owns the defaults, so an absent flag is passed as absent. The plan must contain a `## Closing verification` block. If it does not, stop and say so: there is nothing to re-verify against, and this skill never supplies its own test commands.

**2. Delegate and wait.** Invoke the `delegate-plan` skill with the executor, the flags and the plan. It freezes the grounded SHA, creates the worktree, launches the executor (under a Monitor, or as a background subagent when the executor is claude), and ends with a `DELEGATE_DONE executor=<x> exit=<rc> result=<path>` line from the shared delegate skill. Wait on that Monitor, or on the agent's completion for claude. Never poll `status.sh` by hand, never `/loop` to watch it; a stall arrives as a Monitor event and delegate-plan's own rules handle it.

delegate-plan's report closes with an operator menu and "do not review, stage, commit, push, or open a PR in this session". That stop is overridden here on purpose: this skill owns the rest of the pipeline, and the menu's first line is exactly step 4 below. Say so in one line when you continue past it.

**3. Re-verify from the plan, not from memory.** In the worktree, run

    bash <delegate-plan-skill-dir>/scripts/verify.sh <run-dir>

and print its `<exit>  <command>` table verbatim. Every row comes from the plan's Closing verification block. A red row stops the pipeline here with the table shown; the executor's `result.json` claims are not evidence. Before step 4, independently confirm every plan step is complete and no stop or approval requirement remains unresolved. A stopped run, usage limit, or absent `result.json` does not establish completion, even when closing verification is green. Then run the plan's session-owned `## Live gates` and show each result. A gate that fails is classified first: run it in a throwaway worktree at the remote default branch, and attribute it to the change only when it passes there. Operator-owned gates are never run here: list them first in the step 5 report, and the PR stays a draft until the operator clears them.

**4. Review and publish.** Invoke `review-to-pr --level high --model opus`. The executor may be a lower-effort or non-Claude harness, so the review runs on Opus whatever the session model is. Hand it:
- the goal line from step 1 (review-to-pr prints none of its own);
- `bash <delegate-plan-skill-dir>/scripts/verify.sh <run-dir>` as its verification command (plus the smoke below, when the plan names a protocol), with the step 3 table as its pre-review run;
- any independent recheck or full review requirement for review-to-pr to apply under its review scope rules,
- the approved intent, protected behavior and any observed deviations for the host's post-review comparison;
- the section below as an extra PR body section. Use it for downstream reporting in open-pr rather than repeating the impact elsewhere.

When `result.json.notes` records `simplify: ran`, tell review-to-pr the cleanup already ran so it commits without another simplify pass. Otherwise, including missing notes or `result.json`, run `/simplify` here first, then re-verify and pass that same cleanup instruction to review-to-pr. review-to-pr then runs the review in a fresh-context Opus subagent, re-verifies, and opens the PR. It halts on a red table, a draft PR whose body lists Decisions needed, or a contract-reversing fix it cannot separate by file. When the operator accepts a contract change, edit the plan file to record it. The PR body section:

    ## Blast radius
    - Released surfaces touched: ...
    - Unreleased surfaces touched: ...
    - Who is affected downstream (users, callers, deployments): ...
    - Per-actor ledger: executor <executor>[:<model>] <what it wrote> / code-review:opus <what it changed> / operator <what was decided>

The executor's name and model come from the run's `freeze.json` (`executor`, `model`; omit the model when null), so a PR reviewer sees which harness and model wrote the code.

If the plan names an external protocol (a wire format, an MCP or HTTP contract, a channel bridge), add one real-client smoke against the worktree build to the verification commands you hand review-to-pr, and have review-to-pr paste its command and output into the PR body. No protocol named: skip the smoke, do not invent one.

**5. Report and stop.** Print the PR URL. open-pr already prints the drain-review-queue goal; pass it through as printed, do not restate it. Copilot and CI comments are that goal's job, not this session's.

## Rules

- Absolute paths everywhere. The worktree is the repo root (`git rev-parse --show-toplevel`), never the main checkout.
- No test or typecheck command is named in this file. They come from the plan, through verify.sh.
- Never reset --hard. On a rejected push: fetch, rebase, re-run verify.sh, push again.
- Don't reimplement `delegate-plan` or `review-to-pr`; invoke them.
- Don't wait on the executor with sleep or status polls; the Monitor, or the agent completion for claude, wakes you.
- This skill narrowly overrides delegate-plan's stopped-run rule when the approved plan and evidence determine exactly one answer (e.g. an under-counted table whose new rows can take only one label). Derive the complete answer before spending a resume, check that it fits the plan's Ask and Decisions, record it in the plan file, say so in one line, and resume with `--resume "<the answer>"` under delegate-plan's resume cap. This never overrides an explicit approval requirement, scope limit, or denied permission gate. If a real choice remains or the answer cannot be derived, halt for the operator.
- Reporting to another session is not a step here. When the project's startup context mandates one, follow that.
