from helper import ScriptTestCase


class DotmeOsxTest(ScriptTestCase):
    def test_passes_its_options_to_should_run(self):
        # The stand-in says not to run, so nothing on the machine changes
        log = self.tmp / "should-run.log"
        self.stub("should-run", 'echo "$@" >"{}"\nexit 1'.format(log))
        self.assert_status(0, "dotme-osx", "-f")
        self.assertEqual(log.read_text().split()[0], "-f")
