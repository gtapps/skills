---
name: t3-tackle-issues
description: Compare gtapps/hermitd issues from a T3 thread or an authorized outside resident with one read-only investigation per issue and optional provider, model and effort per worker.
---

# Compare hermitd issues

Read one issue per line, such as `#1589 opus --effort high` or `1601`. Accept numbers with or without #, optional provider or model, and bare effort or --effort. Use T3 defaults for omissions. Show parsed settings and unparsed lines. Merge compatible duplicates in input order. Ask about conflicting settings and hold only those issues. If none parse, ask for the list.

Run `gh issue view N -R gtapps/hermitd --json number,state,title,body,url` once per issue. Skip confirmed closed or missing issues. Mark access errors and ambiguous failures unverified with the reason. Pass related numbers from shared paths, possible duplicates or dependencies as leads.

Follow [t3-delegate](../t3-delegate/SKILL.md) for each verified open issue in input order. Launch independent investigations in parallel. Keep the issue number, model selection and returned identity together.

- Inside T3, verify the parent is in the Core checkout below and use `delegate_task` with shared isolation.
- Outside T3, keep the resident at its launch root. Resolve the T3 project by the exact Core checkout below. Use external MCP to launch one `t3_thread_launch` per issue with `workspaceStrategy: {"type":"root"}`. Follow each run independently using the shared completion procedure. Hermit residents using `hermit-t3-run` retain the combined reply here. If access or required controls are missing, mark the affected issue blocked.

Send this [tackle-task](../tackle-task/SKILL.md) brief with N and the leads filled in. Include the verified Core HEAD and require the worker to confirm the checkout and revision before investigating.

> In /home/gtapps/Projects/gtapps/hermitd/projects/hermitd run /tackle-task #N. Investigation only. No edits, issue changes or commits. hermitd is channel agnostic and language agnostic. It sells full customizability, so prefer extension points (skills, routines, hooks, config, mods) over hard-coded behavior. Check the overlap leads and return the full report for #N only.

As each investigation finishes, check the returned revision and evidence. Reject partial or stale results. Immediately give the caller one summary per verified issue with the issue number, verdict, recommendation and open question count. Use unknown for an unavailable count and N/A for a verdict without a recommendation. The invoking skill or host decides how to present progress. Do not send a separate chat reply for each issue.

Once all issues settle, return one combined report to the original conversation. Keep every issue in the table, including skipped, unverified, blocked and failed rows. Separate confirmed dependencies from possible overlap. Use reported intent, N/A for Nothing to do and unknown when unavailable. Suggest order only for shipping recommendations supported by evidence.

| Issue | Verdict | Intent | Recommendation | Dependencies or conflicts | Suggested order |
|---|---|---|---|---|---|
