---
id: DOT003
status: accepted
date: 2026-12-26
scope:
  - bin/agent-claude
  - config/claude/**
tags: [agents, skills, logging, sandbox]
---

# Log skill steps to a CSV file

## Context

We want to follow how far the skills have got, and later to check that they took
their steps in the right order. Several agents and scripts can run at once, and
the log must not depend on one agent harness.

## Decision

The skills, from [`stream`](https://github.com/ianhomer/stream), log to one
file, `steps.csv`, in the folder that `STREAM_LOG_DIR` names, by default
`~/.local/state/stream`. Here we only give sandboxed agents a folder they can
write to. The writer belongs in `stream`.

Each line is one event, with no header:

```text
time,repo,branch,pr,skill,step,status,note
```

- `time` is UTC in ISO 8601, with milliseconds.
- `step` is a stable name, not a step number, which shifts when a skill is
  edited.
- `skill` is empty when a script wrote the line.
- The writer replaces commas and line breaks in values, so nothing is quoted.
- New columns go on the end, so that old logs still read.

The writer is a command that any agent or shell can run, and reads no variables
of a particular harness. For each line it opens the file to append, takes an
exclusive `flock`, takes the time, writes the line with one `write` and closes
the file. Lines from parallel processes then stay whole and in time order.
Failing to log never fails a step.

Scripts log what they do. An agent logs a step itself only where no script runs.

## Consequences

- Two sessions on the same pull request show as one timeline.
- It is a record, not proof. An agent can leave out a line or write a false one.
- A sandboxed agent writes the file, so whatever shows it treats it as untrusted
  and strips terminal control characters.
- The lock is only reliable on a local disk.
- Each sandbox needs write access to the folder, and a sandboxed agent may use a
  different folder from your own shell.

## Rejected alternatives

- JSON lines: harder to read by eye, for fields that we don't need.
- Reading Claude Code's transcripts: needs no change to the skills, but only
  works for one harness, and infers steps from commands.
- A session column: the harness-neutral facts, repository, branch and pull
  request, are enough to group lines.
- Relying on append mode alone: lines are unlikely to mix, but nothing
  guarantees it.
