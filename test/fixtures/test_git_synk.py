from helper import ScriptTestCase

TIMED_OUT = "ssh: connect to host angus port 22: Operation timed out"


class GitSynkTest(ScriptTestCase):
    """Uses a stand-in for ssh, so nothing connects to a real host."""

    def setUp(self):
        super().setUp()
        self.things = self.home / "projects/things"
        self.things.mkdir(parents=True)
        self.ssh_log = self.tmp / "ssh.log"
        (self.home / ".gitconfig").write_text(
            "[user]\nname = Test\nemail = test@example.com\n"
            "[init]\ndefaultBranch = main\n"
        )

    def stub_ssh(self, message):
        self.stub(
            "ssh",
            'echo "$@" >>"{}"\necho "{}" >&2\nexit 255'.format(
                self.ssh_log, message
            ),
        )

    def add_repo(self, name, host="angus"):
        """Add a repository that has one commit still to push."""
        repo = self.things / name
        git = ["git", "-C", repo]
        self.assert_status(0, "git", "init", "-q", repo)
        for args in (
            ["remote", "add", "origin", "git@{}:{}.git".format(host, name)],
            ["config", "branch.main.remote", "origin"],
            ["config", "branch.main.merge", "refs/heads/main"],
            ["commit", "-q", "--allow-empty", "-m", "one"],
            ["update-ref", "refs/remotes/origin/main", "HEAD"],
            ["commit", "-q", "--allow-empty", "-m", "two"],
        ):
            self.assert_status(0, *git, *args)

    def synk(self, *args):
        return self.assert_status(
            0, "sh", "-c", 'cd "$1" && shift && exec git-synk "$@"', "-",
            self.things, *args
        )

    def ssh_calls(self):
        return self.ssh_log.read_text().splitlines()

    def test_tries_an_unreachable_host_once(self):
        self.stub_ssh(TIMED_OUT)
        self.add_repo("one")
        self.add_repo("two")
        output = self.synk("-w", "-1")
        self.assertEqual(output.count("angus not reachable"), 2, output)
        self.assertNotIn("Operation timed out", output)
        self.assertEqual(len(self.ssh_calls()), 1)
        self.assertIn("ConnectTimeout=", self.ssh_calls()[0])

    def test_still_tries_other_hosts(self):
        self.stub_ssh(TIMED_OUT)
        self.add_repo("one")
        self.add_repo("two", host="other")
        self.synk("-w", "-1")
        self.assertEqual(len(self.ssh_calls()), 2)

    def test_push_inside_the_fetch_window_is_skipped_too(self):
        self.stub_ssh(TIMED_OUT)
        self.add_repo("one")
        self.assertIn("angus not reachable", self.synk())
        self.assertIn("receive-pack", self.ssh_calls()[0])

    def test_shows_other_errors(self):
        self.stub_ssh("Permission denied (publickey).")
        self.add_repo("one")
        output = self.synk("-w", "-1")
        self.assertIn("Permission denied", output)
        self.assertNotIn("not reachable", output)

    def test_keeps_a_configured_ssh_command(self):
        self.stub_ssh(TIMED_OUT)
        self.add_repo("one")
        self.assert_status(
            0, "git", "-C", self.things / "one", "config", "core.sshCommand",
            "ssh -i my-key",
        )
        self.synk("-w", "-1")
        self.assertIn("-i my-key", self.ssh_calls()[0])
