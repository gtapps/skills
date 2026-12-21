from contextlib import redirect_stdout
import importlib.util
from io import StringIO
import json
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
        self.proc = Path(tmp.name) / "proc"
        namespace = self.proc / "self/ns/mnt"
        namespace.parent.mkdir(parents=True)
        namespace.touch()
        mock = patch.object(adapters, "PROC", self.proc)
        mock.start()
        self.addCleanup(mock.stop)
        self.native("101", "local")
        providers = {}
        for name, prefix in [("local", []), ("box", ["exec", "-i", "--user", "claude",
                                                    "example-1", "/usr/bin/node"])]:
            config = dict(source="local", commandPath="/usr/bin/docker" if prefix else "/bin/node",
                          commandArgs=prefix + [self.old, "--name=Keep Me", "--host=127.0.0.1",
                                                "--port=8082", f"--secret-file={tmp.name}/{name}/relay.secret"])
            providers[name] = dict(driver="acpRegistry", enabled=True, config=config)
        self.original = json.dumps(dict(providerInstances=providers, untouched=[self.old]))
        self.path.write_text(self.original)
        self.row = f"101 bun bun {self.root}0.0.8/server.ts"
        mock = patch.object(adapters, "output", return_value=self.row)
        self.output = mock.start()
        self.addCleanup(mock.stop)

    def native(self, pid, name):
        proc = self.proc / pid
        (proc / "ns").mkdir(parents=True)
        (proc / "ns/mnt").hardlink_to(self.proc / "self/ns/mnt")
        state = self.path.parent / name
        state.mkdir()
        (proc / "environ").write_bytes(f"RELAY_STATE_DIR={state}\0".encode())
        feeder = dict(prefixes=["acp:"], url="http://127.0.0.1:8082", secret_file="relay.secret")
        (state / "config.json").write_text(json.dumps(dict(feeders=[feeder])))

    def test_shared_cache_matches_only_the_residents_feeder(self):
        self.native("202", "other")
        other = self.row.replace("101 ", "202 ")
        self.output.return_value = other
        target = {"local": "0.0.8"}
        self.assertEqual(adapters.reconcile(self.path, target), 2)
        self.assertEqual(self.path.read_text(), self.original)
        self.output.return_value += "\n" + self.row
        self.assertEqual(adapters.reconcile(self.path, target), 0)
        local = json.loads(self.path.read_bytes())["providerInstances"]["local"]
        self.assertEqual(local["config"]["commandArgs"][0], self.new)

    def test_wrong_feeder(self):
        for value in ["8082", "relay.secret"]:
            self.path.write_text(self.original.replace(value, "different"))
            self.assertEqual(adapters.reconcile(self.path, {"local": "0.0.8"}), 2)

    def test_empty_and_disabled(self):
        self.path.write_text('{"providerInstances":{}}')
        self.assertEqual(adapters.reconcile(self.path, {}), 2)
        settings = json.loads(self.original)
        settings["providerInstances"]["box"]["enabled"] = False
        self.path.write_text(json.dumps(settings))
        self.assertEqual(adapters.reconcile(self.path, {}), 1)
        self.assertEqual(adapters.reconcile(self.path, {"box": "0.0.8"}), 2)

    def test_diagnostics(self):
        with redirect_stdout(StringIO()) as log:
            self.assertEqual(adapters.reconcile(self.path, {"typo": "0.0.8", "local": "0.0.9"}), 2)
        self.assertIn('"typo" no matching relay provider', log.getvalue())
        self.assertIn("configured 0.0.7 running 0.0.8", log.getvalue())
        self.assertIn("differs from requested 0.0.9", log.getvalue())
        self.assertNotIn("relay.secret", log.getvalue())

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
