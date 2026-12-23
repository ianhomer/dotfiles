# Testing

CI is defined in [`.github/workflows/test.yaml`](.github/workflows/test.yaml).
It runs on Ubuntu on every push, with two test jobs, `test-scripts` and
`test-dotme`, and two check jobs, `check-scripts` and `lint-markdown`. A fifth
job, `test`, passes only if all of them pass.

## Quick check while working on one component

Run the component directly. It is much quicker than a full `dotme` run.

```bash
dotme-node -f   # also dotme-brew -f, dotme-osx -f, dotme-test -f
```

`-f` forces a run even if nothing has changed. These commands change your
machine, so read the output for warnings as well as errors. For a syntax check
that changes nothing:

```bash
bash -n bin/dotme-node
```

## Testing in a worktree

Changes are made in
[worktrees](.agents/skills/implement-change/SKILL.md#worktrees).

- `bash -n`, `shellcheck`, lint, the script tests and the container install test
  run from the worktree and check its files. Lint needs its own `pnpm install`
  there.
- `dotme` and `dotme-<name>` use the files in `~/dotfiles`, so they don't test a
  worktree. Report them as still to do. To run them, the user can use
  `git -C ~/dotfiles switch --detach <branch>`, then switch back to `main`
  afterwards.

## Script checks (CI job `check-scripts`)

Syntax checks the shell, zsh and fish scripts and runs `shellcheck` on errors,
without running them. A tool that isn't installed is skipped, and CI has no
`fish` or `zsh`.

```bash
bash test/scripts/check-scripts.sh
```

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

## Markdown lint (CI job `lint-markdown`)

Prettier wraps Markdown to the width in `.editorconfig`, so don't wrap by hand.
Fix, then commit what it changes. Needs `node` on the `PATH`.

```bash
pnpm --dir test install --frozen-lockfile
pnpm --dir test lint:md:fix
```

`pnpm --dir test lint:md` only checks. `.prettierignore` lists what is left out.

## Lint (not run in CI)

```bash
cd test
pnpm install
pnpm lint
```

## What to run

| Changed                    | Run                           |
| -------------------------- | ----------------------------- |
| One `bin/dotme-<name>`     | `dotme-<name> -f`, then tests |
| Other scripts in `bin/`    | Tests                         |
| `dotfiles/`, stow or shim  | Install test                  |
| `test/` packages or config | `pnpm lint`, `pnpm exec jest` |
| Markdown                   | `pnpm --dir test lint:md:fix` |
