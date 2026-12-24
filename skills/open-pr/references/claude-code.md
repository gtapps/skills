# Claude Code review handoff

After opening or finding the PR, print this follow-up command for the operator. Do not activate the goal unless asked. In a cloud session, where `gh pr` fails, print it with both `gh pr list` mentions replaced by `gh api --paginate repos/<owner>/<repo>/pulls`.

```text
/goal gh pr list shows zero open non-draft PRs with unaddressed review findings: each reviewed, confirmed findings applied and pushed with tests green, false findings refuted in a PR comment. Final gh pr list output shown as proof. Or stop after 20 turns.
```
