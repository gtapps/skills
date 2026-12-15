---
name: worktree-ship
description: "Implement an approved plan in a Git worktree, verify it, and publish a pull request. Does not create the implementation plan."
argument-hint: "[--no-worktree] [--level <l>] [--model <m>] [--reviewer <r>] [plan]"
---

# Worktree Ship

Choose the workflow for the host running this skill, not the model provider, delegated executor, or harness being tested:

- Claude Code: read [the Claude workflow](references/claude.md).
- Codex, Grok CLI, Copilot CLI, or Antigravity (agy): read [the agents workflow](references/agents.md).

Read only the matching workflow and preserve its model-specific instructions. If the host is unclear or not listed, ask which workflow applies.

Resource paths such as `scripts/` and `references/` in the workflow are relative to this skill's package root, the directory containing this `SKILL.md`. Resolve `<name-skill-dir>` placeholders to the absolute installed directory of the named skill before executing a command; they are not literal shell syntax. Keep model and executor choices as specified by the selected workflow.
