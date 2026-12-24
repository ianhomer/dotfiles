import unittest

from helper import BIN, ScriptTestCase


class DotmeTestTest(ScriptTestCase):
    def test_installs_from_the_lockfile(self):
        calls = self.tmp / "calls"
        self.stub("should-run")
        self.stub("node")
        self.stub("pnpm", 'echo "$*" >> "{}"'.format(calls))

        self.assert_status(0, BIN / "dotme-test")

        self.assertEqual(calls.read_text().splitlines(), ["install --frozen-lockfile"])
