---
id: safe-agents
status: active
date: 2026-12-25
tags: [claude, agents, sandbox, security]
---

# Use coding agents safely

## Need

Coding agents run commands on your computer. We want their help without putting
keys, data or the `main` branch at risk.

## Requirements

- An agent is safe by default, without you having to remember a flag.
- An agent that works by itself runs inside a boundary that it can't relax.
- It reaches only the files and network hosts that its work needs.
- It can use local Docker, as development needs it. That is part of the
  boundary: Docker runs in a virtual machine kept for agents, which has none of
  your files. Its containers can reach any network host, services on your
  computer included.
- What it does on GitHub can be told apart from what you do.
- Nothing it writes merges without your approval.
- The limits of the protection are written down.

For that virtual machine only, the requirements above also allow three things.
Its containers can open ports on your computer, which others on your network may
reach. Keeping your files out of it relies on you starting it with none mounted,
which `agent-claude` doesn't check. Its sessions, in every repository, share
what is in it, so one can read images built from another's files, change what a
later one uses, or leave a container that comes back when the virtual machine
starts again.

[How agent-claude works](../../agent-claude.md) describes what there is now.
[DOT001](../../decisions/DOT001-merge-claude-settings.md),
[DOT002](../../decisions/DOT002-isolate-agent-claude-with-nono.md) and
[DOT003](../../decisions/DOT003-give-agents-their-own-docker-vm.md) record why.

## Out of scope

- Protecting against someone who already controls your computer.
- Judging the quality of what an agent writes, which review does.

## Success

You can leave an agent to work, and the worst it can do is within the documented
limits.
