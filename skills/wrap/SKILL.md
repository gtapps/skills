---
name: wrap
description: "Close an operator session: record learnings, complete project close requirements, and report loose ends. Does not commit, push, or open a PR."
---

# Wrap

Choose the workflow for the host running this skill, not the model provider, delegated executor, or harness being tested:

- Claude Code: read [the Claude workflow](references/claude.md).
- Codex, Grok CLI, Copilot CLI, or Antigravity (agy): read [the agents workflow](references/agents.md).

Read only the matching workflow and preserve its model-specific instructions. If the host is unclear or not listed, ask which workflow applies.

Resource paths such as `scripts/` and `references/` in the workflow are relative to this skill's package root, the directory containing this `SKILL.md`. Resolve `<name-skill-dir>` placeholders to the absolute installed directory of the named skill before executing a command; they are not literal shell syntax. Keep model and executor choices as specified by the selected workflow.
