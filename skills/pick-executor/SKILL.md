---
name: pick-executor
description: "Suggest a CLI, model and effort for each part of an issue, plan or free-text task (plan and probe, build, review), with a one-line reason and a runner-up. Read-only; never launches a harness."
---

# Pick executor

Suggest who should do each part of the work. The operator decides and types the command. Never run a delegate skill, edit a file or change configuration.

## Input

A GitHub issue (read it with `gh issue view <n> --json title,body,labels,comments`), a plan path, or free text. With none, ask for one in a line and stop.

## Procedure

1. **Split the work into parts the existing chain can run:** plan and probe, build, review. A job that is all one kind gets one line, not three. Do not split one build across executors: `delegate-plan` takes one executor per plan.
2. **Read the project's exceptions.** (**Declared sections.** A project or a user can declare `## Executor routing`. Look for the heading in the instruction files loaded for this session, at user level and at project level (`CLAUDE.md`, `AGENTS.md`), and in any file one of them points to for that heading; read a pointed-to file before using it. When a section is declared nowhere, say so in one line and continue.) A matching exception wins over the general traits.
3. **Match each part to a CLI** with [strengths](references/strengths.md). If its "Last reviewed" date is more than 90 days before today, add one line saying the strengths may be stale. Pick a review CLI or model other than the build's when one is available.
4. **Resolve model and effort live, never from memory or from the strengths file.** In order: the operator's own words; then `delegate-plan` configuration (its tracked `config.json`, overridden by `${XDG_CONFIG_HOME:-~/.config}/delegate-plan/config.json`); then what the installed CLI lists:
   - Codex: `codex debug models` (JSON; entries with `visibility` `list`, efforts in `supported_reasoning_levels`).
   - Grok: `grok models`.
   - Antigravity: `agy models`.
   - Claude Code and Copilot: no listing command. Use a model only from the operator or configuration.
   - Inside T3, use the orchestrator's capabilities instead.

   When nothing names a model or effort, write `harness default`. Never invent a model name.
5. **Optional, only when the operator asks:** check a public leaderboard on the web and cite the page and its date in the reason. Store nothing from it.
6. **Print the output and stop.**

## Output

    Suggested executors for <issue, plan or task>
    - Plan and probe: <CLI>, <model or harness default>, <effort or harness default>. <one-line reason>. Runner-up: <CLI>.
    - Build: <CLI>, <model or harness default>, <effort or harness default>. <one-line reason>. Runner-up: <CLI>.
    - Review: <CLI>, <model or harness default>, <effort or harness default>. <one-line reason>. Runner-up: <CLI>.
    Project exceptions applied: <the line used, or "none declared">
    [Strengths last reviewed <date>, may be stale.]
    Next: <the command the operator would type, for example /delegate-ship codex @plan.md>

Write the reasons in the operator's language.
