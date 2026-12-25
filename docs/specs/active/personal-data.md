---
id: personal-data
status: active
date: 2026-12-25
tags: [backup, sync, notes]
---

# Back up and sync your own files and notes

## Need

Configuration can be rebuilt from this repository, but notes and other files of
your own can't. They need to be kept safe, and to be on the computers where you
work.

## Requirements

- One command backs up your files, and reports what it did.
- Note repositories are backed up as you keep the computer up to date.
- Backups sent to a remote store are encrypted.
- You can restore from a backup on a new computer, and what you need to decrypt
  it is kept somewhere other than the computer it came from.
- Syncing doesn't silently lose a change made on either side.
- Where your files are, and who backups are encrypted for, can be set for each
  computer.
- None of your files or notes are stored in this repository.

## Out of scope

- Running the storage that backups and synced files are kept on.
- Backing up the whole computer.

## Success

If a computer is lost, you can get your notes and files back from a backup or
another computer.
