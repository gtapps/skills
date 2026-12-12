# Harness capabilities

Checked 2026-12-12 on Linux. Use `/delegate doctor` for current versions. Recheck account availability after updates. The entries below are low-tier probe choices, never defaults for user work. Eligibility and relative cost vary by account. No universal price ordering was verified.

| Harness | Minimum-tier probe choice | Auto behavior and live evidence |
|---|---|---|
| Codex 0.177.1 | `gpt-5.6-luna`, low | Lowest Luna generation visible in the local catalog. `exec --approve-for-me` uses auto review with workspace writes. This adapter enables workspace network access in auto. Resume restores the same approval settings. Structured implementation and resume passed in a scratch worktree. |
| Claude Code 2.1.346 | `claude-haiku-5-5`, low | `--permission-mode auto` verified in init events. Haiku 4.5 lacks auto. Native Agent inherits the host mode and has no independent auto switch. |
| Copilot 1.0.123 | `claude-haiku-5.5`, low | The lightweight effort-capable Haiku option. `--assisted-approval` denied a simple print-mode scratch write. Auto here preserves the plan driver's `--allow-all-tools --allow-all-urls` with common Git write commands and gh denied. This is broad access, not an isolated sandbox. Confirm scope before using it. Autopilot and automatic model selection are different features. |
| Antigravity 1.5.29 | `gemini-4-hydrogen-low`, low | Direct `--mode auto` passed a scratch write and conversation resume without fallback warnings after the host added an agy-specific AppArmor profile. The runner passed auto write and resume using AGY’s own startup event. It withholds the prompt until init and checks for fallback warnings. Native structured output passed. |
| Grok 1.0.106 | `grok-4.5`, low | The signed-in catalog lists low as the minimum for 4.5. With `--permission-mode auto`, a scratch write, explicit resume and schema validation passed. The init event reported `default`, so the active approval mode remains unconfirmed. |

Sources include installed help, [Claude auto mode](https://code.claude.com/docs/en/permission-modes), [GitHub CLI model choices](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference), [Google model availability](https://antigravity.google/docs/models/), [Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna) and the [delegate-skills comparison](https://github.com/amElnagdy/delegate-skills). This implementation uses the repository's original workflows.

## Access and tool selection

| Capability | Codex | Grok | Copilot | agy | Claude CLI |
|---|---|---|---|---|---|
| Prompt and explicit resume | Passed | Passed | Passed | Passed | Passed |
| Read-only file probe | Passed | Read passed, write denied | Passed | Refused | Passed |
| Tool-free chat | Refused | Refused | Refused | Refused | Passed |
| Web request with --web | Search observed | Fetch observed | Fetch observed | No explicit switch | Fetch observed |
| Structured output | Schema and validation | Schema and validation | Caller supplies instructions, local validation | Native schema passed | Schema flag, local validation |
| Attachments on initial turn | --image | Unsupported by adapter | --attachment | Unsupported by adapter | Unsupported by adapter |

- Native delegates use local CLI settings. Tools, hooks, MCP, browser, skills and provider access vary by installation. Native access can write. No automatic guarantee of browser, skills, search or MCP availability. Check actual tool events before claiming use. The agy init listed browser tools. Copilot reported skill discovery. No end-to-end browser or MCP action was tested.
- Read-only controls workspace edits, not confidentiality or provider retention. Codex uses a read-only sandbox. Claude CLI restricts tools to Read, Glob and Grep, adding web tools only on request. Copilot exposes view, glob and grep with optional web tools. Grok uses dontAsk and explicit Edit and Write deny rules inherited from review. These policies are not interchangeable with OS isolation. On sensitive material minimize inputs and inspect configured tools first.
- Native Claude agents support Plan (read-only review) and general-purpose (host permissions). Live Plan delegation passed. The agent ticket is host-local. Use Claude CLI for cross-session conversations.
- Copilot, Claude and Codex read stdin. Grok reads a prompt file. Antigravity auto uses streaming stdin. Native Antigravity uses a command-line argument subject to OS length and process visibility limits. Avoid secrets in argv. Raw mode avoids host framing. Native CLI hooks and system prompts still apply.
- CLI execution runs one turn per process. The log lives at turns/NNN/executor.log, stderr beside it. Usage fields vary by version. Never infer zero cost from missing metrics. Run directories contain private material and persist until the operator removes them.
- No usage of flags that skip all permission prompts on Claude, Codex, Grok or Antigravity. Copilot auto is the broad exception described above. Auto and native are optional. A read-only or chat request that cannot be enforced fails without a permissions downgrade.
