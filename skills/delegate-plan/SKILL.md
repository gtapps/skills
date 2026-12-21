---
name: delegate-plan
description: Claude Code only. Use /delegate-plan to hand an approved plan to Codex, Grok, Copilot, Antigravity or a Claude subagent in an isolated worktree, resume implementation, or check its status. Return independently verified Git evidence and stop before stage, commit, push or PR. Use delegate-plan-review for external critique and worktree-ship for host implementation.
---

# delegate-plan

For Linux, macOS and WSL2 Ubuntu setup and validation limits, see the installed delegate skill’s `references/platforms.md`.

Requires Claude Code, delegate v1, Python 3.10+ with jsonschema and jq. Use Monitor with an authenticated Codex, Grok, Antigravity or Copilot CLI. Claude uses the native Agent tool.

Resolve `<name-skill-dir>` to the absolute installed directory of the named skill before executing the commands below.

The plan is approved and contract-level (per-step Verify, fence, stop-and-ask). This skill
makes another agent implement it without the planning transcript, in a worktree Claude
controls, and brings back evidence Claude derives itself rather than the executor's word.
The executor is a foreign CLI (codex, grok, copilot, agy) or a claude subagent; the evidence
contract is the same for all five.

**The executor implements only.** It does not stage, commit, push, or open a pull request,
and it needs no `gh`. That is deliberate: it collapses the executor's permission surface to
file writes plus the plan's own test commands, it keeps anything outward-facing behind a
human, and it means the diff Claude reports is the diff the executor produced.

**This skill stops at the verified working tree.** What happens next is the operator's call,
made with the evidence in hand: review it, ship it, resume it, or throw it away. Claude does
not commit on their behalf; `/commit` owns when its cleanup pass may be skipped, that
choice belongs to the operator, and `result.json.notes` tells them whether the executor
already ran its own simplify.

Invocation: `/delegate-plan codex|grok|copilot|agy|claude [--model <m>] [--effort <e>] [plan-path]`,
`/delegate-plan codex|grok|copilot|agy|claude --resume ["<instruction>"]` (instruction defaults to
"continue"), or `/delegate-plan status [run-dir]`.

Model and effort: the flag if given, else workflow settings, then shared delegate settings, then
whatever the harness does on its own (`null`). Never pick one here. Both are frozen into
`freeze.json` at step 4, so a resume runs with the same values. For the claude executor,
`--model` becomes the Agent call's `model` and `--effort` its `effort`. Claude's levels are
`low`, `medium`, `high`, `xhigh` and `max`; if the flag or claude's `config.json` entry is
anything else, stop before creating the worktree and say so. Never drop it and go on.

Names used below: `<repo>` is the basename of `git rev-parse --show-toplevel`;
`<branch-slug>` is the branch with `/` replaced by `-`; the worktree directory `<name>` is
the branch slug.

## Files

- `wrapper.md`: the executor prompt, placed above the frozen plan. Placeholders
  `{{WORKTREE}}`, `{{BRANCH}}`, `{{BASE_SHA}}`, `{{PLAN_SHA256}}`, `{{RUN_DIR}}`,
  `{{SIMPLIFY}}`, `{{WAIT}}` (how the executor waits for reviewers it dispatched: the
  one-turn CLIs must block on them, a claude subagent waits by ending its turn; rendered per
  executor by `setup_run.sh`).
- `result.schema.json`: the executor's final message shape (advisory; git is the evidence).
- `config.json`: per-executor default `model` and `effort`, `null` meaning the harness
  default. A flag on the invocation overrides it. A file at ${XDG_CONFIG_HOME:-~/.config}/delegate-plan/config.json overrides the tracked defaults key by key, including max_resumes (default 2), and is not touched by skill updates.
- `scripts/evidence.sh <run-dir>` collects git.json independently and publishes only the current validated result.json.
- `scripts/resume.sh <run-dir> [instruction]` checks the cap and prepares the next turn.
- The delegate skill owns all harnesses, completion markers, session IDs, logs and stall notifications.
- `scripts/status.sh [run-dir]`: read-only snapshot of one delegation (phase, elapsed,
  idle, last thing the executor said or ran, worktree diff), built from the run dir files
  and `git status`. Without an argument it picks the newest run dir whose
  `freeze.json.worktree` is the worktree the caller stands in.
- `scripts/setup_run.sh <executor> <plan-path>`: step 4 in one call, run from inside the
  worktree. Creates the run dir, freezes the plan, writes `freeze.json`, renders `prompt.md`
  and prints the run dir path.
- `scripts/verify.sh <run-dir>`: step 6, check 2. Re-runs every line of the frozen plan's
  `## Closing verification` block inside the worktree and prints `<exit>  <command>` per
  line; exits 0 only when all rows are 0. Command output lands in `<run-dir>/verify.log`.
