---
name: pick-executor
description: "Suggest a CLI, model and effort for each part of an issue, plan or free-text task (plan and probe, build, review), with a one-line reason and a runner-up. Read-only; never launches a harness."
---

# Pick executor

Suggest who should do each part of the work. The operator decides and types the command. Never run a delegate skill, edit a file or change configuration.

## Input

A GitHub issue (read it with `gh issue view <n> --json title,body,labels,comments`), a plan path, or free text. With none, ask for one in a line and stop.

## Procedure

1. **Split the work into parts the existing chain can run.** A job that is all one kind gets one line, not three. Do not split one build across executors: `delegate-plan` takes one executor per plan. Each part has a runner, and only that runner's executors can be suggested for it:

   | Part | Runner | Executors |
   |---|---|---|
   | Plan and probe | a Claude Code session or helper; `delegate-plan-review` to review an existing plan; `/delegate <cli>` or a T3 thread for an investigation | Claude Code; codex, grok, copilot, claude for plan review; codex, grok, agy for an investigation |
   | Build | `delegate-plan` (also inside `delegate-ship`) | codex, grok, copilot, agy, claude |
   | Review | `delegate-ship` (fixed Opus at high), or `review-to-pr --model <m>` | a Claude model in a `/code-review` subagent |

   An orchestrator or resident never takes a part itself; every part goes to a helper or thread.

2. **Read the project's exceptions.** (**Declared sections.** A project or a user can declare `## Executor routing`. Look for the heading in the instruction files loaded for this session, at user level and at project level (`CLAUDE.md`, `AGENTS.md`), and in any file one of them points to for that heading; read a pointed-to file before using it. When a section is declared nowhere, say so in one line and continue.) A matching exception wins over the general traits.
3. **Match each part to an executor** from its row above, using [strengths](references/strengths.md), and only among CLIs that `/delegate doctor` shows installed. Say in one line which were skipped as not installed. If the strengths file's "Last reviewed" date is more than 90 days before today, add one line saying the strengths may be stale.
4. **Resolve model and effort live, never from memory or from the strengths file.** In order: the operator's own words; the runner's user then tracked `config.json` (`${XDG_CONFIG_HOME:-~/.config}/<runner>/config.json`, then the installed skill's own); `delegate`'s user then tracked `config.json`; then what the CLI lists: `codex debug models` (JSON; entries with `visibility` `list`, efforts in `supported_reasoning_levels`), `grok models`, `agy models`. Claude Code and Copilot have no listing command, and inside T3 the orchestrator's capabilities apply instead. When nothing names a model or effort, write `harness default`. Never invent a model name.
5. **Optional, only when the operator asks:** check a public leaderboard on the web and cite the page and its date in the reason. Store nothing from it.
6. **Print the output and stop.**

## Output

    Suggested executors for <issue, plan or task>
    - Plan and probe: <CLI>, <model or harness default>, <effort or harness default>. <one-line reason>. Runner-up: <CLI>.
    - Build: <CLI>, <model or harness default>, <effort or harness default>. <one-line reason>. Runner-up: <CLI>.
    - Review: <CLI>, <model or harness default>, <effort or harness default>. <one-line reason>. Runner-up: <CLI>.
    Project exceptions applied: <the line used, or "none declared">
    [Strengths last reviewed <date>, may be stale.]
    Next: <the commands the operator would type, for example /delegate-ship codex @plan.md>

Next names each part's runner, never the orchestrator or resident that called this skill. When the review should not be `delegate-ship`'s fixed Opus at high, print `/delegate-plan <executor> @plan.md` followed by `/review-to-pr --model <m>` instead of `/delegate-ship`.

Write the reasons in the operator's language.
