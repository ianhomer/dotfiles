import unittest

from helper import BIN, ScriptTestCase


class DotmeNodeTest(ScriptTestCase):
    def run_dotme_node(self, packages, status):
        manifest = self.home / "dotfiles/config/node/global.txt"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(packages)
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
        self.assert_status(status, BIN / "dotme-node")
        return calls.read_text().splitlines()

    def test_first_global_install_takes_pyright_from_the_manifest(self):
        calls = self.run_dotme_node("pyright@1.2.3\n", 0)

        self.assertIn("--global install pyright@1.2.3", calls)

    def test_stops_if_the_manifest_has_no_pyright(self):
        calls = self.run_dotme_node("prettier@3.0.0\n", 1)

        self.assertNotIn("--global install ", calls)
        self.assertNotIn("--global update", calls)
