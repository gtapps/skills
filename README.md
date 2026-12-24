# Personal agent skills

Reusable agent workflows for investigating tasks, planning, shipping code, and making reports or visuals. Each folder under `skills/` is one installable skill; install only what you need.

## Install

```bash
npx skills add gtapps/skills --agent claude-code --global
```

Pick skills when prompted, then start a fresh session. Leave `simplify` unselected to keep Claude Code's bundled `/simplify`. For another host, change `--agent`. Use `.` instead of `gtapps/skills` to install from this checkout; add `--skill <name>` to pick directly or `--list` to browse. See the [skills CLI](https://github.com/vercel-labs/skills#readme).

Update with `npx skills update <names> --global`. Edit skills in this repo, not in installed copies: updates overwrite them.

## Issue to PR in Claude Code

Every route starts with `/tackle-task`, which is read-only and ends in a verdict. Stop there on SKIP or DEFER.

| Task | Plan | Ship |
|---|---|---|
| Trivial: a clear fix of a few lines | None; fix it in the session | `/review-to-pr` |
| Simple: settled approach, few files | Plan mode, then `/plan-implementation` | `/clear`, then `/delegate-ship <executor> @<plan>` |
| Hard: open design choices or a wide blast radius | `/plan-pipeline`, or the steps below by hand | Same as simple |

Hard tasks by hand, in plan mode:

1. Draft the plan ("propose a plan"). Run `/grilling` first if requirements are still open.
2. Optional: `/delegate-plan-review <harness> [--model <m>] [--effort <e>] --verify`. Without `--verify`, run `/review-findings` on the review before changing the plan.
3. `/final-plan-check`.
4. `/plan-implementation`, last, so it encodes the reviewed decisions.

For example:

```text
/tackle-task https://github.com/OWNER/REPO/issues/123    # or @proposal.md
# discuss the verdict, then "propose a plan" in plan mode
/delegate-plan-review codex --effort high --verify
/plan-implementation
# approve the plan, then delegate from a clean context
/clear
/delegate-ship grok @~/.claude/plans/123-fix-timeout.md
```

- `plan-implementation` does not plan. It turns settled decisions into the `## Steps`, `## Closing verification` and `## Live gates` blocks, checked by `lint_plan.sh`, that `delegate-ship` runs, so use it whenever a fresh context or another executor implements.
- `plan-pipeline` runs grilling, grounding, optional design review, `plan-implementation` when needed, optional handoff review, and the final check with one approval. Plan mode is optional. Both external reviews use `delegate-plan-review --verify`; include optional `--model` and `--effort` flags with the harness in your answer at either review checkpoint.
- `delegate-ship` prints a `/goal` line; paste it so the session keeps going until the PR is open. If it stops to ask you, the goal ends; answer and paste the reprinted line.
- Plan executors are `agy` (where auto is available), `grok`, `codex`, `copilot`, or `claude`. `/delegate-plan status` checks a running delegation. `/delegate-plan` alone stops at verified, uncommitted changes; `/worktree-ship` has the current session implement instead. Personal defaults (model, effort, `max_resumes`) go in `~/.config/delegate-plan/config.json`.
- `review-to-pr` runs `/code-review` in a subagent with no session history. The host applies authorized fixes. `--model <m>` picks the reviewer's model (default: the session's) and `--level` the review level (default `high`).
- `/worktree-ship` ends with `review-to-pr`; `/worktree-ship --no-worktree` implements in the current checkout instead of a worktree.
- In Codex, Grok CLI, Copilot CLI, and Antigravity, the review runs read-only in a separate CLI process: the host's own CLI by default, or another with `--reviewer claude|codex|grok|copilot|agy`. The host checks each finding and applies the confirmed ones through `review-findings`.
- On a Codex host the reviewer command needs escalated permissions. With a private repository, Codex's automatic approval (`codex --approve-for-me`) refuses to send the diff to the reviewer unless your request approves it.
- `copilot -p` reads only the working directory, so launch it with `--add-dir` for the installed skills directory.
- Nothing here merges; an open PR still needs review.

Already have the changes? Use `/commit`, `/commit-push`, `/commit-open-pr`, or `/open-pr`.

## Hosts

