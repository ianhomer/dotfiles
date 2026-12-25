---
id: upkeep
status: active
date: 2026-12-25
tags: [update, maintenance, health]
---

# Keep a computer current and healthy

## Need

Once set up, a computer falls behind: the shared configuration moves on, tools
age, caches grow and settings drift. Keeping up should not take much thought.

## Requirements

- One command brings a computer up to date with the repository.
- Tools are brought to the versions the repository asks for, and unpinned ones
  are upgraded.
- Caches and packages that are no longer needed are cleared.
- Routine work is skipped when it was done recently or nothing has changed, so
  that the command stays quick enough to run often.
- You can force one part, or all of them, to run again.
- Common problems, such as wrong permissions, are found and put right, or
  reported with what to do next.
- A failure says which part failed.

## Out of scope

- Monitoring a computer while you are not using it.
- Upgrading the operating system.

## Success

You run `dotme` often, and rarely have to fix a computer by hand.
