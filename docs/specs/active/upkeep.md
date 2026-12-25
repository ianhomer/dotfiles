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
- Tools are brought to the versions the repository asks for.
- Caches and packages that are no longer needed are cleared.
- Routine work is skipped when it was done recently or nothing has changed, so
  that the command stays quick enough to run often.
- You can force one part, or all of them, to run again.
- Common problems, such as wrong permissions, are found and put right, or
  reported with what to do next.
- A failure says which part failed.

## Upgrades

Tools need upgrading to stay safe, but an upgrade can also break a computer or
bring in something unwanted. So upgrading is a separate, controlled process:

- A normal `dotme` run installs what is missing and doesn't upgrade.
- You start an upgrade deliberately, at a set cadence.
- A security fix can be applied ahead of the cadence.
- Before upgrading, you can see what would change and review it.
- After upgrading, checks show that the computer still works.
- What was upgraded is recorded, and you know how to go back.
- A pinned version still changes only through a reviewed commit.

[Guardrail G1](../../../GUARDRAILS.md#g1-dependencies-are-pinned-and-listed-in-one-place)
has the matching rules.

## Out of scope

- Monitoring a computer while you are not using it.
- Upgrading the operating system.

## Success

You run `dotme` often, and rarely have to fix a computer by hand.

## TODO

None of these are built yet. Until they are, a normal `dotme` run still upgrades
tools.

- [ ] Stop `dotme-brew` upgrading, both with `brew upgrade` and through
      `brew bundle`, which upgrades listed packages unless told not to.
- [ ] Stop `dotme-node` updating global packages and `pnpm` itself. Then remove
      the `pnpm` self-update exception from the guardrail.
- [ ] Stop `dotme-pacman` and `dotme-apt` upgrading installed packages, without
      leaving Arch partly upgraded.
- [ ] Stop `dotme-vale` running `vale sync`, which can move the style packages,
      as they have no versions.
- [ ] Add a command that runs the upgrades, replacing `dotme update`.
- [ ] Choose the cadence, and have `dotme` say when an upgrade is overdue.
- [ ] Show the pending changes before upgrading.
- [ ] Check the computer after upgrading, record what changed and document how
      to go back.
