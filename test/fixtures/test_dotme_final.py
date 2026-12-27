import shutil
import unittest

from helper import BIN, ScriptTestCase


class DotmeFinalTest(ScriptTestCase):
    def setUp(self):
        super().setUp()
        self.log = self.tmp / "commands.log"
        self.stub("should-run")
        # Stand-ins, so that nothing on the machine changes
        self.stub("sudo", 'echo "sudo $* $(cat)" >>"{}"'.format(self.log))
        self.stub("chsh", 'echo "chsh $*" >>"{}"'.format(self.log))

    def commands(self):
        self.assert_status(0, "dotme-final")
        return self.log.read_text() if self.log.exists() else ""

    def test_sets_fish_as_the_shell_when_not_listed(self):
        self.stub("fish")
        self.stub("grep", "exit 1")
        fish = self.stubs / "fish"
        self.assertEqual(
            self.commands(),
            "sudo tee -a /etc/shells {0}\nchsh -s {0}\n".format(fish),
        )

    def test_says_how_to_finish_when_chsh_fails(self):
        self.stub("fish")
        self.stub("grep", "exit 1")
        self.stub("chsh", "exit 1")
        output = self.assert_status(0, "dotme-final")
        self.assertIn("run: chsh -s {}".format(self.stubs / "fish"), output)

    def test_stops_when_fish_cannot_be_listed(self):
        self.stub("fish")
        self.stub("grep", "exit 1")
        self.stub("sudo", "exit 1")
        self.stub("should-run", 'echo "should-run $*" >>"{}"'.format(self.log))
        # Only the first check, so the next run tries again
        self.assertEqual(
            self.commands(),
            "should-run -m 1 {}\n".format(BIN / "dotme-final"),
        )

    def test_changes_nothing_when_fish_is_listed(self):
        self.stub("fish")
        self.stub("grep")
        self.assertEqual(self.commands(), "")

    @unittest.skipIf(shutil.which("fish", path="/usr/bin:/bin"), "fish installed")
    def test_changes_nothing_without_fish(self):
        self.stub("grep", "exit 1")
        self.assertEqual(self.commands(), "")
