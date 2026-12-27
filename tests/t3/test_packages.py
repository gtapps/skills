from pathlib import Path
import re
import unittest


SKILLS = Path(__file__).resolve().parents[2] / "skills"
OLD = {"delegate-plan", "delegate-plan-review", "delegate-ship",
       "worktree-ship", "review-to-pr", "plan-pipeline"}
NEW = {"t3-" + name for name in OLD} | {"t3-tackle-issues", "t3-delegate"}
CALLERS = {"t3-delegate-plan", "t3-delegate-plan-review",
           "t3-review-to-pr", "t3-tackle-issues", "hermit-t3-run"}


class Packages(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual({p.name for p in SKILLS.glob("t3-*")}, NEW)
        for name in NEW | {"hermit-t3-run"}:
            text = (SKILLS / name / "SKILL.md").read_text()
            self.assertTrue(text.startswith(f"---\nname: {name}\ndescription: "))
            self.assertIn("\n---\n", text)

    def test_independent_installations(self):
        for package in SKILLS.glob("*/SKILL.md"):
            name = package.parent.name
            forbidden = OLD if name in NEW else NEW
            if name == "hermit-t3-run":
                forbidden = NEW - {"t3-delegate"}
            names = "|".join(map(re.escape, sorted(forbidden)))
            for doc in package.parent.rglob("*.md"):
                text = doc.read_text()
                self.assertNotRegex(text, rf"(?<![\w-])(?:{names})(?![\w-])", str(doc))
                if name not in NEW | {"hermit-t3-run"}:
                    continue
                self.assertNotRegex(text, r"delegate\.py|drivers\.py|review\.sh|delegate-runs")
                for link in re.findall(r"\]\(([^)#]+)\)", text):
                    if "://" in link:
                        continue
                    target = (doc.parent / link).resolve()
                    if ((name in CALLERS and target == SKILLS / "t3-delegate/SKILL.md")
                            or (name == "t3-tackle-issues" and target == SKILLS / "tackle-task/SKILL.md")):
                        self.assertEqual(doc, package)
                    else:
                        self.assertIn(package.parent.resolve(), target.parents)
                    self.assertTrue(target.is_file(), link)

    def test_resident_monitoring(self):
        run = (SKILLS / "hermit-t3-run/SKILL.md").read_text()
        shared = (SKILLS / "t3-delegate/references/completion.md").read_text()
        for marker in ("watch-poll", "--every 1m", "--messages 0", "pendingRequestCount", "inactive_final"):
            self.assertIn(marker, run)
            self.assertNotIn(marker, shared)
        self.assertNotIn("run_in_background", shared)
        self.assertIn("T3 is the sole dispatch", run)

    def test_issue_delegation_routes(self):
        issues = (SKILLS / "t3-tackle-issues/SKILL.md").read_text()
        inside, outside = issues.split("- Outside T3,", 1)
        self.assertIn("delegate_task", inside)
        self.assertIn("shared isolation", inside)
        self.assertIn("t3_thread_launch", outside)
        self.assertIn('"type":"worktree"', outside)
        self.assertNotIn("delegate_task", outside)
        self.assertIn("one combined report", outside)
        self.assertIn("explicitly requested top-level issue threads", inside)
        self.assertIn("one `t3_thread_launch` per new issue", outside)

    def test_issue_continuation(self):
        run = (SKILLS / "hermit-t3-run/SKILL.md").read_text().split("## Local observation")[0]
        self.assertIn("t3_thread_launch once per issue", run)
        self.assertIn("t3_thread_send on the verified thread", run)
        self.assertIn("authorized children", run)
        delegate = (SKILLS / "t3-delegate/SKILL.md").read_text()
        self.assertIn("one execution thread per issue", delegate)
        self.assertIn("fresh children", delegate)
        dispatch = (SKILLS / "t3-delegate/references/dispatch.md").read_text()
        self.assertIn('`t3_thread_send` and `mode: "queue"`', dispatch)
        issues = (SKILLS / "t3-tackle-issues/SKILL.md").read_text()
        self.assertIn("prepare a new brief for the verified target SHA", issues)
        self.assertIn("pass the brief unchanged to a fresh child", issues)

    def test_issue_skill_is_generic(self):
        issues = (SKILLS / "t3-tackle-issues/SKILL.md").read_text()
        self.assertNotRegex(issues, r"(?i)hermitd|/home/|Core checkout|opus 5|gpt-")
        self.assertIn("-R <owner/repo>", issues)
        self.assertIn("`## Executor routing`", issues)
        self.assertNotIn("separate chat reply", issues)
        self.assertIn("Keep a repository the operator names", issues)
        self.assertIn("Fill each missing setting on its own", issues)
        self.assertIn("continues in that same thread", issues)
        self.assertIn("Leave out earlier findings", issues)
        self.assertIn("rule the loaded instructions require in every worker", issues)
        run = (SKILLS / "hermit-t3-run/SKILL.md").read_text()
        self.assertIn("post each verified result as its own update", run)

    def test_verified_issue_handoff(self):
        refs = SKILLS / "t3-delegate/references"
        dispatch = (refs / "dispatch.md").read_text()
        for field in ("delegatedFrom", "environmentId", "threadId", "title"):
            self.assertIn(f"`{field}`", dispatch)
        self.assertIn("Omit it when the origin is unknown", dispatch)
        completion = (refs / "completion.md").read_text()
        self.assertIn("return each verified result", completion)
        self.assertIn("Do not send a separate result", completion)
        issues = (SKILLS / "t3-tackle-issues/SKILL.md").read_text()
        self.assertLess(issues.index("one summary per verified issue"), issues.index("one combined report"))

    def test_delivery_defaults(self):
        for name in ("t3-review-to-pr", "t3-worktree-ship", "t3-delegate-ship"):
            self.assertIn("--no-fix", (SKILLS / name / "SKILL.md").read_text())
        self.assertIn("follow t3-review-to-pr defaults", (SKILLS / "t3-delegate-ship/SKILL.md").read_text())

    def test_parent_shipping(self):
        ship = (SKILLS / "t3-delegate-ship/SKILL.md").read_text()
        self.assertLess(ship.index("Invoke t3-delegate-plan"), ship.index("Invoke t3-review-to-pr"))
        self.assertNotIn("Run t3-worktree-ship there through publication", ship)
        self.assertNotIn("](../t3-delegate/SKILL.md)", ship)
        worker = (SKILLS / "t3-delegate-plan/SKILL.md").read_text()
        self.assertIn("Never stage, commit, push", worker)
        self.assertIn("--no-fix", worker)

    def test_review_scope(self):
        for name in ("review-to-pr", "t3-review-to-pr"):
            review = (SKILLS / name / "SKILL.md").read_text()
            self.assertIn("PREVIOUS_SHA...CANDIDATE_SHA", review)
            self.assertIn("same base", review)
            self.assertIn("full review", review)
        for host in ("agents", "claude"):
            route = (SKILLS / "review-to-pr/references" / (host + ".md")).read_text()
            self.assertIn("For a required recheck", route)
        ship = (SKILLS / "t3-worktree-ship/SKILL.md").read_text()
        self.assertIn("t3-review-to-pr for review scope", ship)

    def test_shared_dispatch(self):
        for name in CALLERS:
            self.assertIn("](../t3-delegate/SKILL.md)", (SKILLS / name / "SKILL.md").read_text(), name)
        entry = (SKILLS / "t3-delegate/SKILL.md").read_text()
        for procedure in ("dispatch", "completion"):
            self.assertIn(f"](references/{procedure}.md)", entry)
