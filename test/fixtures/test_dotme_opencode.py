import fnmatch
import json
import shutil
import unittest

from helper import BIN, ROOT, ScriptTestCase


def effect(rules, action, resource="x"):
    """The effect of the last rule to match, which is how opencode decides."""
    return [
        rule["effect"]
        for rule in rules
        if fnmatch.fnmatchcase(action, rule["action"])
        and fnmatch.fnmatchcase(resource, rule["resource"])
    ][-1]


class DotmeOpencodeTest(ScriptTestCase):
    def setUp(self):
        super().setUp()
        self.allow("jq")
        config = self.home / "dotfiles/config/opencode"
        config.mkdir(parents=True)
        shutil.copy(ROOT / "config/opencode/safe-settings.json", config)
        self.dir = self.home / ".config/opencode"
        self.settings = self.dir / "opencode.jsonc"

    def read(self):
        return json.loads(self.settings.read_text())

    def write(self, text, name="opencode.jsonc"):
        self.dir.mkdir(parents=True, exist_ok=True)
        (self.dir / name).write_text(text)

    def backups(self):
        return list(self.dir.glob("*.bak-*"))

    def test_asks_before_running_and_editing(self):
        self.assert_status(0, BIN / "dotme-opencode")
        rules = self.read()["permissions"]
        for action in ["shell", "edit", "external_directory", "server_tool"]:
            self.assertEqual(effect(rules, action), "ask", action)
        self.assertEqual(effect(rules, "read"), "allow")
        self.assertEqual(effect(rules, "read", "a/.env"), "ask")

    def test_read_only_agents_stay_read_only(self):
        self.assert_status(0, BIN / "dotme-opencode")
        settings = self.read()
        for agent in ["plan", "explore"]:
            rules = settings["permissions"] + settings["agents"][agent]["permissions"]
            self.assertEqual(effect(rules, "edit"), "deny", agent)

    def test_your_deny_and_ask_rules_hold_in_safe_agents(self):
        deny = {"action": "read", "resource": "*.pem", "effect": "deny"}
        ask = {"action": "*", "resource": "*.key", "effect": "ask"}
        # Your own rules under an agent keep their order, so the deny stays last
        mine = [
            {"action": "shell", "resource": "*m *", "effect": "ask"},
            {"action": "shell", "resource": "rm *", "effect": "deny"},
        ]
        allow = {"action": "shell", "resource": "*", "effect": "allow"}
        self.write(
            json.dumps(
                {
                    "permissions": [deny, ask, mine[1]],
                    "agents": {"explore": {"permissions": [allow, *mine]}},
                }
            )
        )
        self.assert_status(0, BIN / "dotme-opencode")
        first = self.read()
        self.assert_status(0, BIN / "dotme-opencode")
        settings = self.read()
        self.assertEqual(settings, first)
        for agent in ["plan", "general", "explore"]:
            rules = settings["permissions"] + settings["agents"][agent]["permissions"]
            self.assertEqual(effect(rules, "read", "a.pem"), "deny", agent)
            self.assertEqual(effect(rules, "read", "a.key"), "ask", agent)
            self.assertEqual(effect(rules, "shell", "rm a"), "deny", agent)
        for agent, action in [("explore", "edit"), ("general", "question")]:
            rules = settings["permissions"] + settings["agents"][agent]["permissions"]
            self.assertEqual(effect(rules, action, "a.key"), "deny", agent)

    def test_removes_allow_rules_and_keeps_the_rest(self):
        allow = {"action": "shell", "resource": "*", "effect": "allow"}
        deny = {"action": "shell", "resource": "rm *", "effect": "deny"}
        self.write(
            json.dumps(
                {
                    "model": "a/b",
                    "permissions": [allow, deny],
                    "agents": {"mine": {"permissions": [allow]}},
                }
            )
        )
        self.assert_status(0, BIN / "dotme-opencode")
        settings = self.read()
        self.assertEqual(settings["model"], "a/b")
        self.assertNotIn(allow, settings["permissions"])
        self.assertEqual(settings["permissions"][-1], deny)
        self.assertEqual(settings["agents"]["mine"]["permissions"], [])
        self.assertEqual(len(self.backups()), 1)

    def test_leaves_safe_settings_alone(self):
        self.assert_status(0, BIN / "dotme-opencode")
        for backup in self.backups():
            backup.unlink()
        self.assert_status(0, BIN / "dotme-opencode")
        self.assertEqual(self.backups(), [])

    def test_merges_into_an_existing_json_file(self):
        self.write("{}", "opencode.json")
        self.assert_status(0, BIN / "dotme-opencode")
        self.assertIn("permissions", (self.dir / "opencode.json").read_text())
        self.assertFalse(self.settings.exists())

    def test_leaves_what_it_cannot_merge(self):
        for text in [
            '{\n// mine\n"model": "a/b"}',
            '{"permission": "deny"}',
            '{"permissions": {}}',
            '{"agents": []}',
            '{"permissions": ["ask"]}',
            '{"agents": {"mine": {"permissions": [{"effect": "ask"}]}}}',
        ]:
            self.write(text)
            output = self.assert_status(0, BIN / "dotme-opencode")
            self.assertIn("NOT set to ask", output)
            self.assertEqual(self.settings.read_text(), text)

    def test_leaves_two_files_alone(self):
        self.write("{}")
        self.write("{}", "opencode.json")
        output = self.assert_status(0, BIN / "dotme-opencode")
        self.assertIn("NOT set to ask", output)
        self.assertEqual(self.settings.read_text(), "{}")


if __name__ == "__main__":
    unittest.main()
