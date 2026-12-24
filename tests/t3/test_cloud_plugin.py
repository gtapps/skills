from pathlib import Path
import json
import re
import unittest


ROOT = Path(__file__).resolve().parents[2]
PLUGIN, = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"]
SOURCE = ROOT / PLUGIN["source"]
SKILLS = {"tackle-task", "final-plan-check", "worktree-ship", "review-to-pr",
          "review-findings", "commit", "open-pr", "delta-diagrams"}


class CloudPlugin(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual({Path(path).name for path in PLUGIN["skills"]}, SKILLS)
        for path in PLUGIN["skills"]:
            self.assertTrue((SOURCE / path / "SKILL.md").is_file(), path)

    def test_every_commit_is_an_update(self):
        self.assertNotIn("version", PLUGIN)
        self.assertFalse((SOURCE / ".claude-plugin/plugin.json").exists())

    def test_graphql_commands_handle_the_cloud_403(self):
        for path in PLUGIN["skills"]:
            text = "\n".join(doc.read_text() for doc in (SOURCE / path).rglob("*.md"))
            if re.search(r"\bgh (?:pr|issue|repo)\b", text):
                self.assertIn("GitHub GraphQL is not available", text, path)
                self.assertIn("gh api ", text, path)