- Run dir: `~/.claude/delegate-runs/<repo>-<branch-slug>-<YYYYmmdd-HHMMSS>/` (slug: `/`
  becomes `-`).

## Procedure

**1. Resolve the plan.** Check that delegate v1 is installed and callable before creating a worktree. For agy the runner checks auto mode at startup. Never fall back to native. Print the Suggested goal line (section below) before resolving
the plan. The path argument if given, otherwise this session's plan file; if
several exist under `~/.claude/plans/`, the one this session wrote, else the newest by
mtime, and say which. It must contain a `## Steps` section; if it doesn't, stop and
identify the missing section. An actionable approved plan need not have been produced
by a particular skill.

**2. Ground.** In the launch checkout: `grounded_sha=$(git rev-parse HEAD)`. The checkout
must be clean, or uncommitted work would not reach the worktree and the plan may have been
grounded against it: stop and ask. The check runs from the top level, because a pathspec
resolves against the cwd and a launch from a subdirectory would miss dirty files elsewhere
in the repo (earlier worktrees live under `.claude/worktrees` untracked, hence the exclude):

    git -C "$(git rev-parse --show-toplevel)" status --porcelain -- ':!.claude/worktrees'

must be empty. Pick the branch name by the repo convention
(worktree-ship step 1). Not a git repo, or no commits: stop.

**3. Worktree at the exact grounded commit.**

    root=$(git rev-parse --show-toplevel)
    git worktree add "$root/.claude/worktrees/<name>" -b <branch> "$grounded_sha"

Then `EnterWorktree(path: "$root/.claude/worktrees/<name>")`. `EnterWorktree`'s own `name`
mode would base the worktree on `origin/<default>` instead of the commit the plan was
grounded against, which is why the worktree is created by hand first. In the worktree,
`git rev-parse HEAD` must equal `grounded_sha`; otherwise stop. If `git worktree add` fails
(typically: the branch already exists), stop and show the error.

**4. Freeze.** From inside the worktree, literal absolute path (the worktree checker rejects
an inline heredoc or `sed` here; a script by absolute path passes):

    DELEGATE_DIR=<delegate-skill-dir> bash <delegate-plan-skill-dir>/scripts/setup_run.sh <executor> <plan-path> [--model <m>] [--effort <e>]