Invoke skills as `/name` in Claude Code, Copilot CLI, and Antigravity, or `$name` in Codex and Grok CLI.

- **Claude Code only:** `delegate`, `plan-pipeline`, `delegate-plan`, `delegate-plan-review`, `delegate-ship`. Targets include Codex, Grok, Copilot, Antigravity and Claude. See the capability notes for workflow restrictions.
- **Separate instructions per host:** `worktree-ship`, `review-to-pr`, `plan-to-artifact`, `task-report`, `probe`, `wrap`.
- Other skills share instructions but depend on the host's tools. The installer does not enforce these limits.

In Codex, Grok CLI, Copilot CLI, or Antigravity: `tackle-task`, draft a plan, `final-plan-check`, then `worktree-ship`.

## Claude Code cloud sessions

Cloud sessions and project threads don't read the skills installed on your machine. [`marketplace.json`](.claude-plugin/marketplace.json) publishes the issue-to-PR skills as the `cloud-ship` plugin, read from the same `skills/` folder:

1. On [claude.ai/customize/plugins](https://claude.ai/customize/plugins), choose **Add > Add marketplace** and enter `gtapps/skills`.
2. Turn on **Sync automatically** for the marketplace, then add `cloud-ship`.
3. Start a new cloud session. Plugin skills carry the plugin's name: use `/cloud-ship:worktree-ship --no-worktree`, since the session already has its own clone.

The plugin has no `version`, so every commit to `skills/` on `main` is an update. It also syncs to Claude Code on your machine; [turn it off there](https://code.claude.com/docs/en/plugins/loading#control-which-synced-plugins-load) if you installed the skills with the CLI.

## Project and user sections

The skills hold mechanisms only. Rules that belong to one project, or to one person, are declared outside this repo and read when a skill needs them.

| Heading | What it holds | Read by |
|---|---|---|
| `## Planning lenses` | Questions every plan must answer | `final-plan-check`, `tackle-task` |
| `## Verification rows` | "If the change touches X, also run Y" | `plan-implementation`, `worktree-ship` |
| `## Executor environment` | Variables or command prefixes an external executor needs | `plan-implementation` |
| `## Executor routing` | Exceptions to the general executor suggestions, and model, effort and reviewer defaults for T3 work | `pick-executor`, `t3-tackle-issues` |

Put a heading in your user instructions for rules you want everywhere, in a project's `CLAUDE.md` or `AGENTS.md` for rules of that project, or in a file one of those points to. Every section is optional. A skill that finds none says so in one line and continues with its defaults.

## Skills

**Planning and review**

| Skill | What it does |
|---|---|
| [tackle-task](skills/tackle-task/SKILL.md) | Investigates an issue or proposal and recommends whether to proceed; read-only |
| [pick-executor](skills/pick-executor/SKILL.md) | Suggests a CLI, model and effort for each part of the work; read-only |
| [plan-pipeline](skills/plan-pipeline/SKILL.md) | Runs the whole planning chain, ending in one approval; plan mode is optional |
| [plan-implementation](skills/plan-implementation/SKILL.md) | Turns settled decisions into an executor-ready plan |
| [final-plan-check](skills/final-plan-check/SKILL.md) | Critiques a plan against the code, scope, and complexity |
| [delegate](skills/delegate/SKILL.md) | Ask one or more local harnesses, compare answers and resume named sessions |
| [delegate-plan-review](skills/delegate-plan-review/SKILL.md) | Gets a second opinion from another harness; `--verify` checks it first |
| [review-findings](skills/review-findings/SKILL.md) | Verifies review findings against the code; fixes only on request |
| [plan-to-artifact](skills/plan-to-artifact/SKILL.md) | Renders a plan and its review trail as a page |

**Implementation and publishing**

| Skill | What it does |
|---|---|
| [delegate-plan](skills/delegate-plan/SKILL.md) | Another executor implements in a worktree; stops before committing |
| [delegate-ship](skills/delegate-ship/SKILL.md) | `delegate-plan`, then re-verification, code review, commit, and PR |
| [worktree-ship](skills/worktree-ship/SKILL.md) | This session implements in a worktree and opens a PR |
| [review-to-pr](skills/review-to-pr/SKILL.md) | Commits finished work, has a fresh-context reviewer check it, applies the fixes, and opens the PR |
| [simplify](skills/simplify/SKILL.md) | Behavior-preserving cleanup of a diff |
| [commit](skills/commit/SKILL.md) | Cleanup, precise staging, and a local commit |
| [commit-push](skills/commit-push/SKILL.md) | Commits and pushes the current branch |
| [commit-open-pr](skills/commit-open-pr/SKILL.md) | Commits and opens a PR |
| [open-pr](skills/open-pr/SKILL.md) | Publishes existing work as a PR |

**Investigation and reporting**

| Skill | What it does |
|---|---|
| [probe](skills/probe/SKILL.md) | Answers questions about Claude Code behavior with a real session, or from saved results |
| [task-report](skills/task-report/SKILL.md) | Debriefs completed work with its changes and evidence |
| [wrap](skills/wrap/SKILL.md) | Closes a session: learnings, close steps, loose ends |

**Visuals**

| Skill | What it does |
|---|---|
| [artifact-design](skills/artifact-design/SKILL.md) | Self-contained HTML reports, dashboards, and explainers |
| [artifact-diagramming](skills/artifact-diagramming/SKILL.md) | Mechanism diagrams inside an HTML page |
| [delta-diagrams](skills/delta-diagrams/SKILL.md) | Behavioral before/after flows and decision branches; shared across hosts |
| [dataviz](skills/dataviz/SKILL.md) | Accessible charts |
| [canvas-design](skills/canvas-design/SKILL.md) | Static PNG or PDF posters and artwork |
| [algorithmic-art](skills/algorithmic-art/SKILL.md) | p5.js generative art with an interactive viewer |

`delegate-plan` and `delegate-plan-review` require `delegate` v1. Install them together. The shared runner targets Linux, macOS (Apple Silicon and Intel) and WSL2 Ubuntu with Python 3.10+ and `jsonschema`. Plan workflows use Git, jq and Bash 3.2+. See [installation and platform coverage](skills/delegate/references/platforms.md) for macOS setup, WSL2 filesystem guidance and the limits of offline CI. Live CLI probes cover Linux only. Run `/delegate doctor` to check availability. Existing legacy runs retain their logs and IDs. Finish active plan runs before upgrading.

Try `/delegate codex,grok Compare these two approaches`, `/delegate claude --name caching Research cache invalidation`, then `/delegate --resume caching What changes across regions?`. General delegation supports Antigravity with explicit native permissions or supported auto mode. [Capability notes](skills/delegate/references/capabilities.md) cover restrictions.

**Dependencies:** `final-plan-check` uses the contract checklist in `plan-implementation`. `worktree-ship` (every host) and `delegate-ship` call `review-to-pr`, which calls `commit` and `open-pr`, plus `code-review` in Claude Code, or `review-findings` and a reviewer CLI on the other hosts. `commit-open-pr` calls `commit` and `open-pr`. `delta-diagrams` uses `artifact-design` for HTML pages; inline diagrams need no companion skill. Some skills need skills from outside this repo: `grilling` for `plan-pipeline`, `code-review` for `delegate-ship` and `review-to-pr`, and `babysit-prs` for PR follow-up.

<details>
<summary>Saved Claude Code selection</summary>

```bash
npx skills add . --agent claude-code --global --skill \
  tackle-task pick-executor delegate delegate-plan delegate-plan-review delegate-ship \
  plan-pipeline plan-to-artifact probe task-report worktree-ship review-to-pr wrap \
  plan-implementation commit-open-pr commit commit-push open-pr \
  final-plan-check review-findings
```

It uses Claude Code's bundled `/simplify` and leaves out the visual skills.

</details>

<details>
<summary>Authoring</summary>

Each `skills/<name>/SKILL.md` is the entrypoint; scripts, references, and assets stay in that folder. Skills with separate host instructions keep them in `references/claude.md` and `references/agents.md`. For live editing, symlink a user-scope skill folder to `skills/<name>` in this checkout, and don't install over that link.

</details>

Bundled license files and font notices stay with their assets. The repository has no overall license.

## T3 Code (opt-in)

The `t3-*` skills form an independent development workflow. Existing commands and standalone CLI delegation keep working without T3. Install the T3 family and its companion skills for the providers doing the work. For example, from this checkout:

```sh
npx skills add . --agent codex --global --skill \
  t3-delegate t3-tackle-issues tackle-task \
  t3-plan-pipeline t3-delegate-plan-review t3-delegate-plan t3-delegate-ship \
  t3-worktree-ship t3-review-to-pr plan-implementation final-plan-check \
  review-findings simplify commit open-pr delta-diagrams
```

Install grilling separately for the planning pipeline. Repeat for Claude Code with `--agent claude-code` and omit simplify to use the bundled version. Restart the provider session after installation. Use [T3's skill picker](https://t3.codes/docs/composer) and select available reviewer or executor models by [mention](https://t3.codes/docs/subagents).

| Example | Outcome |
| --- | --- |
| [`$t3-delegate`](skills/t3-delegate/SKILL.md) | Delegate an outcome, verify the return and report in the original conversation |
| [`$t3-tackle-issues`](skills/t3-tackle-issues/SKILL.md) | Investigate open issues of any repository without edits, summarize each verified result as it arrives, then compare dependencies and shipping order |
| [`$t3-plan-pipeline`](skills/t3-plan-pipeline/SKILL.md) | Ground a proposal, review and request approval |
| [`$t3-delegate-plan-review --verify`](skills/t3-delegate-plan-review/SKILL.md) | Check an independent critique against the repository |
| [`$t3-delegate-plan`](skills/t3-delegate-plan/SKILL.md) | Leave verified changes unstaged in an isolated checkout |
| [`$t3-delegate-ship`](skills/t3-delegate-ship/SKILL.md) | Delegate implementation, then verify and publish from the parent |
| [`$t3-worktree-ship`](skills/t3-worktree-ship/SKILL.md) | Implement and deliver from the assigned thread |
| [`$t3-review-to-pr high with @opus`](skills/t3-review-to-pr/SKILL.md) | Review finished work, apply verified fixes and publish eligible changes |

For implementation, supply the approved plan explicitly. Direct T3 review defaults to the session model at high effort. Delegated shipping defaults to Claude Opus at high effort. All three shipping commands accept `--no-fix` to skip cleanup and review edits. Unresolved blockers prevent publication. Use the provider's own review command for a report without shipping.

### Validation and prerequisites

Use Git, Bash and Python 3.10+ for the plan verifier. Shipping requires authorized T3 forge tools. For an existing tmux or Docker Hermit, run [hermit-t3-setup](skills/hermit-t3-setup/SKILL.md) on the operator side. Choose the direction you need.

- **Chat with a Hermit from T3** using the [ACP relay](skills/hermit-t3-setup/references/relay.md). Chat alone needs no outbound access.
- **Check or update T3 adapters after a relay release** using [adapter maintenance](skills/hermit-t3-setup/references/upgrade.md). Start with a read-only audit.
- **Launch T3 workers from a Hermit** using [outbound MCP](skills/hermit-t3-setup/references/mcp.md). Outside residents need [external T3 access](https://t3.codes/docs/outside-agents) and an eligible helper workspace. See the [Claude Code resident guide](skills/t3-delegate/references/setup.md) for connectivity checks.
- **Track resident assignments** with optional [hermit-t3-run](skills/hermit-t3-run/SKILL.md), installed alongside t3-delegate. Local watch hints require separate CLI owner authority. MCP verifies results.

| Route | Evidence and limits |
| --- | --- |
| Offline fixtures | Run `python3 -B -m unittest discover -v -s tests/t3` for packaging and verification checks |
| T3 0.1.16 isolated Codex worker | Verified distinct checkout at parent SHA, untracked handoff visible to owner and stop on missing anchor |
| External Claude Code 2.1.351 with T3 0.1.16 | A background Haiku waiter woke an isolated coordinator after short Luna and Haiku scratch runs. The coordinator verified a Luna correction. Antigravity authentication failed. Live resident delivery, restart recovery and long waits remain unverified. |
| Provider review and delivery | Native invocation, isolated fix recovery, cancellation, external resident supervision and remote publication still need live validation before relying on them |

To remove this route, uninstall only the `t3-*` skills. If retiring the original development workflows instead, keep the independent companions above and general-purpose delegate.
