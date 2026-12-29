---
id: DOT003
status: accepted
date: 2026-12-29
scope:
  - bin/agent-claude
  - dotfiles/nono/**
tags: [claude, agents, docker, colima, sandbox, security]
---

# Give agents their own Docker VM

## Context

Local development needs Docker, for example to run the
[install test](../../TESTING.md#full), so an agent in `agent-claude` needs it
too. A container runs outside the
[sandbox](DOT002-isolate-agent-claude-with-nono.md), and can read and write
whatever is mounted in the virtual machine (VM) that Docker runs in. A Colima VM
has your home directory mounted unless you start it without mounts.

## Decision

Agents use a Colima VM kept for them, with no mounts. `agent-claude` points
`docker` at its socket, and the profile doesn't grant your own VM's. You start
it as [Docker](../agent-claude.md#docker) describes.

`agent-claude` doesn't check how the VM was started.

## Consequences

- The protection depends on `--mount none`. An agent VM started without it lets
  a container read your keys and change the profile, and nothing warns you.
- A container can still reach any network host, and images and containers stay
  in the VM between sessions. See the [limits](../agent-claude.md#limits).
- You run a second VM, with its own images.

## Rejected alternatives

- Your default VM: it has your home directory, so an agent could read your keys
  and change what runs outside the sandbox, and so get round the boundary.
- Refusing to start `agent-claude` when the agent VM has mounts: unnecessary
  friction for a low risk.
- Granting Docker only when asked, such as with a flag: with your default VM, an
  agent that has it could still get round the boundary.
