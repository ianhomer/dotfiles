---
id: DOT002
status: accepted
date: 2026-12-24
scope:
  - bin/agent-claude
  - dotfiles/nono/**
  - config/nono/**
tags: [claude, nono, sandbox, security]
---

# Isolate agent-claude with nono

## Context

We want Claude Code to work by itself, without asking about each command. It
then needs a boundary that it can't relax, which keeps it away from our keys,
keychains, other projects and most of the network.

## Decision

[`agent-claude`](../../bin/agent-claude) runs the whole of Claude Code in a
`nono` sandbox, with our own
[profile](../../dotfiles/nono/.config/nono/profiles/agent-claude.json). Claude's
own sandbox is turned off and it runs in auto mode.

[How agent-claude works](../agent-claude.md) describes what the sandbox allows.

## Consequences

- The profile, with the paths that `agent-claude` adds for each session, sets
  what Claude, its hooks and its plugins can reach. `nono why` on the profile
  alone doesn't report the added paths.
- A new host that the agent needs goes in the profile, and a new path goes in
  the profile or in `agent-claude`.
- It does not stop every risk. See the [limits](../agent-claude.md#limits).

## Rejected alternatives

- Claude's own sandbox: it covers the commands Claude runs, but not hooks or
  plugins. Plain `claude` still uses it, with auto mode off, as
  [DOT001](DOT001-merge-claude-settings.md) describes.
- The profile from the `nolabs-ai/claude` pack: it grants access to the
  keychain.
