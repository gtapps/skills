---
name: t3-tackle-issues
description: Compare gtapps/hermitd issues in T3 with one read-only investigation per issue and optional provider, model and effort per child.
---

# Compare hermitd issues

Read one issue per line, such as `#1589 opus --effort high` or `1601`. Accept numbers with or without #, optional provider or model, and bare effort or --effort. Use T3 defaults for omissions. Show parsed settings and unparsed lines. Merge compatible duplicates in input order. Ask about conflicting settings and hold only those issues. If none parse, ask for the list.

Run `gh issue view N -R gtapps/hermitd --json number,state,title,body,url` once per issue. Skip confirmed closed or missing issues. Mark access errors and ambiguous failures unverified with the reason. Pass related numbers from shared paths, possible duplicates or dependencies as leads.

Follow [dispatch and return](../t3-delegate-plan/references/dispatch.md) for T3 children. Check orchestrator_capabilities once before the first launch. Verify the parent is in the core checkout below. Use `delegate_task` with `isolation: "shared"` for each verified open issue in input order. Verify each provider, model and effort. Never silently substitute. Send this [tackle-task](../tackle-task/SKILL.md) brief with N and the leads filled in.

> In /home/gtapps/Projects/gtapps/hermitd/projects/hermitd run /tackle-task #N. Investigation only. No edits, issue changes or commits. hermitd is channel agnostic and language agnostic. It sells full customizability, so prefer extension points (skills, routines, hooks, config, mods) over hard-coded behavior. Check the overlap leads and return the full report for #N only.

Use completion events without polling and task_cancel for cancellation. Reject partial or stale results. Once settled, keep every issue in the table, including skipped, unverified, blocked and failed rows. Separate confirmed dependencies from possible overlap. Use reported intent, N/A for Nothing to do and unknown when unavailable. Suggest order only for shipping recommendations supported by evidence.

| Issue | Verdict | Intent | Recommendation | Dependencies or conflicts | Suggested order |
|---|---|---|---|---|---|
