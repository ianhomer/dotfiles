---
id: local-config
status: active
date: 2026-12-25
tags: [dotfiles, configuration, terminal, developer-experience]
---

# Manage local configuration in one place

## Need

A developer works on more than one computer. Configuration that is set up by
hand on each one drifts apart, is hard to repeat on a new machine and is easy to
lose.

This repository holds the configuration for a local user environment in one
place, and applies it consistently to each computer.

## Focus

- **Terminal based:** you set up, update and check a computer from the command
  line.
- **Developer experience:** the shell, editor, git and other tools feel the same
  on each computer, with as little to remember and do by hand as possible.
- **Enablement:** a new or rebuilt computer is soon ready for work, and an
  improvement made on one reaches the others.

## Requirements

- The repository is the source of truth for shared configuration, and git keeps
  its history.
- One command sets up a new computer, and one command keeps it up to date.
- Applying the configuration again is safe.
- An existing file is not lost when the configuration replaces it.
- What differs on one computer can be set there, without changing the shared
  configuration.
- Secrets and private information stay out of the repository, as it is public.
- macOS is the main platform. Linux support must not get in its way.

## Out of scope

- Managing servers or shared environments.
- Managing more than one user's configuration on a computer.
- Backing up or syncing personal data.
- A graphical interface.

## Success

- On a new computer, you can follow the [README](../../../README.md) and be
  ready to work without copying files from another one.
- After an update, computers on the same platform have the same shared
  configuration.
