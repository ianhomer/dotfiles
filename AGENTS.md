# AGENTS.md

## Project overview

This is a dotfiles repository for configuring development environments. It uses
GNU Stow to symlink configuration files into place and provides shell scripts
for installation and ongoing management.

## Guardrails

[GUARDRAILS.md](GUARDRAILS.md) defines the safety boundaries for this
repository. Read it before making a change. Changes MUST stay within it. If a
task can't be done without breaking a guardrail, stop and ask.

## Repository structure

```
dotfiles/
├── bin/              # Utility scripts and the `dotme` command
├── dotfiles/         # Actual dotfile configs organised by tool
│   ├── fish/         # Fish shell configuration
│   ├── zsh/          # Zsh configuration
│   ├── git/          # Git configuration
│   └── ...           # Other tool configs
├── docs/             # Documentation
├── test/             # Test suite and fixtures
│   ├── fixtures/     # Script tests
│   └── os/           # OS-specific installation tests
├── start              # Initial installation script
└── README.md
```

## Key commands

### First-time setup

```bash
# Clone and install (fresh system)
git clone https://github.com/ianhomer/dotfiles ~/dotfiles
~/dotfiles/start
```

### Ongoing management

```bash
# Update and run administrative actions
dotme

# Get help
dotme -h

# Run specific components
dotme-brew    # Install/update brew packages
dotme fish    # Configure fish shell
dotme git     # Configure git
dotme doctor  # Check system health
```

### Recommending commands

When you recommend that someone applies a change, give `dotme`, `dotme-<name>`
or another command this repository provides, not the underlying tool. This runs,
and so tests, the repository's own setup. For example, to install a new package,
don't recommend `brew install`. Add it to `config/brew/Brewfile` in a PR and,
once that's merged, recommend `dotme -f pull`, which pulls even if `dotme` ran
in the last hour.

Say what else the command does, such as that `dotme -f pull` is a full `dotme`
run, which for now upgrades every installed package when the `Brewfile` has
changed. Where no command here does the job, give the tool's command and say so.

### Testing

Read [TESTING.md](TESTING.md) before doing anything related to testing,
including verifying a change.

### Scripts (in `bin/`)

- `dotme` - Main administration command
- `dotme-start` - Bootstrap script
- `dotme-brew` - Homebrew package management
- `backup-me` - Backup script
- Various utility functions in `bin/functions/`

## Making changes

If you have the `implement-change` skill, use it. If not, make each change on
its own branch, in a worktree outside `~/dotfiles` without switching the main
checkout's branch, open a pull request and ask for a review.

## Conventions

Write docs, code comments and messages as [VOICE.md](VOICE.md) describes.

Record design decisions in [docs/decisions](docs/decisions/README.md), and read
it before changing what a decision covers.

Specs of what we want and why are in [docs/specs](docs/specs/README.md). Read
the active ones that cover your change.

### File organisation

- Each tool's dotfiles live in `dotfiles/<tool>/`
- Use GNU Stow structure: `dotfiles/<tool>/.<path>/<to>/<config>`
- Binary scripts go in `bin/` and should be executable

### Shell scripts

- Use `#!/usr/bin/env bash` or `#!/usr/bin/env sh` shebang
- Include `set -e` for error handling where appropriate
- Use the logging functions in `bin/functions/log.sh`

### Configuration files

- Fish: `dotfiles/fish/.config/fish/`
- Zsh: `dotfiles/zsh/.zshrc`
- Git: `dotfiles/git/.gitconfig`

## Local customisation

Create `~/.config/dotme/.env` for local overrides:

```properties
MY_NOTES=my-notes
```

## Pre-commit hooks

The repository has pre-commit and pre-push hooks in `.hooks/`, installed by
`dotme` or `dotme-hooks -f`. They block commits and pushes on `main`, and the
pre-commit hook runs the [lint script](TESTING.md#selective) on what the branch
changes. Fix what it reports, don't skip it.

## Environment notes

- macOS is the primary target (Apple Silicon and Intel)
- Some Linux support exists (Ubuntu, Alpine)
- Homebrew is used for package management on macOS
- Fish and Zsh are both configured
- Neovim is the primary editor

## Housekeeping

Fixing warnings and upgrades from `dotme` runs.

- Force one component with `dotme -f <name>` or `dotme-<name> -f`. `dotme -F`
  takes no name and clears the run cache for every component.
- Running a component changes the machine (installs, updates, removals).
- Homebrew: packages are listed in `config/brew/Brewfile`. Update it when a cask
  is renamed or dropped. Don't hardcode app versions in paths or names.
- Fish plugins: pinned to commit SHAs in
  `dotfiles/fish/.config/fish/fish_plugins`. Review the upstream diff before
  changing one. The fisher SHA is repeated in `bin/dotme-fisher`.
- Global node packages: existing ranges in `config/node/global.txt` are excluded
  from [GUARDRAILS.md](GUARDRAILS.md#exclusions) until a follow-up PR; new
  entries use an exact version. Don't update with `--latest`. Each global
  package is installed in isolation, so linter plugins belong in a project's own
  `package.json`.
- `test/`: `dotme-test` installs from the lockfile and doesn't upgrade. Upgrade
  with `pnpm update --latest` in `test/` and commit the result. Hold back a
  package with `pnpm.updateConfig.ignoreDependencies` in `test/package.json`.
- `typescript` in `test/` is the 6.0 compatibility package, as
  `typescript-eslint` can't use 7 yet. `@typescript/native` provides `tsc` 7.
- `test/package.json` overrides `glob` to silence deprecations. Try removing the
  override first if `jest` breaks.
- `test/package.json` overrides `minimatch` under `test-exclude` to clear
  security advisories that `minimatch` 10 has no fix for. Drop the override once
  `jest` pulls in a `test-exclude` that uses a patched `minimatch`.
- macOS confirms each change of default app, so only change mappings in
  `config/osx/duti.config` that differ, for apps that are installed.
- Find where a deprecation comes from (`pnpm why`, `pnpm why -g`) before fixing
  it. Leave transitive ones unless asked.
- Verify by re-running the command that warned. See [TESTING.md](TESTING.md).

## Common tasks

### Adding a new tool configuration

1. Create `dotfiles/<tool>/.<config-path>/`
2. Add config files
3. Add installation step to `bin/dotme-<tool>` if needed
4. Update `bin/dotme` to call the new script

### Adding a new bin script

1. Create file in `bin/`
2. Make it executable: `chmod +x bin/<script>`
3. Add help text and follow existing patterns

### Testing changes

See [TESTING.md](TESTING.md).
