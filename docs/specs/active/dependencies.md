---
id: dependencies
status: active
date: 2026-12-25
tags: [dependencies, packages, pinning, security]
---

# Install the same tools on each computer

## Need

The configuration relies on tools, plugins and toolchains. If each computer
picks its own, behaviour differs between them, and you can't tell what you are
running or where it came from.

## Requirements

- Everything to be installed is listed in the repository.
- Versions are pinned, so that an upgrade is a deliberate change that can be
  reviewed.
- Each computer on the same platform gets the same tools.
- A tool that is no longer listed can be found and removed.

[Guardrail G1](../../../GUARDRAILS.md#g1-dependencies-are-pinned-and-listed-in-one-place)
has the rules, and what is excluded from them for now.

## Out of scope

- The dependencies of your other projects.
- Exact versions where the package manager can't install them.

## Success

Two computers on the same platform, set up from the same commit, have the same
tools, at the same versions where pinned, apart from the exceptions and
exclusions in the guardrail.
