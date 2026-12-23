import re
import unittest

from helper import BIN, ROOT

PLUGINS = ROOT / "dotfiles/fish/.config/fish/fish_plugins"


class FisherTest(unittest.TestCase):
    def test_every_plugin_is_pinned_to_a_commit_sha(self):
        plugins = PLUGINS.read_text().splitlines()
        self.assertTrue(plugins)
        for plugin in plugins:
            self.assertRegex(plugin, r"^[^@\s]+@[0-9a-f]{40}$")

    def test_bootstrap_sha_matches_the_pinned_fisher_plugin(self):
        script = (BIN / "dotme-fisher").read_text()
        match = re.search(r"^set fisher_sha (\S+)$", script, re.MULTILINE)
        self.assertIsNotNone(match)
        self.assertIn(
            "jorgebucaran/fisher@" + match.group(1),
            PLUGINS.read_text().splitlines(),
        )
