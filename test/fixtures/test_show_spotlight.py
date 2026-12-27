from helper import ScriptTestCase


class ShowSpotlightTest(ScriptTestCase):
    def test_shows_help(self):
        output = self.assert_status(0, "show-spotlight", "-h")
        self.assertIn("Usage: show-spotlight", output)
