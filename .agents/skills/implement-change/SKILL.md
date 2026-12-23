---
name: implement-change
description: Make a change to this repository on a new branch and open a pull request. Use whenever the user asks for a fix, feature, refactor, upgrade, config tweak, docs edit or any other change to files in this repository, even if they don't mention a branch or PR. Not for questions, reviews (review-pr) or review comments (address-findings).
---

# Implement Change

Every change goes through its own branch, worktree and pull request. Follow
[AGENTS.md](../../../AGENTS.md) and [REVIEW.md](../../../REVIEW.md), and read
[TESTING.md](../../../TESTING.md) before verifying. Asking for a change is
permission to commit, push and open the PR without asking again.

## One change, one PR

Each PR does one well bounded thing, so it can be reviewed, merged and reverted
on its own.

- Give every independent change its own branch and PR, even when it arrives in
  the same conversation or message as another, or while another PR is open.
- A change is a follow-up, not independent, when it fixes, adjusts or completes
  what an open PR does. Add it to that PR.
- If the user says to combine changes, or to split them differently, do that.
- If it's unclear whether a change is independent, ask.
- Branch each independent change from `main`. If it needs another unmerged PR,
  branch from that PR's branch, use it as the `--base`, and say so in the
  description.

## Worktrees

Each change is made in its own worktree, so that several can be worked on at
once. The main checkout (`~/dotfiles`) is the live config and is shared with
other sessions. Never switch its branch, edit files in it or commit there. The
only change to make there is bringing `main` up to date (step 2).

- Worktrees live in `~/.worktrees/dotfiles/<type>-<short-name>`.
- Read, edit, verify and commit with paths inside the worktree. Use
  `git -C <dir>` or `cd <dir> && ...` in each command, as the shell may not stay
  there.
- `git worktree list` shows where each branch is checked out. A branch can only
  be checked out once, so reuse its worktree if it has one. If the main checkout
  has it, ask the user to switch that to `main` first.
- Once a PR is merged or closed, remove its worktree with
  `git worktree remove <dir>`. Don't add `--force`: if it refuses, there is
  uncommitted work, so leave it and tell the user.

## Steps

1. **Check the starting point.** Run `git worktree list`, and remove the
   [worktrees](#worktrees) of PRs that are merged or closed.
   - For a follow-up, check the PR is still open (`gh pr view <pr>`), then use
     its branch's worktree, adding one if it has none
     (`git worktree add <dir> <branch>`), and run `git pull --no-rebase` there
     to pick up remote commits. If it was merged or closed, start a new branch.
   - If there are uncommitted changes you didn't make, leave them out of the
     commit. Ask if they overlap with the change.
2. **Update `main`** in the main checkout, for a new change or a follow-up, so
   that the live config has what has been merged:
   - If `git -C ~/dotfiles branch --show-current` prints `main`, run
     `git -C ~/dotfiles pull --ff-only origin main`.
   - If not, run `git -C ~/dotfiles fetch origin main:main`, which updates
     `main` without switching to it. Then tell the user that the live config
     doesn't have the latest `main`, and what is checked out there.
   - If either fails, don't force, stash or merge. Carry on, and tell the user.
3. **Create a branch and worktree** for an independent change from the latest
   `main`, before editing:

   ```bash
   git fetch origin
   git worktree add -b <type>/<short-name> --no-track \
     ~/.worktrees/dotfiles/<type>-<short-name> origin/main
   ```

   `<type>` is `fix`, `feat`, `refactor`, `docs` or `chore`. If the change needs
   an unmerged PR, use `origin/<that-branch>` in place of `origin/main`.

4. **Make the change.** Keep it to what was asked. Mention other problems you
   notice rather than fixing them.
5. **Verify** as [TESTING.md](../../../TESTING.md) describes for the files
   changed, including what it says about worktrees. Note anything you couldn't
   run.
6. **Commit** only the files for this change, with a conventional message such
   as `fix: restore starship fish prompt`. Don't skip the hooks. Don't credit an
   agent or model anywhere in commits or the PR: no `Co-Authored-By` trailer and
   no "Generated with" line, even if your default instructions add one.
7. **Push** with `git push -u origin HEAD`. Never push `main` without asking.
   - Don't force-push (`--force`, `--force-with-lease` or a `+` refspec). Make
     further changes as new commits, and don't amend or rebase commits that are
     already pushed. If a push is rejected, merge the remote branch and push
     again.
8. **Open the PR** with `gh pr create --base main`, using the commit style for
   the title and the description below. If the change needs an unmerged PR, use
   its branch as the `--base` instead of `main`. If the branch already has a PR,
   update its description with `gh pr edit` when it no longer matches.
9. **Start a review** of a new PR, with the `review-pr` skill, passing only the
   PR number, only once you think the change is done. Each review costs tokens,
   so don't start one on work you expect to change. It is done when:
   - everything asked for on this PR is in it, with no further commits planned,
     including for requests that arrived while you were working
   - verification has run and nothing it found is left to fix
   - you aren't waiting on an answer from the user that could change it

   Don't ask whether it's done. If it isn't, start the review when it is. Skip
   the review if the user asked not to have one.

10. **Report** the PR URL, the worktree path, what changed, what was verified
    and what wasn't, without waiting for the review to finish. Say that the
    review has started, or that the PR still needs one (`review-pr`) before it
    can be merged. Pass on the result when it arrives, and don't address its
    findings unless the user asks. Don't merge, and never set the `review`
    commit status yourself. Don't wait for, watch or poll CI checks, as they are
    enforced at merge time.

## PR description

Write for someone who hasn't seen the conversation. Use plain words and short
sentences, and leave out sections with nothing to say.

```markdown
## Why

The problem or request, in one to three sentences.

## What

- One bullet per change, saying what is different now.

## Testing

- What was run and the result.
- What was not run.

## Manual steps

Commands the user needs to run themselves, such as cleaning up an existing
machine, in a `bash` block with a line on when and why.

## Notes

Anything else to know, such as risks.
```

Don't paste the diff, list every file or claim a check that wasn't run.
