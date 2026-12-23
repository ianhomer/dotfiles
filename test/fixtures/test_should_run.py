import os
import time

from helper import ScriptTestCase

SCRIPT = "mock-script"


class ShouldRunTest(ScriptTestCase):
    def setUp(self):
        super().setUp()
        self.stub(SCRIPT)
        # Older than any run file, so the script never counts as changed
        os.utime(self.stubs / SCRIPT, (0, 0))
        self.run_file = self.home / ".config/dotme/should-run" / (
            "last-run-" + SCRIPT
        )

    def test_fails_without_a_script_name(self):
        self.assert_status(3, "should-run")

    def test_runs_if_not_run_before(self):
        self.assert_status(0, "should-run", SCRIPT)
        self.assertFalse(self.run_file.exists())

    def test_does_not_run_again_once_recorded(self):
        self.assert_status(0, "should-run", "-fu", SCRIPT)
        self.assertTrue(self.run_file.exists())
        output = self.assert_status(1, "should-run", SCRIPT)
        self.assertIn("not changed since last run", output)

    def test_reports_how_recently_it_ran(self):
        self.assert_status(0, "should-run", "-fu", SCRIPT)
        for expiry, message in [
            ("1", "ran in last 1 day"),
            ("3", "ran in last 3 days"),
            ("12h", "ran in last 12h"),
        ]:
            with self.subTest(expiry=expiry):
                output = self.assert_status(
                    1, "should-run", "-m", expiry, SCRIPT
                )
                self.assertIn(message, output)

    def test_runs_again_after_expiry(self):
        self.assert_status(0, "should-run", "-fu", SCRIPT)
        two_days_ago = time.time() - 2 * 24 * 60 * 60
        os.utime(self.run_file, (two_days_ago, two_days_ago))
        self.assert_status(0, "should-run", "-m", "1h", SCRIPT)

    def test_runs_again_after_its_record_is_cleaned(self):
        self.assert_status(0, "should-run", "-fu", SCRIPT)
        self.assert_status(1, "should-run", SCRIPT)
        self.assert_status(0, "should-run", "-c", SCRIPT)
        self.assertFalse(self.run_file.exists())
        self.assert_status(0, "should-run", SCRIPT)
