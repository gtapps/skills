---
name: t3-tackle-issues
description: Compare GitHub issues of one repository from a T3 thread or an authorized outside resident, with one read-only investigation per issue and optional provider, model and effort per worker.
---

# Compare issues

Read one issue per line, such as `#1589 opus --effort high` or `1601`. Accept numbers with or without #, optional provider or model, and bare effort or --effort. For omissions use the defaults below. Show the resolved repository and checkout, parsed settings and unparsed lines. Merge compatible duplicates in input order. Ask about conflicting settings and hold only those issues. If none parse, ask for the list.

Resolve one repository and its main checkout first. Use the one the operator names, else the one the loaded instructions assign to issue work, else the current checkout. Read owner/repo from that checkout's `origin` remote, since `gh` can default to another remote. Ask if more than one fits.

Run `gh issue view N -R <owner/repo> --json number,state,title,body,url` once per issue. Skip confirmed closed or missing issues. Mark access errors and ambiguous failures unverified with the reason. Pass related numbers from shared paths, possible duplicates or dependencies as leads.

Follow [t3-delegate](../t3-delegate/SKILL.md) for each verified open issue in input order. Launch independent investigations in parallel. Keep the issue number, model selection and returned identity together.

- Inside T3, verify the parent is in a checkout of that repository and use `delegate_task` with shared isolation.
- Outside T3, keep the resident at its launch root. Resolve the T3 project by the exact path of the main checkout, never by title. Use external MCP to launch one `t3_thread_launch` per issue with its own worktree: `workspaceStrategy: {"type":"worktree","baseRef":"origin/<default branch>","startFromOrigin":true,"branch":"<type>/<N>-<slug>"}`, with the branch named by the repository's own convention if it has one. An approved build continues in that same thread through `t3-worktree-ship`, never in a new one. Follow each run independently using the shared completion procedure. Hermit residents using `hermit-t3-run` retain the combined reply here. If access or required controls are missing, mark the affected issue blocked.

Defaults for model, effort and reviewer: (**Declared sections.** A project or a user can declare `## Executor routing`. Look for the heading in the instruction files loaded for this session, at user level and at project level (`CLAUDE.md`, `AGENTS.md`), and in any file one of them points to for that heading; read a pointed-to file before using it. When a section is declared nowhere, say so in one line and continue.) Use its lines for T3 work. The operator's words for an issue win, then the project's lines, then the user's. With nothing declared, inherit this thread's model inside T3. Outside T3 use the T3 project's default model, or ask once for the whole batch. After approval, apply the declared build settings to the same thread with `t3_thread_configure` before the build, and pass the declared reviewer to `t3-worktree-ship`.

Send this [tackle-task](../tackle-task/SKILL.md) brief with the placeholders and leads filled in. Add any rule the loaded instructions require in every worker or helper brief. The worker loads the repository's own instructions from its checkout, so do not repeat them.

For a re-run, second opinion or model comparison, add only the scope notes the operator gave. Leave out earlier findings, recommendations and any overlap leads they did not ask for, so the new read stays independent.

> Use the tackle-task skill on <issue URL>. Work in your assigned checkout (outside T3 launches: the worktree T3 gave this thread). First confirm its path and that HEAD is <expected SHA>. Pass `-R <owner/repo>` to every gh command. Investigation only. No edits, issue changes or commits. Follow the repository's own instructions. Check what the project and its platform already provide before proposing a mechanism, and cite sources. Check the overlap leads and return the full report for #N only.

As each investigation finishes, check the returned revision and evidence. Reject partial or stale results. Immediately give the caller one summary per verified issue with the issue number, verdict, recommendation and open question count. Use unknown for an unavailable count and N/A for a verdict without a recommendation. The invoking skill or host decides how to present progress.

Once all issues settle, return one combined report to the original conversation. Keep every issue in the table, including skipped, unverified, blocked and failed rows. Separate confirmed dependencies from possible overlap. Use reported intent, N/A for Nothing to do and unknown when unavailable. Suggest order only for shipping recommendations supported by evidence.

| Issue | Verdict | Intent | Recommendation | Dependencies or conflicts | Suggested order |
|---|---|---|---|---|---|
