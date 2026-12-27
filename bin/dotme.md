# dotme user guide

## NAME

**dotme** - manage environment driven by these "dot files".

## SYNOPSIS

**dotme [-h] [-vdF] [-f module]** [command]

## DESCRIPTION

The **dotme** utility installs and configures a local computer environment based
driven by an opinionated set of "dot files". These "dotfiles" drive a common
configuration for tools like vim, fish, and brew. By running this on all local
environment you can ensure that all local environments worked on are the
configured the same.

Supported commands are as follows:

- **packages**: install packages with local package manager, e.g. brew or pacman
- **clean**: clean up caches
- **help**: this help
- **install** (default): install all configurations
- **pull**: update local configuration files from git source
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

## OPTIONS

- `-h`: this help
- `-v`: verbose mode
- `-f module`: force dotme module to run
- `-F`: force every module to run
- `-d`: dry run
