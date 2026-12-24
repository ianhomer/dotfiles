import unittest

from helper import BIN, ScriptTestCase


class DotmeNodeTest(ScriptTestCase):
    def test_first_global_install_takes_pyright_from_the_manifest(self):
        manifest = self.home / "dotfiles/config/node/global.txt"
        manifest.parent.mkdir(parents=True)
        manifest.write_text("pyright@1.2.3\n")
        calls = self.tmp / "calls"
        self.stub("should-run")
        self.stub("node")
        self.stub("npm")
        self.stub("jq")
        self.stub("pkill")
        # Listing fails, as it does before there is any global package
        self.stub(
            "pnpm",
            'echo "$*" >> "{}"\n[ "$*" != "--global list" ]'.format(calls),
        )

        self.assert_status(0, BIN / "dotme-node")

        self.assertIn(
            "--global install pyright@1.2.3", calls.read_text().splitlines()
        )
