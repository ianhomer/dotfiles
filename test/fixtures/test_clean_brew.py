from helper import ROOT, ScriptTestCase


class CleanBrewTest(ScriptTestCase):
    def test_cleans_up_against_the_repository_brewfile(self):
        log = self.tmp / "brew.log"
        self.stub("brew", 'echo "$@" >>"{}"'.format(log))
        self.assert_status(0, "clean-brew")
        brewfile = ROOT / "config/brew/Brewfile"
        self.assertTrue(brewfile.is_file())
        self.assertIn(
            "bundle cleanup --file={}".format(brewfile),
            log.read_text().splitlines(),
        )
