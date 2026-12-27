from helper import ScriptTestCase


class ClosemeTest(ScriptTestCase):
    def setUp(self):
        super().setUp()
        self.stub("brew", "echo /nowhere")
        # No processes found, so that nothing is closed
        self.stub("ps")

    def test_accepts_the_force_option(self):
        self.assert_status(0, "closeme", "-f")

    def test_help_lists_the_force_option(self):
        self.assertIn("-f force close", self.assert_status(0, "closeme", "-h"))
