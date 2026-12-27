from helper import ScriptTestCase


class BackupThingsTest(ScriptTestCase):
    def test_shows_help(self):
        output = self.assert_status(0, "backup-things", "-h")
        self.assertIn("Backup local thing repositories", output)
