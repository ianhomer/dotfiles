import json
import subprocess
import unittest

from helper import BIN, ScriptTestCase


class AgentClaudeTest(ScriptTestCase):
    def setUp(self):
        super().setUp()
        self.allow("jq")
        self.args = self.tmp / "args"
        self.environment = self.tmp / "environment"
        self.cloned = self.tmp / "cloned"
        self.stub(
            "nono",
            'printf "%s\\n" "$@" > "{}"; env > "{}"'.format(
                self.args, self.environment
            ),
        )
        self.stub("gh")
        self.stub(
            "git",
            '[ "$1 $2" = "remote get-url" ] && '
            "echo git@github.com:someone/thing.git && exit 0\n"
            'echo "$@" > "{}"; for last; do :; done; mkdir -p "$last"'.format(
                self.cloned
            ),
        )
        self.agent = self.home / "agent"
        self.agent.mkdir()
        self.login(expires=4102444800000)
        file = self.home / ".local/bin/stream-agent"
        file.parent.mkdir(parents=True)
        file.write_text("#!/bin/sh\necho app-token\n")
        file.chmod(0o755)
        self.env["SECRET"] = "do-not-pass"

    def credentials(self, expires):
        oauth = {
            "accessToken": "claude-secret",
            "refreshToken": "claude-refresh",
            "expiresAt": expires,
        }
        return json.dumps({"claudeAiOauth": oauth})

    def login(self, expires):
        self.stub("security", "echo '{}'".format(self.credentials(expires)))

    def test_clones_and_runs_in_its_own_checkout(self):
        self.assert_status(0, BIN / "agent-claude", "--resume")

        clone = self.agent / "someone_thing-agent"
        self.assertIn(
            "https://github.com/someone/thing.git {}".format(clone),
            self.cloned.read_text(),
        )
        args = self.args.read_text().splitlines()
        self.assertEqual(args[-1], "--resume")
        granted = [args[i + 1] for i, a in enumerate(args) if a == "--allow"]
        self.assertNotIn(str(self.agent), granted)
        self.assertNotIn(str(self.home / ".claude"), granted)
        self.assertIn(str(self.agent / "local"), granted)
        worktrees = str(self.home / ".worktrees" / clone.name)
        self.assertIn(worktrees, granted)
        # nono would skip the profile's grant if this didn't exist
        self.assertTrue((self.home / ".local/state/stream").is_dir())
        # The stream skills add the clone's name to the folder they are given
        self.assertIn(
            "STREAM_WORKTREES_DIR={}".format(self.home / ".worktrees"),
            self.environment.read_text().splitlines(),
        )
        self.assertEqual(
            json.loads(args[args.index("--settings") + 1]),
            {"sandbox": {"enabled": False}, "permissions": {"defaultMode": "auto"}},
        )
        # The session's token is removed afterwards
        self.assertEqual(list(self.agent.glob(".session.*")), [])

    def test_lists_directories_after_claude_exits(self):
        self.stub("nono", "echo claude-ran; exit 7")

        # Apart from stderr, to check that piped output stays clean
        result = subprocess.run(
            [str(BIN / "agent-claude")],
            env=self.env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            timeout=60,
        )

        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertNotIn("Agent home:", result.stdout)
        self.assertEqual(result.stdout.splitlines()[-1], "claude-ran")
        summary = result.stderr
        self.assertIn("someone/thing", summary)
        self.assertIn("agent-claude --resume", summary)
        for directory in [
            "~/agent/someone_thing-agent",
            "~/.worktrees/someone_thing-agent",
            "~/agent/.claude",
        ]:
            self.assertIn(directory, summary)
        self.assertNotIn("claude-secret", summary)

    def test_keeps_preferences_and_drops_sandbox_and_permissions(self):
        config = self.home / ".claude"
        config.mkdir()
        (config / "settings.json").write_text(
            json.dumps(
                {
                    "model": "sonnet",
                    "env": {"TOKEN": "x"},
                    "sandbox": {"enabled": True},
                    "permissions": {"allow": ["Bash"]},
                }
            )
        )

        self.assert_status(0, BIN / "agent-claude")

        args = self.args.read_text().splitlines()
        self.assertEqual(
            json.loads(args[args.index("--settings") + 1]),
            {
                "model": "sonnet",
                "sandbox": {"enabled": False},
                "permissions": {"defaultMode": "auto"},
            },
        )

    def test_links_skills_and_lets_the_sandbox_read_them(self):
        skills = self.home / ".claude/skills"
        (skills / "real").mkdir(parents=True)
        (self.home / "elsewhere").mkdir()
        (skills / "relative").symlink_to("../../elsewhere")

        self.assert_status(0, BIN / "agent-claude")

        args = self.args.read_text().splitlines()
        read = [args[i + 1] for i, a in enumerate(args) if a == "--read"]
        for name, target in [
            ("real", skills / "real"),
            ("relative", self.home / "elsewhere"),
        ]:
            link = self.agent / ".claude/skills" / name
            self.assertEqual(link.resolve(), target)
            self.assertIn(str(target), read)

    def test_stops_without_an_app_token(self):
        (self.home / ".local/bin/stream-agent").write_text("#!/bin/sh\nexit 1\n")

        output = self.assert_status(1, BIN / "agent-claude")

        self.assertIn("no token", output)
        self.assertFalse(self.args.exists())

    def test_passes_only_chosen_variables(self):
        self.assert_status(0, BIN / "agent-claude")

        environment = self.environment.read_text()
        self.assertNotIn("do-not-pass", environment)
        self.assertIn("CLAUDE_CODE_OAUTH_TOKEN=claude-secret", environment)
        self.assertNotIn("claude-refresh", environment)
        self.assertIn("DISABLE_TELEMETRY=1", environment)
        self.assertIn("STREAM_LOG_LEVEL=debug", environment.splitlines())
        self.assertIn(
            "PNPM_HOME={}".format(self.agent / "local/pnpm"),
            environment.splitlines(),
        )

    def test_uses_only_the_docker_vm_for_agents(self):
        self.stub("docker-buildx")

        self.assert_status(0, BIN / "agent-claude")

        environment = self.environment.read_text().splitlines()
        self.assertIn(
            "DOCKER_HOST=unix://{}/.colima/agent/docker.sock".format(self.home),
            environment,
        )
        config = self.agent / "local/docker"
        self.assertIn("DOCKER_CONFIG={}".format(config), environment)
        plugin = config / "cli-plugins/docker-buildx"
        self.assertTrue(plugin.is_symlink())
        self.assertEqual(plugin.resolve().name, "docker-buildx")

    def test_refuses_a_link_in_place_of_the_docker_settings(self):
        config = self.agent / "local/docker"
        config.parent.mkdir()
        config.symlink_to(self.home)

        output = self.assert_status(1, BIN / "agent-claude")

        self.assertIn("is a link", output)
        self.assertFalse((self.home / "cli-plugins").exists())
        self.assertFalse(self.args.exists())

    def test_refuses_a_link_in_place_of_the_clone(self):
        (self.agent / "someone_thing-agent").symlink_to(self.home)

        output = self.assert_status(1, BIN / "agent-claude")

        self.assertIn("is a link", output)
        self.assertFalse(self.args.exists())

    def test_refuses_a_link_in_place_of_the_stream_state(self):
        state = self.home / ".local/state/stream"
        state.parent.mkdir(parents=True, exist_ok=True)
        state.symlink_to(self.home)

        output = self.assert_status(1, BIN / "agent-claude")

        self.assertIn("is a link", output)
        self.assertFalse(self.args.exists())

    def test_reads_the_login_from_a_file_without_a_keychain(self):
        self.stub("security", "exit 127")
        config = self.home / ".claude"
        config.mkdir()
        (config / ".credentials.json").write_text(self.credentials(4102444800000))

        self.assert_status(0, BIN / "agent-claude")

        environment = self.environment.read_text()
        self.assertIn("CLAUDE_CODE_OAUTH_TOKEN=claude-secret", environment)

    def test_stops_without_a_claude_login(self):
        self.stub("security", "exit 44")

        output = self.assert_status(1, BIN / "agent-claude")

        self.assertIn("no current Claude login", output)
        self.assertFalse(self.args.exists())

    def test_stops_when_the_claude_login_has_expired(self):
        self.login(expires=1000)

        output = self.assert_status(1, BIN / "agent-claude")

        self.assertIn("no current Claude login", output)
        self.assertFalse(self.args.exists())


if __name__ == "__main__":
    unittest.main()
