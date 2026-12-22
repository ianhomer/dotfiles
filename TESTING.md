# Testing

CI is defined in [`.github/workflows/test.yaml`](.github/workflows/test.yaml). It
runs on Ubuntu on every push, with three jobs: `test`, `test-dotme` and
`test-vim`.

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

## BATS tests (CI job `test`)

Covers the scripts in `bin/`. On macOS, install the tools once. The test helper
expects the libraries under Homebrew's `lib` directory.

```bash
brew tap bats-core/bats-core
brew install bats-core bats-support bats-assert
```

Then:

```bash
cd test && bats -T fixtures
```

## Install test (CI job `test-dotme`)

Installs from scratch and runs `dotme verify`.

**Don't run the CI steps directly on your own machine.** They delete `~/.bashrc`
and `~/.bash_profile`, and `dotme -i` saves a component filter that stays until
you clear it with `should-run -a`.

Use a container instead (start Docker first, for example `colima start`):

```bash
docker build -t local/ubuntu-dotfiles -f test/os/ubuntu/Dockerfile .
docker run --rm local/ubuntu-dotfiles bash -c \
  '. ~/.bash_profile; . ~/.bashrc; ~/.dotfiles/bin/dotme verify'
```

## Vim tests (CI job `test-vim`)

Runs the Vader tests. CI runs them with both Vim and Neovim.

```bash
cd test/vim
make test                    # Neovim
VIM_COMMAND=vim make test    # Vim
```

## Lint (not run in CI)

```bash
cd test
pnpm install
pnpm lint
```

## What to run

| Changed                    | Run                           |
| -------------------------- | ----------------------------- |
| One `bin/dotme-<name>`     | `dotme-<name> -f`, then BATS  |
| Other scripts in `bin/`    | BATS                          |
| `dotfiles/`, stow or shim  | Install test                  |
| Vim or Neovim config       | Vim tests                     |
| `test/` packages or config | `pnpm lint`, `pnpm exec jest` |
