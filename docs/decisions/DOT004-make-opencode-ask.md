---
id: DOT004
status: accepted
date: 2027-01-02
scope:
  - bin/dotme-opencode
  - config/opencode/**
tags: [opencode, agents, permissions, safety]
---

# Make opencode ask before it acts

## Context

opencode runs commands and edits files, outside the project too, without asking.
The [safe-agents spec](../specs/active/safe-agents.md) wants an agent to be safe
by default.

## Decision

[`dotme-opencode`](../../bin/dotme-opencode) merges rules into the global config
that ask for everything but reading and searching in the project. It merges
rather than stows for the reasons in [DOT001](DOT001-merge-claude-settings.md),
as opencode writes to that file too.

Rules for every agent come after opencode's own for each one, so the read-only
agents' denials are repeated.

## Consequences

- opencode asks often.
- It isn't a sandbox, and has [limits](../opencode.md#limits).
- A new release can change the built-in agents, and then the repeated rules need
  checking.

## Rejected alternatives

- Ask only for `shell` and `edit`: MCP and other tools would still run without
  asking.
- A sandbox: more than was wanted for now.
