import os
import signal
import subprocess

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

    def test_force_closes_a_process_that_does_not_stop(self):
        child = subprocess.Popen(
            ["/bin/sleep", "60"],
            preexec_fn=lambda: signal.signal(signal.SIGQUIT, signal.SIG_IGN),
        )
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        self.stub(
            "ps",
            'case "$*" in *-p*) echo nvim ;; *) echo "{} {} nvim" ;; esac'.format(
                child.pid, os.getuid()
            ),
        )
        self.stub("lsof")
        self.stub("sleep", 'echo waited >> "$HOME/waits"')

        output = self.assert_status(0, "closeme", "-v", "-f")

        self.assertEqual(child.wait(timeout=5), -signal.SIGKILL)
        self.assertIn("force-closed", output)
        self.assertNotIn("run closeme -f", output)
        # Time to stop is given before the force close
        self.assertTrue((self.home / "waits").exists())

    def test_skips_a_process_that_has_already_exited(self):
        gone = subprocess.Popen(["/usr/bin/true"])
        gone.wait()
        # Exited before its name is read, then between that and the signal
        for found_by_name in ("exit 1", "echo nvim"):
            with self.subTest(found_by_name=found_by_name):
                self.stub(
                    "ps",
                    'case "$*" in *-p*) {} ;; *) echo "{} {} nvim" ;; esac'.format(
                        found_by_name, gone.pid, os.getuid()
                    ),
                )

                output = self.assert_status(0, "closeme", "-v", "-f")

                self.assertNotIn("force-closed", output)
