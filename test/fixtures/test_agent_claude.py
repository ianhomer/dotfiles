import json
import unittest

from helper import BIN, ScriptTestCase


class AgentClaudeTest(ScriptTestCase):
    def setUp(self):
        super().setUp()
        self.allow("jq")
        self.args = self.tmp / "args"
        self.stub("nono", 'printf "%s\\n" "$@" > "{}"'.format(self.args))

    def stream_agent(self, token_status=0):
        file = self.home / ".local/bin/stream-agent"
        file.parent.mkdir(parents=True)
        file.write_text(
            '#!/bin/sh\n[ "$1" = token ] && exit {}\necho true\n'.format(
                token_status
            )
        )
        file.chmod(0o755)

    def test_stops_without_an_app_token(self):
        self.stream_agent(token_status=1)
        output = self.assert_status(1, BIN / "agent-claude")
        self.assertIn("no token", output)
        self.assertFalse(self.args.exists())

    def test_relaxes_only_the_sandbox_and_permissions(self):
        self.stream_agent()
        config = self.home / ".claude"
        config.mkdir()
        (config / "settings.json").write_text(
            json.dumps(
                {
                    "model": "sonnet",
                    "sandbox": {"enabled": True},
                    "permissions": {"deny": ["WebFetch"]},
                }
            )
        )
        self.assert_status(0, BIN / "agent-claude", "--resume")
        args = self.args.read_text().splitlines()
        claude = args[args.index("--") + 1 :]
        self.assertEqual(claude[-1], "--resume")
        self.assertEqual(
            claude[claude.index("--setting-sources") + 1], "project,local"
        )
        self.assertEqual(
            json.loads(claude[claude.index("--settings") + 1]),
            {
                "model": "sonnet",
                "sandbox": {"enabled": False},
                "permissions": {"defaultMode": "auto"},
            },
        )


if __name__ == "__main__":
    unittest.main()
