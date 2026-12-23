from helper import ScriptTestCase


class GpgTest(ScriptTestCase):
    def setUp(self):
        super().setUp()
        self.allow("stow")
        self.stub("gpg")
        self.stub("gpgconf")
        self.config = self.home / ".config/git/config"
        self.config.parent.mkdir(parents=True)
        self.config.symlink_to("../../.dotfiles/dotfiles/git/.config/git/config")
        self.assert_status(
            0, "git", "config", "--file", self.home / ".gitconfig",
            "user.signingkey", "ABC123",
        )

    def test_replaces_a_broken_link_and_turns_signing_on(self):
        self.assert_status(0, "dotme-gpg")
        output = self.assert_status(
            0, "git", "-C", self.home, "config", "--type=bool", "commit.gpgsign"
        )
        self.assertEqual(output, "true\n")

    def test_does_not_link_git_config_when_signing_fails(self):
        self.stub("gpg", '[ "$1" = "--list-secret-keys" ]')
        self.assert_status(1, "dotme-gpg")
        self.assertFalse(self.config.exists())
