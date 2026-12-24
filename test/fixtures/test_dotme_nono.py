import re
import unittest

from helper import BIN, ROOT, ScriptTestCase

PACKS = ROOT / "config/nono/packs.txt"


def packs():
    return [
        line for line in PACKS.read_text().splitlines() if not line.startswith("#")
    ]


class DotmeNonoTest(ScriptTestCase):
    def setUp(self):
        super().setUp()
        config = self.home / "dotfiles/config/nono"
        config.mkdir(parents=True)
        (config / "packs.txt").write_text("# comment\nexample/pack@1.2.3\n")
        self.log = self.tmp / "nono.log"

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_every_pack_is_pinned_to_an_exact_version(self):
        self.assertTrue(packs())
        for pack in packs():
            self.assertRegex(pack, r"^[\w-]+/[\w-]+@\d+\.\d+\.\d+$")

    def test_pulls_each_version_then_pins_it_once(self):
        self.stub("nono", 'echo "$@" >> "{}"'.format(self.log))
        self.assert_status(0, BIN / "dotme-nono")
        self.assert_status(0, BIN / "dotme-nono")
        self.assertEqual(
            self.calls(), ["pull example/pack@1.2.3", "pin example/pack"]
        )

    def test_failed_pull_is_retried_without_stopping_dotme(self):
        self.stub("nono", 'echo "$@" >> "{}"; exit 1'.format(self.log))
        self.assert_status(0, BIN / "dotme-nono")
        self.assert_status(0, BIN / "dotme-nono")
        self.assertEqual(self.calls(), ["pull example/pack@1.2.3"] * 2)


if __name__ == "__main__":
    unittest.main()
