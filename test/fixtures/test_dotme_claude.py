import json
import shutil
import unittest

from helper import BIN, ROOT, ScriptTestCase


class DotmeClaudeTest(ScriptTestCase):
    def setUp(self):
        super().setUp()
        self.allow("jq")
        config = self.home / "dotfiles/config/claude"
        config.mkdir(parents=True)
        shutil.copy(ROOT / "config/claude/safe-settings.json", config)
        self.settings = self.home / ".claude/settings.json"

    def read(self):
        return json.loads(self.settings.read_text())

    def backups(self):
        return sorted(self.settings.parent.glob("settings.json.bak-*"))

    def test_a_later_run_keeps_the_first_backup(self):
        self.settings.parent.mkdir()
        original = json.dumps({"permissions": {"allow": ["Bash"]}})
        self.settings.write_text(original)
        self.stub("date", "echo 1")
        self.assert_status(0, BIN / "dotme-claude")
        self.stub("date", "echo 2")
        self.settings.write_text("{}")
        self.assert_status(0, BIN / "dotme-claude")
        self.assertEqual(len(self.backups()), 2)
        self.assertEqual(self.backups()[0].read_text(), original)

    def test_creates_safe_settings(self):
        self.assert_status(0, BIN / "dotme-claude")
        settings = self.read()
        self.assertTrue(settings["sandbox"]["enabled"])
        self.assertEqual(settings["sandbox"]["network"]["allowedDomains"], [])
        self.assertEqual(settings["permissions"]["disableAutoMode"], "disable")
        self.assertIn("WebFetch", settings["permissions"]["deny"])

    def test_overrides_unsafe_values_and_keeps_the_rest(self):
        self.settings.parent.mkdir()
        self.settings.write_text(
            json.dumps(
                {
                    "model": "sonnet",
                    "sandbox": {
                        "enabled": False,
                        "filesystem": {"allowWrite": ["~/"]},
                    },
                    "permissions": {
                        "defaultMode": "auto",
                        "allow": ["Bash(curl *)"],
                        "deny": ["Task"],
                    },
                }
            )
        )
        self.assert_status(0, BIN / "dotme-claude")
        settings = self.read()
        self.assertEqual(settings["model"], "sonnet")
        self.assertTrue(settings["sandbox"]["enabled"])
        self.assertEqual(settings["permissions"]["defaultMode"], "default")
        self.assertIn("Task", settings["permissions"]["deny"])
        self.assertNotIn("allow", settings["permissions"])
        self.assertNotIn("filesystem", settings["sandbox"])

    def test_leaves_safe_settings_alone(self):
        self.assert_status(0, BIN / "dotme-claude")
        for backup in self.backups():
            backup.unlink()
        self.assert_status(0, BIN / "dotme-claude")
        self.assertEqual(self.backups(), [])


if __name__ == "__main__":
    unittest.main()
