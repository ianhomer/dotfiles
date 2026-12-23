# Testing

This repository holds dotfiles and the `dotme` scripts that install and manage
them, and is tested in four ways: [`lint.sh`](test/scripts/lint.sh) checks
syntax and formatting, Python `unittest` tests in `test/fixtures/` cover the
scripts in `bin/`, Jest covers the sample code in `test/`, and an install test
sets up the dotfiles from scratch in an Ubuntu container.
[CI](.github/workflows/test.yaml) runs all of these except Jest on every push.

## Full

Run from the root of the checkout, with Docker running (`colima start`).

1. Install test packages

   ```bash
   (cd test && pnpm install --frozen-lockfile)
   ```

   runs in: 10s

2. Lint every file

   ```bash
   bash test/scripts/lint.sh
   ```

   runs in: 10s

3. Test the scripts

   ```bash
   python3 -m unittest discover -s test/fixtures
   ```

   runs in: 20s

4. Run Jest

   ```bash
   (cd test && pnpm exec jest)
   ```

   runs in: 2s

5. Build the install test image

   ```bash
   docker build -t local/ubuntu-dotfiles -f test/os/ubuntu/Dockerfile .
   ```

   runs in: 2m

6. Verify the install

   ```bash
   docker run --rm local/ubuntu-dotfiles bash -c \
     '. ~/.bash_profile; . ~/.bashrc; ~/dotfiles/bin/dotme verify'
   ```

   runs in: 10s

## Selective

Run step 1, then any that match your change.

1. Lint changed files (`--fix` to fix)

   ```bash
   bash test/scripts/lint.sh --changed
   ```

   runs in: 1s

2. `bin/` changed: test the scripts

   ```bash
   python3 -m unittest discover -s test/fixtures
   ```

   runs in: 20s

3. One test file only

   ```bash
   python3 -m unittest discover -s test/fixtures -p test_clean_brew.py
   ```

   runs in: 1s

4. One component. **Changes your machine**, and uses `~/dotfiles`, not a
   [worktree](#testing-in-a-worktree)

   ```bash
   dotme-node -f # or dotme-brew, dotme-osx, dotme-test
   ```

   runs in: 1m

5. `dotfiles/`, stow or shims changed: steps 5 and 6 of [Full](#full)

   runs in: 2m

6. `test/` changed: run Jest, after step 1 of [Full](#full)

   ```bash
   (cd test && pnpm exec jest)
   ```

   runs in: 2s

## Troubleshooting

### Testing in a worktree

Changes are made in
[worktrees](.agents/skills/implement-change/SKILL.md#worktrees). Lint, the
script tests and the install test check the worktree's files, but `dotme` and
`dotme-<name>` use the files in `~/dotfiles`. Report those as still to do. To
run them, the user can use `git -C ~/dotfiles switch --detach <branch>`, then
switch back to `main` afterwards.

### Lint problems

- **Prettier or ESLint not found:** install the packages (step 1 of
  [Full](#full)) in the checkout you are testing. Run it from `test/`, as
  Corepack only finds the pinned `pnpm` version there.
- **`shellcheck`, `fish` or `zsh` not installed:** the check is skipped locally
  but fails in CI. `dotme brew` installs `shellcheck`.
- **`--changed` lists unexpected files:** it compares with `origin/main`, so run
  `git fetch`. It checks every file if the lint configuration changed.
- **Markdown formatting fails:** Prettier wraps Markdown, so don't wrap by hand.
  `.prettierignore` lists what is left out.
- **Hook not running:** `dotme` installs it, or run `dotme-hooks -f`. It runs
  `lint.sh --changed` on what is being committed.

### Jest

- **`node: not found`, or `testRunner option was not found`:** the Node.js on
  `PATH` is missing or too old for Jest. Switch to a newer one, for example with
  `nvm use 22`.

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
