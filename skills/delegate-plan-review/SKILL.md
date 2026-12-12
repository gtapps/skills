---
name: delegate-plan-review
description: Claude Code only. Use /delegate-plan-review for an independent adversarial review of a current, pasted or referenced plan by Codex, Grok, Copilot or a Claude Plan agent. With --verify, check factual claims against the repository before applying verified corrections. Use delegate-plan to implement and final-plan-check for the host's own critique.
---

# delegate-plan-review

For Linux, macOS and WSL2 Ubuntu setup and validation limits, see the installed delegate skill’s `references/platforms.md`.

Requires Claude Code, delegate v1, Python 3.10+ with jsonschema and jq. CLI reviews require Monitor and authenticated Codex, Grok or Copilot. Claude uses the native Plan agent. --verify uses review-findings.

Resolve `<name-skill-dir>` to the absolute installed directory of the named skill before executing the commands below.

Hand a plan to a harness that did not write it and get an adversarial review back, while the
user keeps working. The mental model: *"imagine I'm copying a plan into codex / grok /
copilot / a fresh claude."* This skill grabs the plan that is already in play (or whatever the
user pastes on top), sends it, and surfaces the review attributed to that harness.

The ask is not a polite review. The reviewer is told to treat the plan as one candidate
rather than the presumed solution: verify the diagnosis, hunt for the deepest appropriate
fix, challenge model-driven or duplicated orchestration, prefer deterministic ownership at
the layer that owns the data, and answer in a fixed six-part structure (premise, problems,
best design, trade-offs, files and regression tests, verdict), grounded in the live repo
with `path:line` citations. That prompt is `prompt.md` in this skill dir, one copy for every
harness, so two reviews differ only in who wrote them.

Invocation: `/delegate-plan-review codex|grok|copilot|claude [--model <m>] [--effort <e>] [--verify] [plan]`.

Model and effort: the flag if given, else workflow settings, then shared delegate settings, then the
harness default (`null`). Never pick one here. For the claude harness, `--model` becomes the
Agent call's `model` and `--effort` its `effort`. Claude's levels are `low`, `medium`, `high`,
`xhigh` and `max`; if the flag or claude's `config.json` entry is anything else, stop before
launching and say so. Never drop it and go on.

## Files

- `prompt.md`: the adversarial ask, ending in the `--- PLAN UNDER REVIEW ---` delimiter. Edit
  it here, nowhere else.
- `config.json`: per-harness default `model` and `effort`, `null` meaning the harness default.
- `scripts/prepare.sh` combines the shared review prompt and the verbatim plan into a private prepared request.

## Step 1: get the plan

Resolve the text to review, in this order:

1. **Text the user pasted or typed with the request wins**: a pasted block, "review this:
   ...", or a referenced plan file. Use exactly that.
2. **Otherwise the current session's plan**: the plan-mode draft (the file the plan-mode
   reminder names, under `~/.claude/plans/`), or the most recent concrete plan produced and
   discussed this session. Verbatim; never re-summarize or trim it.
3. **If neither exists, ask**: "What plan should <harness> review? Paste it or point me at
   it."

Pick a working directory (this session's scratchpad dir if it has one, else
`mktemp -d`) and write the plan there as `<workdir>/plan.txt` with
the Write tool (not a heredoc: Write preserves formatting and special characters exactly).
Also note where the plan actually lives (plan-mode draft, or a `~/.claude/plans/*.md` path):
`--verify` needs it to know whether there is a real plan to patch, and `plan.txt` is only the
copy the reviewer reads.

> Use literal absolute paths from here on. Shell variables set in one Bash call do not
> survive into a Monitor call.

## Step 2: launch

Resolve both installed skill directories. From the review repository run

    DELEGATE_DIR=<delegate-skill-dir> bash <delegate-plan-review-skill-dir>/scripts/prepare.sh <harness> <workdir>/plan.txt [--model <m>] [--effort <e>]

