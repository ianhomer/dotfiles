---
id: DOT001
status: accepted # proposed | accepted | deprecated | superseded
date: 2026-12-25
scope:
  - bin/dotme-claude
  - config/claude/**
tags: [claude, stow, settings, privacy]
---

# Merge Claude settings instead of stowing them

## Context

We want plain `claude` to be safe by default, however it is started. Most
configuration here is a static file that Stow links into place, but
`~/.claude/settings.json` is not only ours:

- Claude Code writes to it, for example when you change the theme, model or
  plugins, or add a permission rule for your user. These change often.
- What it holds can be private, such as paths, hostnames, names of private
  repositories in plugin marketplaces, or API keys in `env`. This repository is
  public.

## Decision

[`dotme-claude`](../../bin/dotme-claude) merges
[`safe-settings.json`](../../config/claude/safe-settings.json) into the user
settings. It takes over the sandbox and permission settings, apart from your
deny and ask rules, and leaves everything else. It saves the previous file
before changing it.

## Consequences

- There is more code than a stowed file, and it needs tests.
- Changes to the settings it owns last until the next `dotme` run.
- This is a safe default, not an enforced one. Project settings rank above user
  settings, so a repository can override some of them.

## Rejected alternatives

- Stow `settings.json`: Claude Code's changes would show up in this repository,
  one careless commit from being published. Stow also won't replace an existing
  file without extra handling.
- Managed settings: enforced over all other settings, but needs `sudo` and also
  applies to `agent-claude`, which relies on turning Claude's sandbox off and
  using auto mode.
- `claude --settings <file>` from a shell function or wrapper: a static file,
  but it only covers what starts Claude through the wrapper, not an IDE or a
  script that runs `claude` directly.
