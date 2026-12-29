# Testing

This repository holds dotfiles and the `dotme` scripts that install and manage
them, and is tested in four ways: [`lint.sh`](test/scripts/lint.sh) checks
syntax and formatting, Python `unittest` tests in `test/fixtures/` cover the
scripts in `bin/`, Jest covers the sample code in `test/`, and an install test
sets up the dotfiles from scratch in an Ubuntu container.
[CI](.github/workflows/build.yaml) runs all of these on every push. It runs the
install test directly on its runner, not in the container that
`make test-install` uses.

## Setup

Needed once. Commands run from the root of the checkout, and `make` lists them
all. macOS already has `zsh`, while `make` and `python3` come with the Xcode
Command Line Tools.

1. Install `git`, `stow`, `fish`, `shellcheck`, `colima`, `docker` and
   `docker-buildx` from the [Brewfile](config/brew/Brewfile). **Changes your
   machine**\
   `dotme-brew -f`\
   runs in: 2m
2. Install the Node.js in [`.node-version`](dotfiles/node/.node-version) with
   `nvm`, and `pnpm` if missing. **Changes your machine**\
   `make setup-node`\
   runs in: 30s\
   then switch your shell to it, as `make` can't\
   `nvm use (cat dotfiles/node/.node-version)`
3. Test packages are installed by `make lint`, `make lint-fix` and
   `make test-js`. In a new checkout or worktree, install them yourself before
   running a script or committing without those\
   `make setup`\
   runs in: 10s
4. For the install test, link the `buildx` plugin and start Docker with Colima.
   **Changes your machine**\
   `mkdir -p ~/.docker/cli-plugins`\
   `ln -sfn "$(brew --prefix)/opt/docker-buildx/bin/docker-buildx" ~/.docker/cli-plugins/`\
   `colima start`\
   runs in: 30s

An `agent-claude` session uses its own Colima VM instead of step 4. Start it
before the session, as [Docker](docs/agent-claude.md#docker) describes.

## Full

Run `make test` after [Setup](#setup), or run each step in turn.

1. Lint every file\
   `make lint`\
   runs in: 10s
2. Test the scripts\
   `make test-scripts`\
   runs in: 20s
3. Run Jest\
   `make test-js`\
   runs in: 2s
4. Install from scratch in a container and verify\
   `make test-install`\
   runs in: 2m

## Selective

Run step 1, then any that match your change.

1. Lint changed files (`make lint-fix` to fix)\
   `make lint changed`\
   runs in: 1s
2. `bin/` changed: test the scripts\
   `make test-scripts`\
   runs in: 20s
3. One test file only\
   `make test-script FILE=test_clean_brew.py`\
   runs in: 1s
4. One component, for example node. **Changes your machine**, and uses
   `~/dotfiles`, not a [worktree](#testing-in-a-worktree)\
   `dotme-node -f`\
   runs in: 1m
5. `dotfiles/`, stow or shims changed: run the install test\
   `make test-install`\
   runs in: 2m
6. `test/` changed: run Jest\
   `make test-js`\
   runs in: 2s

## Troubleshooting

### Testing in a worktree

In a worktree, lint, the script tests and the install test check the worktree's
files, but `dotme` and `dotme-<name>` use the files in `~/dotfiles`. Report
those as still to do. To run them, the user can use
`git -C ~/dotfiles switch --detach <branch>`, then switch back to `main`
afterwards.

### Lint problems

- **Prettier or ESLint not found:** install the packages (step 3 of
  [Setup](#setup)) in the checkout you are testing. Run it from `test/`, where
  `pnpm` finds its pinned version.
- **`shellcheck`, `fish` or `zsh` not installed:** the check is skipped locally
  but fails in CI. `dotme-brew -f` installs `shellcheck`.
- **`--changed` lists unexpected files:** it compares with `origin/main`, so run
  `git fetch`. It checks every file if the lint configuration changed.
- **Markdown formatting fails:** Prettier wraps Markdown, so don't wrap by hand.
  `.prettierignore` lists what is left out.
- **Hook not running:** `dotme` installs it, or run `dotme-hooks -f`. It runs
  `lint.sh --changed` on what is being committed.

### Jest

- **`node: not found`, or `testRunner option was not found`:** the Node.js on
  `PATH` is missing or too old for Jest. Switch to a newer one, for example with
  `nvm use 26`.

### Script tests

- The `dotme-gpg` tests need `git` and `stow`.
- New tests of a script extend `ScriptTestCase` in
  [`test/fixtures/helper.py`](test/fixtures/helper.py), which gives each test a
  temporary `HOME` and a minimal environment. It is not a sandbox, so stub any
  command that would change the machine.

### Install test

**Don't run the CI steps directly on your own machine.** They delete `~/.bashrc`
and `~/.bash_profile`, and `dotme -i` saves a component filter that stays until
you clear it with `should-run -a`. Use the container instead.
