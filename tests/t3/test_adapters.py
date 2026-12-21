import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[2] / "skills/hermit-t3-setup/scripts/adapters.py"
spec = importlib.util.spec_from_file_location("adapters", SCRIPT)
adapters = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapters)


class Adapters(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "settings.json"
        self.root = tmp.name + "/hermitd-relay/"
        self.old = self.root + "0.0.7/acp/hermit-acp.mjs"
        self.new = self.old.replace("0.0.7", "0.0.8")
        Path(self.new).parent.mkdir(parents=True)
        Path(self.new).touch()
        providers = {}
        for name, prefix in [("local", []), ("box", ["exec", "-i", "--user", "claude",
                                                    "example-1", "/usr/bin/node"])]:
            config = dict(source="local", commandPath="/usr/bin/docker" if prefix else "/bin/node",
                          commandArgs=prefix + [self.old, "--name=Keep Me"])
            providers[name] = dict(driver="acpRegistry", enabled=True, config=config)
        self.original = json.dumps(dict(providerInstances=providers, untouched=[self.old]))
        self.path.write_text(self.original)
        self.row = f"{os.getpid()} bun bun {self.root}0.0.8/server.ts"
        mock = patch.object(adapters, "output", return_value=self.row)
        self.output = mock.start()
        self.addCleanup(mock.stop)

    def test_audit_and_scoped_update(self):
        self.assertEqual(adapters.reconcile(self.path, {}), 1)
        self.assertEqual(self.path.read_text(), self.original)
        self.output.assert_any_call("/usr/bin/docker", "top", "example-1", "-eo", "pid,comm,args")
        target = {"box": "0.0.8"}
        self.assertEqual(adapters.reconcile(self.path, target), 0)
        expected = json.loads(self.original)
        expected["providerInstances"]["box"]["config"]["commandArgs"][6] = self.new
        self.assertEqual(json.loads(self.path.read_bytes()), expected)
        with patch.object(adapters, "save") as save:
            self.assertEqual(adapters.reconcile(self.path, target), 0)
            save.assert_not_called()

    def test_batch_refuses_unknown_or_changed_target(self):
        for other in [{"unknown": "0.0.8"}, {"local": "0.0.9"}]:
            self.assertEqual(adapters.reconcile(self.path, {"box": "0.0.8", **other}), 2)
            self.assertEqual(self.path.read_text(), self.original)

    def test_missing_or_ambiguous_runtime(self):
        for rows in ["", self.row + "\n" + self.row]:
            self.output.return_value = rows
            self.assertEqual(adapters.reconcile(self.path, {"local": "0.0.8"}), 2)
            self.assertEqual(self.path.read_text(), self.original)

    def test_concurrent_edit(self):
        self.path.write_text("{}")
        with self.assertRaises(ValueError):
            adapters.save(self.path, self.original.encode(), {})
        self.assertEqual(self.path.read_text(), "{}")