It creates the run dir, copies the plan to `plan.md`, writes `freeze.json` (including the
resolved `model` and `effort`), renders
`prompt.md` (`wrapper.md` with its placeholders substituted, `{{SIMPLIFY}}` being the
executor's own cleanup skill, then `plan.md`) and prints the run dir path: note it. From
here `plan.md` is the contract, not the source file. On any setup error stop and report the diagnostic.

**5. Execute.** Invoke `Skill(skill: "delegate", args: "--prepared <run-dir>/request.json")` inline.
Record this run and the step 6 continuation first. For a resume append `--follow <run-dir>/follow.md --turn <reserved-turn>`.
The delegate skill runs one Monitor per CLI and handles stalls. Claude uses an inherited-permission
background general-purpose agent. It has no Monitor cap, stall events or cross-host resume.
Notify the operator. Wait for DELEGATE_DONE or terminal failure. Never treat launch as completion.

**6. Collect evidence even after failure.** Run

    bash <delegate-plan-skill-dir>/scripts/evidence.sh <run-dir>

A missing marker after a killed executor counts as exit 143. For other nonzero exits,
report failure with the current stderr.log and execution.json error. Never use an older turn.
Read `result.json` (the
executor's claims, may be absent) and `git.json` (authoritative: `base_sha`, `head_sha`,
`committed`, `files_touched`, `uncommitted`; missing or empty means the driver could not
read the worktree: outcome "failed", say so, and check `git.json.err` in the run dir). Re-hash the source plan with `python3 <delegate-plan-skill-dir>/scripts/portable.py sha256 <source-plan>`: if it differs
from `freeze.json.plan_sha256`, add a "source plan changed since freeze" note to the report;
never abort on it, the frozen copy was what ran. Decide the outcome, then write the single
report in step 7.

- `status: done`: verify it yourself, in this order, before believing it.
  1. `git.json.uncommitted` must be non-empty *unless* `git.json.committed` is true (a
     fence-breaking commit leaves a clean tree, so jump to check 4 rather than concluding
     nothing happened). An empty tree with `committed: false` means nothing was implemented,
     whatever `result.json` says: outcome "nothing implemented", and stop here. Checks 2 to 4
     only characterise what changed, so re-running the closing verification against an
     unmodified tree cannot change the outcome.
  2. **Re-run the plan's Closing verification in the worktree** with
     `bash <delegate-plan-skill-dir>/scripts/verify.sh <run-dir>` and quote its
     table verbatim. `result.json.steps` and `result.json.closing_verification` are model claims; this is the
     one place the report gets real test evidence, and it costs one command. A non-zero row,
     including a line that will not run, means the outcome is "implementation red" and the ship line
     is withheld.
  3. Judge each `git.json.files_touched` path semantically against the plan's "Out of scope" bullets
     (they are prose, not globs) and record a warning naming the path and the bullet it
     matches. This happens while a violation is still free to revert.
  4. `git.json.committed` must be false. If the executor committed anyway it broke the
     scope fence in `wrapper.md`: report it with the SHA and let the operator decide, and
     say plainly that the working tree is no longer the whole diff.

- `status: blocked`: judge `blocked_command` against the plan's Steps, their Verify
  commands, and its Closing verification commands. In-plan means both: the command is one of
  those, and its effects stay inside the worktree (a write to `$HOME` or elsewhere is not,
  even when the plan's Verify literally names it). Anything git-writing or `gh` is out of
  scope by construction, so a block on one of those is a wrapper violation, not a
  missing permission: report it, never widen the gate. If in-plan and
  `freeze.json.resumes < freeze.json.max_resumes`, resume via Resume mode with an explicit go-ahead naming the command, then return here. Otherwise the outcome is
  "blocked, operator decides".

- `status: stopped`: the operator's decision, but never on the executor's word alone. When
  `stop_reason` carries a failing command, re-run that exact command in the worktree yourself
  before reporting, whatever prefix it has. It is the same cheap evidence step `done` gets,
  and the executor cannot run the discriminators you can. Three outcomes: it passes, so the
  red did not reproduce; it fails but the command itself is at fault (a flag the project's
  real spine carries, a missing dep, a path outside the worktree), which is a plan defect, so
  quote it verbatim and the plan can be repaired in one edit; or it fails on its own terms,
  outcome "stopped: <stop_reason>".

  Reach for the cheap discriminators first, in the tree you already have: run the command the
  way the project actually runs it (the CI workflow is the reference), run it serially, or run
  only the suites the diff touches. A red that clears under any of them was never the diff's.
  Only when those settle nothing, add a throwaway worktree at `grounded_sha`, run the
  executor's exact command there, remove the worktree. Red at base is a pre-existing flake,
  likeliest when `stop_reason` begins with `flaky?` (a red that did not reproduce on the
  executor's own retry): say so and resume once, under the same `freeze.json.resumes < freeze.json.max_resumes` cap. Green at
  base implicates the diff: say the failure is unrelated by the plan but not by the evidence.
  If the command cannot run at base at all, which is common because a fresh worktree has no
  installed dependencies and the install step differs per stack, that is not evidence either
  way: say so and leave the call to the operator rather than building the environment. Beyond
  a `flaky?` red the base check exonerated, never resume a stop on your own. A stop naming an
  unresolved anchor is a plan defect too: quote it verbatim.

- `status: failed`, or `result.json` absent with `exit` not 143: outcome "failed", with the
  exit code and the last 30 lines of `executor.log`.

- `exit=143` or no `DELEGATE_DONE` line: outcome "cancelled / timed out (30m cap)". If
  `session.txt` is missing the run cannot be resumed; say so and offer a fresh
  `/delegate-plan`.

**7. Report, once, then stop.** Outcome line first. Then, as applicable: the `verify.sh`
table, the step table from
`result.json.steps` (labelled as the executor's claims), `git.json.files_touched` verbatim with fence
warnings, the `simplify: ran|skipped` line from `result.json.notes`, the source-plan note,
the worktree path, the run dir, and one before/after diagram per the `delta-diagrams` skill.

Close with the operator's menu. Print the first two lines only when your own re-run of the
closing verification is green, whatever `result.json.status` said. Add `--no-simplify` to the
second line only when the notes record `simplify: ran`:

      Review and ship:               /review-to-pr --model opus
      Ship without review:           /commit-open-pr [--no-simplify]
      Not finished:                  /delegate-plan <executor> --resume "<instruction>"
      Discard:                       git worktree remove --force <worktree>

Send one `PushNotification` carrying the outcome line (the tool drops it by itself when
the operator is at the terminal). Stop there. Do not review, stage, commit, push, or open a
PR in this session.

## Resume mode

`/delegate-plan <executor> --resume ["<instruction>"]` locates the run dir: if `$PWD` is a
worktree, the newest run dir whose `freeze.json.worktree` equals `$PWD`; otherwise (fresh
session in the main checkout) the newest run dir whose `freeze.json.worktree` is under this
repo's `.claude/worktrees/`, then `EnterWorktree(path)` into it first. Say which run dir was
picked. Check that the executor matches. For a finished legacy CLI run with no request.json,
run `bash <delegate-plan-skill-dir>/scripts/import_legacy.sh <run-dir>` once to preserve the original evidence and import its frozen settings. Stop on failure. Do not start a fresh turn
as a substitute. For Claude require the same live agent in this host session.

    bash <delegate-plan-skill-dir>/scripts/resume.sh <run-dir> [instruction]

Use the printed turn number in step 5. If interrupted before launch, repeat the same
reservation with the same instruction. It reuses the pending slot. A different pending
instruction, a failed reservation or a stale turn number requires inspecting the run first.
If the Monitor died and the CLI turn remains running, use delegate’s explicit recovery
procedure before reserving another turn. Repeat step 5 with --follow and --turn, then step 6. Only the plan
workflow reserves a resume. Delegate reuses the explicit session ID and frozen settings.

## Status mode

`/delegate-plan status [run-dir]`, or any mid-run "how is it going": run

    bash <delegate-plan-skill-dir>/scripts/status.sh [run-dir]

and print its output verbatim. That is the whole answer; do not read `executor.log`
yourself (it is hundreds of KB of JSONL), do not touch the Monitor, and do not add
interpretation beyond what the lines say. `phase: running` with a growing `tree` is
progress; `idle` is the same clock the stall detector uses, so it never disagrees with a
`DELEGATE_STALL`. A `finished` phase means step 6 is due (or already happened): the outcome
comes from that report, never from this snapshot.

Several delegations may run at once, one per worktree. The script resolves the run by the
worktree it is called from, exactly as resume mode does, and refuses rather than guessing
when the cwd is not a delegated worktree; pass the run dir explicitly in that case. The
operator can also run `/delegate-plan status` directly, or `! bash <the same command>` from
the prompt.

## Executor posture (auto mode)

Each executor runs in its CLI's auto mode, narrowed to what implementing needs:

- **codex**: `--approve-for-me` (Guardian auto-review over a workspace-write sandbox).
- **grok**: `--permission-mode auto`.
- **agy**: `--mode auto` only where supported.
- **copilot**: `--allow-all-tools` and `--allow-all-urls` with direct deny rules for
  common git writes and gh. This grants broad access. It cannot guarantee containment.
  Assisted approval alone denied a scratch file creation on 1.0.123. Preserve independent
  Git checks and never widen permissions to work around a blocked command.
- **claude**: a general-purpose subagent in this session's permission mode (it inherits
  it). No mechanical git fence: the wrapper's prose is the gate, and `git.json.committed`
  is the check. Model and effort from the flags or `config.json`.

The exact flags live in delegate/scripts/drivers.py. Model and effort defaults
live in `config.json`, never in this file or the drivers.

## Suggested goal

    /goal <PLAN-FILE> is delegated: freeze.json written, worktree HEAD shown equal to the grounded SHA, DELEGATE_DONE line shown, git.json shows a non-empty working tree and committed=false, the plan's closing verification re-run by me in the worktree and shown green with exit 0, files_touched printed and checked against the plan's Out of scope list, and the operator menu printed. Nothing staged, committed, pushed or PR'd by me; any DELEGATE_STALL line was surfaced with a PushNotification and waited out, never killed or resumed; any blocked status was judged against the plan and either resumed (resumes < max_resumes) or surfaced; any stopped status carrying a failing command was re-run by me before reporting, then surfaced, and resumed only when it was a flaky? red the base-commit check exonerated. Or stop after 20 turns.

## Don't

- Don't stage, commit, push, or open a PR here, and don't run `/code-review`. The menu in
  step 7 is where this skill ends.
- Don't use `EnterWorktree(name)`; it ignores the grounded commit.
- Don't trust `result.json` for what happened; `git.json` and your own re-run of the closing
  verification are the evidence. That holds on a `stopped` too: never report an executor's
  red without running it yourself.
- Don't resume a `stopped` run on your own, except a `flaky?` one the base-commit check
  exonerated. Don't resume `blocked` past `max_resumes` or for a command outside the plan.
- Don't widen an executor's gate to let it commit, push, or use `gh`. If it asks, the
  wrapper's scope fence was breached.
- Don't call `ExitWorktree`; the operator's next move happens in that worktree.
- Don't kill, resume, or poll a run on a `DELEGATE_STALL` line; notify and wait for
  `DELEGATE_DONE`. Don't run `/loop` to watch a delegation; the Monitor already wakes
  the session on stall and completion. An on-demand status question is answered by
  `scripts/status.sh`, never by reading `executor.log` or the Monitor.
- Don't edit `~/.codex/config.toml`, `~/.grok/config.toml` or `~/.copilot/config.json`;
  every override is on the CLI.
- Don't hardcode a model or effort anywhere in this skill; the flag wins, then
  `config.json`, then the harness default. Don't pass `model` or `effort` to the claude
  Agent call when it resolved to null; the subagent then inherits the session's value, which
  is what the operator expects.
