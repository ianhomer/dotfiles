from helper import BIN, ROOT, ScriptTestCase


class ShimTest(ScriptTestCase):
    def exports(self, output):
        lines = output.splitlines()
        for line in lines:
            self.assertRegex(line, r"^export \w+=")
        return dict(line[len("export "):].split("=", 1) for line in lines)

    def test_exports_the_environment(self):
        exports = self.exports(self.assert_status(0, "shim"))
        self.assertEqual(
            sorted(exports),
            [
                "DOTFILES_BIN", "DOTFILES_DIR", "DOTME_CONFIG", "ME",
                "MY_DO", "MY_NOTES", "MY_RECIPIENT", "REMOTE_DIR",
                "SHIM_LOADED", "SHIM_OS", "SHIM_SED", "THINGS_DIR",
            ],
        )
        self.assertEqual(exports["DOTFILES_BIN"], str(BIN))
        self.assertEqual(exports["DOTFILES_DIR"], str(ROOT))
        self.assertEqual(
            exports["DOTME_CONFIG"], str(self.home / ".config/dotme")
        )

    def test_update_writes_the_cache_and_ini_file(self):
        expected = self.assert_status(0, "shim", "-f")
        self.assert_status(0, "shim", "-u")
        cache = self.home / ".config/dotme/.shim"
        self.assertEqual(cache.read_text(), expected)
        ini = self.home / ".config/thingity/thingity.ini"
        self.assertIn("MY_NOTES = my-notes\n", ini.read_text())
