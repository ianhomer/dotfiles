# dotme user guide

## NAME

**dotme** - manage environment driven by these "dot files".

## SYNOPSIS

**dotme [-h] [-vdF] [-f module] [-e pattern] [-i pattern]** [command]

## DESCRIPTION

The **dotme** utility installs and configures a local computer environment based
driven by an opinionated set of "dot files". These "dotfiles" drive a common
configuration for tools like Neovim, fish, and brew. By running this on all
local environment you can ensure that all local environments worked on are the
configured the same.

Supported commands are as follows:

- **packages**: install packages with local package manager, e.g. brew or apt
- **clean**: clean up caches
- **help**: this help
- **install** (default): install all configurations
- **stow**: stow the configuration files so that each tool picks up the desired
  configuration.
- **uninstall**: uninstall the dot file configuration, reversing some of the
  steps made during installing. Note that this is not a complete reversal, for
  example applications installed with brew will remain.
- **unstow**: reverse of the **stow** operation
- **update**: update packages already installed, e.g. brew packages

## CLAUDE

On macOS, **install** puts `config/claude/safe-settings.json` into your Claude
user settings. It replaces the sandbox and permission settings on every run,
removing any allow rules you have added, and keeps your deny and ask rules and
other settings. The previous file is saved beside it as `settings.json.bak-*`.
This means that plain `claude` has no network access for commands, no web or MCP
tools, no access outside the current folder and no auto mode. Start it in the
folder to work on, as starting it in your home folder allows all of it.

## OPENCODE

On macOS, **install** puts `config/opencode/safe-settings.json` into your global
opencode config, so that opencode asks before it runs commands or edits. It
removes your allow rules on every run, and saves the previous file. This is not
a sandbox, see `docs/opencode.md`.

## OPTIONS

- `-h`: this help
- `-v`: verbose mode
- `-f module`: force dotme module to run
- `-F`: force every module to run
- `-d`: dry run
- `-e pattern`: skip the modules whose script names match the regular expression
- `-i pattern`: run only the modules whose script names match the regular
  expression

`-e` and `-i` save the filter and exit without running a command. It applies to
later runs until you set another or clear it with `should-run -a`.
`dotme-claude`, `dotme-opencode` and `dotme-modules` run whatever the filter.
