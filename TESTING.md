# Testing

CI is defined in [`.github/workflows/test.yaml`](.github/workflows/test.yaml).
It runs on Ubuntu on every push, with three jobs, `lint`, `test-scripts` and
`test-dotme`. A fourth job, `test`, passes only if all of them pass.

## Quick check while working on one component

Run the component directly. It is much quicker than a full `dotme` run.

```bash
dotme-node -f   # also dotme-brew -f, dotme-osx -f, dotme-test -f
```

`-f` forces a run even if nothing has changed. These commands change your
machine, so read the output for warnings as well as errors. For a check that
changes nothing, use [lint](#lint-ci-job-lint).

## Testing in a worktree

Changes are made in
[worktrees](.agents/skills/implement-change/SKILL.md#worktrees).

- Lint, the script tests and the container install test run from the worktree
  and check its files. ESLint needs its own `pnpm install` there.
- `dotme` and `dotme-<name>` use the files in `~/dotfiles`, so they don't test a
  worktree. Report them as still to do. To run them, the user can use
  `git -C ~/dotfiles switch --detach <branch>`, then switch back to `main`
  afterwards.

## Lint (CI job `lint`)

There is one way to lint, [`test/scripts/lint.sh`](test/scripts/lint.sh). It
checks shell, zsh and fish syntax, `shellcheck` errors, formatting with
Prettier, and JavaScript and TypeScript with ESLint.

```bash
bash test/scripts/lint.sh --changed        # files that differ from main
bash test/scripts/lint.sh --changed --fix  # and fix what can be fixed
bash test/scripts/lint.sh                  # every file, as CI does
bash test/scripts/lint.sh -h               # run only some of the checks
```

| Where             | What it runs                                |
| ----------------- | ------------------------------------------- |
| By hand           | Any of the above, or `pnpm lint` in `test/` |
| Pre-commit hook   | `--changed`, on what is being committed     |
| CI                | Every file                                  |
| `review-pr` setup | The `shell` check on every file             |

- `--changed` compares with `origin/main`, so run `git fetch` first if it is
  old. It checks every file if the lint configuration changed.
- Prettier and ESLint need their packages installed. Run it from `test/`, as
  Corepack only finds the pinned `pnpm` version there:
  `(cd test && pnpm install --frozen-lockfile)`.
- A missing `shellcheck`, `fish` or `zsh` is reported and skipped locally, but
  fails in CI. `dotme brew` installs `shellcheck`.
- `dotme` installs the hook, or run `dotme-hooks -f`.
- Prettier wraps Markdown, so don't wrap by hand. `.prettierignore` lists what
  is left out.

## Script tests (CI job `test-scripts`)

Covers the scripts in `bin/`, with Python's built-in `unittest`, so there is
nothing to install for the tests themselves. The `dotme-gpg` tests need `git`
and `stow`.

```bash
python3 -m unittest discover -s test/fixtures
```

Tests of a script extend `ScriptTestCase` in
[`test/fixtures/helper.py`](test/fixtures/helper.py), which gives each test a
temporary `HOME` and a minimal environment. It is not a sandbox, so stub any
command that would change the machine.

## Install test (CI job `test-dotme`)

Installs from scratch and runs `dotme verify`.

**Don't run the CI steps directly on your own machine.** They delete `~/.bashrc`
and `~/.bash_profile`, and `dotme -i` saves a component filter that stays until
you clear it with `should-run -a`.

Use a container instead (start Docker first, for example `colima start`):

```bash
docker build -t local/ubuntu-dotfiles -f test/os/ubuntu/Dockerfile .
docker run --rm local/ubuntu-dotfiles bash -c \
  '. ~/.bash_profile; . ~/.bashrc; ~/dotfiles/bin/dotme verify'
```

## What to run

| Changed                    | Run                           |
| -------------------------- | ----------------------------- |
| One `bin/dotme-<name>`     | `dotme-<name> -f`, then tests |
| Other scripts in `bin/`    | Tests                         |
| `dotfiles/`, stow or shim  | Install test                  |
| `test/` packages or config | Lint, `pnpm exec jest`        |
| Anything                   | Lint with `--changed`         |
