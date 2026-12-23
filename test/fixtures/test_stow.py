import os

from helper import ScriptTestCase


class StowTest(ScriptTestCase):
    """Stows packages made for the test, not the real ones."""

    def setUp(self):
        super().setUp()
        self.allow("stow")
        self.packages = self.tmp / "packages"
        platform = self.assert_status(0, "get-platform").strip()
        self.add_file("platform/" + platform + "/system", ".system")

    def add_file(self, package, name):
        file = self.packages / package / name
        file.parent.mkdir(parents=True)
        file.write_text(package)
        # Not changed since the last run set up in stow()
        os.utime(file, (0, 0))
        return file

    def link(self, name, destination):
        link = self.home / name
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(destination)
        return link

    def stow(self, status, *args):
        # A last run that is newer than the packages but older than the script
        record = self.home / ".config/dotme/should-run/last-run-dotme-stow"
        record.parent.mkdir(parents=True, exist_ok=True)
        record.touch()
        os.utime(record, (1000, 1000))
        return self.assert_status(
            status, "dotme-stow", "-d", self.packages, *args
        )

    def test_replaces_links_to_the_old_location(self):
        files = {
            "aaa": self.add_file("aaa", "Library/App Support/a/config"),
            "bbb": self.add_file("bbb", ".bbbrc"),
        }
        links = {
            "aaa": self.link(
                "Library/App Support/a/config",
                "../../../.dotfiles/dotfiles/aaa/Library/App Support/a/config",
            ),
            "bbb": self.link(".bbbrc", ".dotfiles/dotfiles/bbb/.bbbrc"),
        }
        self.stow(0)
        for name, link in links.items():
            self.assertTrue(link.is_symlink())
            self.assertEqual(link.resolve(), files[name])

    def test_leaves_other_broken_links(self):
        self.add_file("aaa", ".aaarc")
        link = self.link(".aaarc", "my.dotfiles/dotfiles/aaa/.aaarc")
        self.stow(1, "-f")
        self.assertEqual(
            os.readlink(link), "my.dotfiles/dotfiles/aaa/.aaarc"
        )

    def test_leaves_links_to_an_old_location_that_still_exists(self):
        self.add_file("aaa", ".aaarc")
        old = self.home / ".dotfiles/dotfiles/aaa/.aaarc"
        old.parent.mkdir(parents=True)
        old.write_text("mine")
        link = self.link(".aaarc", ".dotfiles/dotfiles/aaa/.aaarc")
        self.stow(1, "-f")
        self.assertEqual(link.resolve(), old)

    def test_leaves_real_files(self):
        self.add_file("aaa", ".aaarc")
        file = self.home / ".aaarc"
        file.write_text("mine")
        self.stow(1, "-f")
        self.assertEqual(file.read_text(), "mine")

    def test_dry_run_reports_every_old_link_and_keeps_them(self):
        links = []
        for name in ("aaa", "bbb"):
            self.add_file(name, "." + name + "rc")
            target = ".dotfiles/dotfiles/{0}/.{0}rc".format(name)
            links.append(self.link("." + name + "rc", target))
        output = self.stow(0, "-r")
        for link in links:
            self.assertIn("Would remove old link", output)
            self.assertIn(str(link), output)
            self.assertIn(".dotfiles", os.readlink(link))
        record = self.home / ".config/dotme/should-run/last-run-dotme-stow"
        self.assertEqual(record.stat().st_mtime, 1000)