Pass only supplied flags. Use the printed absolute path in
`Skill(skill: "delegate", args: "--prepared <request.json>")`. Record the step 3
continuation before invoking it. Tell the user the review is running and whether verification
will follow. Wait for completion. The Claude backend uses a Plan agent. The CLIs use the shared
read-only drivers. Do not use agy for review until it has a verified read-only policy.
On success copy the current execution.json response_file verbatim to `<workdir>/review.md`.
On failure report it without using any previous review.

## Step 3: surface the review

`exit` non-zero (or no `review.md` for claude): the harness errored. Read the tail of the
log and say what went wrong. The usual cause is authentication: if the log mentions
login/auth, tell the user to run the harness's login (suggest `! codex login`, `! grok
login`, `! copilot login` so it runs in this session) and offer to retry. Stop; there is
nothing to verify.

`exit=0`: read `review.md` and present it in full, attributed to the harness by name (it is
an outside opinion, not yours).

**Without `--verify`:** ask "Would you like me to run `/review-findings` with these?" and,
on yes, invoke the `review-findings` skill with the review as the findings to verify.

**With `--verify`:** do not ask. The reviewer worked in a separate process with no memory of
the conversation that produced the plan, so its output reliably mixes real problems with
misread context, stale line numbers and fixes for constraints the plan already handles.

1. Split the review into two buckets. **Checkable claims**: reading the repo or running
   something could show them wrong ("`validateUser()` already does this, see
   `auth/user.ts:40`", "this breaks when the queue is empty", "no test covers the retry
   path", "the premise is wrong because X does not behave that way"); mostly parts 1, 2 and
   5, plus the factual assertions load-bearing under part 3. **Judgments**: no amount of
   reading settles them ("over-engineered", "I'd prefer a different layering", the part 6
   verdict). Write the checkable claims, numbered, each with the reviewer's reasoning and
   any `path:line` it cited, to `<workdir>/findings.md`. Keep judgments out of that file.
   No checkable claims at all (a clean "the premise holds"): say so, show the review, skip
   to 3.
2. Invoke `review-findings` on `<workdir>/findings.md`, with: the reviewed plan is
   `<workdir>/plan.txt`, the live plan is at <location from step 1>, the reviewer ran in a
   separate process with no session context, so expect stale line numbers and locate by
   symbol, not line. Let that skill own the method (locate, read the file on disk rather
   than the quoted snippet, claim against actual behavior, evaluate the fix separately from
   the problem, classify Confirmed / Refuted / Partial / Needs investigation).
3. Present, in this order: verified findings (Confirmed and Partial, with their actions,
   highest severity first); refuted findings (one line each on what the reviewer misread,
   shown rather than dropped); the reviewer's judgment calls, labeled unverified and
   attributed. Then, on the plan itself: a live plan (plan mode active, or a
   `~/.claude/plans/*.md` was the input) gets the Confirmed and Partial actions applied,
   Partial only via the corrected fix established during verification, never Refuted, and
   nothing no finding names. No live plan (pasted text, a referenced doc): report only.
   Say which findings were applied and which were not. In plan mode, do not call
   `ExitPlanMode`; whether the revised plan is ready is the user's call.

## Why it is built this way

- **One prompt, four harnesses.** A review here and a review from another harness differ
  only in who wrote it, which is the point of a second opinion.
- Read-only controls live in delegate. The Plan agent has no Write or Edit tool. Its shell restrictions also depend on host permissions.
- **Prompt via file, plan last.** Plans are long and full of special characters; the
  instructions come first and the plan last behind a delimiter, so a long plan never blurs
  where the ask ends.
- **Adversarial framing, fixed structure.** An open-ended "review this" invites agreement.
  Forcing a verdict on the premise first is what makes the wait worth it, and the six-part
  shape is what `--verify` can split into claims.
- **One stdout marker per CLI run.** The Monitor stream stays quiet and the exit code rides
  on the line.
- **Claims and judgments are separated before verifying.** Verification settles factual
  disputes with evidence; feeding it taste produces confident-looking noise. Routing taste
  to the human keeps both halves honest.
