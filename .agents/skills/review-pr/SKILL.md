---
name: review-pr
description: Review a pull request against this repository's REVIEW.md. Use when the user says "review PR", "review this PR", "review PR 93" or similar.
---

# Review PR

Review a pull request using the checklist in [REVIEW.md](../../../REVIEW.md).

## Steps

1. **Pick the PR.** Use the number or URL the user gave. If none, use the PR for
   the current branch (`gh pr view`). If there isn't one, ask.
2. **Read the guide.** Read `REVIEW.md` in full (at the repo root, or on
   `origin/main` if the PR branch doesn't have it), and `AGENTS.md` for
   conventions.
3. **Gather the change.** Run `gh pr view <pr>` for the description and
   `gh pr diff <pr>` for the diff. Don't check out the branch or switch
   branches unless needed to run a check, and tell the user if you do.
4. **Review against all three sections** of `REVIEW.md`: Aligned with Intent,
   Safe, High Quality. For renames and moves, run `git grep` for the old name
   on the PR branch to find leftovers.
5. **Run the safe checks** from "Quick checks before approving" that apply to
   the changed files, for example `bash -n` on changed scripts. Don't run
   `dotme` components or anything that changes the machine unless the user asks.
   Report anything not run as still to do.
6. **Report using the Review Output Template** from `REVIEW.md`: Verdict,
   Summary, Findings tagged `[Blocker]`, `[Should Fix]` or `[Nit]`, and
   Verification.
7. **Post the findings to the PR** as one review with `event` `COMMENT`
   (never `APPROVE` or `REQUEST_CHANGES`; the verdict goes in the body):
   - Body: Verdict, Summary and Verification.
   - One inline comment per finding that has a `file:line` in the PR diff,
     starting with its tag (`**[Nit]**`). Use `path`, `line` and `side`
     `RIGHT`, and pin the review to the PR head with `commit_id`.
   - A finding with no line in the diff goes in the body.
   - Post with `gh api repos/{owner}/{repo}/pulls/<pr>/reviews --input <json>`.
     Get the head from `gh pr view <pr> --json headRefOid`.
   - Post nothing if there are no findings, other than the body-only review.
   - Give the user the review URL.

## Rules

- Only report issues in the PR's own changes. Mention existing problems
  separately and briefly.
- Cite findings as `file:line`.
- Show the review in the conversation as well as posting it.
- Post once per review run. Don't repeat findings already commented on the PR
  (check `gh api repos/{owner}/{repo}/pulls/<pr>/comments`).
- Findings are addressed with the `address-findings` skill.
