from helper import ScriptTestCase


class DotmeTest(ScriptTestCase):
    def test_says_what_to_do_about_an_unknown_command(self):
        output = self.assert_status(1, "dotme", "nosuch")
        self.assertIn("'nosuch' is not a known command, run dotme -h", output)
