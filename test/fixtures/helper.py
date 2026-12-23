"""Run the scripts in bin/ with a throwaway HOME and a minimal environment."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIN = ROOT / "bin"


class ScriptTestCase(unittest.TestCase):
    """Scripts see none of the caller's variables. This is not a sandbox, so
    stub any command that would change the machine."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.home = self.tmp / "home"
        self.stubs = self.tmp / "stubs"
        self.home.mkdir()
        self.stubs.mkdir()
        # Stubs come first, so that they win over real commands
        path = [self.stubs, BIN, "/usr/bin", "/bin"]
        self.env = {
            "HOME": str(self.home),
            "PATH": ":".join(str(p) for p in path),
        }

    def run_command(self, *command):
        return subprocess.run(
            [str(c) for c in command],
            cwd=ROOT,
            env=self.env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            timeout=60,
        )

    def assert_status(self, status, *command):
        result = self.run_command(*command)
        self.assertEqual(result.returncode, status, result.stdout)
        return result.stdout

    def stub(self, name, body="exit 0"):
        file = self.stubs / name
        file.write_text("#!/bin/sh\n{}\n".format(body))
        file.chmod(0o755)

    def allow(self, name):
        """Make one tool available from outside the minimal PATH."""
        tool = shutil.which(name)
        self.assertIsNotNone(tool, name + " is not installed")
        (self.stubs / name).symlink_to(tool)
