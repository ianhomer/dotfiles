from helper import ROOT, ScriptTestCase

LINT = ROOT / "test/scripts/lint.sh"
BROKEN = "#!/usr/bin/env bash\nif\n"


class LintTest(ScriptTestCase):
    """Uses a throwaway repository, with a script that is already broken on
    main. Only the shell check is run, as the others need node packages."""

    def setUp(self):
        super().setUp()
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.stub("shellcheck")
        (self.home / ".gitconfig").write_text(
            "[user]\nname = Test\nemail = test@example.com\n"
        )
        self.git("init", "-q")
        self.write("old.sh", BROKEN)
        self.commit()
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("checkout", "-q", "-b", "change")

    def git(self, *args):
        self.assert_status(0, "git", "-C", self.repo, *args)

    def write(self, name, content):
        file = self.repo / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "test")

    def lint(self, status, *args):
        command = 'cd "$1" && shift && exec bash "$@"'
        return self.assert_status(
            status, "bash", "-c", command, "-", self.repo, LINT, *args
        )

    def test_checks_every_file_by_default(self):
        self.assertIn("old.sh", self.lint(1, "shell"))

    def test_changed_leaves_out_files_that_match_main(self):
        self.write("new.sh", "#!/usr/bin/env bash\n")
        self.commit()
        self.lint(0, "--changed", "shell")

    def test_changed_covers_committed_and_uncommitted_files(self):
        self.write("new file.sh", BROKEN)
        self.assertIn("new file.sh", self.lint(1, "--changed", "shell"))
        self.commit()
        self.assertIn("new file.sh", self.lint(1, "--changed", "shell"))

    def test_changed_checks_every_file_if_the_lint_config_changed(self):
        self.write(".editorconfig", "root = true\n")
        self.assertIn("old.sh", self.lint(1, "--changed", "shell"))

    def test_changed_checks_every_file_without_a_main_to_compare_with(self):
        self.git("update-ref", "-d", "refs/remotes/origin/main")
        self.assertIn("old.sh", self.lint(1, "--changed", "shell"))

    def test_missing_tool_only_fails_in_ci(self):
        self.write("new.fish", "echo\n")
        self.assertIn(
            "fish is not installed", self.lint(0, "--changed", "shell")
        )
        self.env["CI"] = "true"
        self.lint(1, "--changed", "shell")

    def test_rejects_an_unknown_option(self):
        self.lint(2, "--chnaged")

    def pre_commit(self, status):
        command = 'cd "$1" && exec "$2"'
        return self.assert_status(
            status, "bash", "-c", command, "-", self.repo,
            ROOT / ".hooks/pre-commit",
        )

    def test_pre_commit_lints_what_is_staged(self):
        # The hook runs the branch's own script, with a Prettier that passes
        self.write("old.sh", "")
        self.write("test/scripts/lint.sh", LINT.read_text())
        self.write(".gitignore", "node_modules/\n")
        prettier = self.repo / "test/node_modules/.bin/prettier"
        self.write(prettier, "#!/bin/sh\n")
        prettier.chmod(0o755)
        self.commit()
        # On main, so that only the new file is a change
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

        self.write("new.sh", BROKEN)
        self.git("add", "new.sh")
        self.write("new.sh", "#!/usr/bin/env bash\n")
        self.assertIn("new.sh", self.pre_commit(1))
        self.git("add", "new.sh")
        self.write("new.sh", BROKEN)
        self.pre_commit(0)
