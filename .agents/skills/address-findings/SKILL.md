---
name: address-findings
description: Address review findings on a pull request. Makes clear and obvious fixes, asks the human about unclear ones, commits and pushes changes, replies on each finding and resolves a thread only when it is resolved. Use when the user says "address findings", "address review comments", "fix the review comments" or similar.
---

# Address Findings

Work through the open review comments on a PR (for example those posted by the
`review-pr` skill). Follow [AGENTS.md](../../../AGENTS.md) and
[REVIEW.md](../../../REVIEW.md), and read [TESTING.md](../../../TESTING.md)
before verifying a change.

## Steps

1. **Pick the PR.** Use the number or URL the user gave. If none, use the PR
   from this conversation or for the current branch (`gh pr view`). If it isn't
   clear which, ask.
2. **Use the PR's worktree.** Get the branch with
   `gh pr view <pr> --json headRefName`, and follow
   [Worktrees](../implement-change/SKILL.md#worktrees).
   - Find the branch in `git worktree list`. If it has no worktree, add one:
     `git fetch origin`, then
     `git worktree add ~/.worktrees/dotfiles/<type>-<short-name> <branch>`.
   - Run `git pull --no-rebase` there, then make, verify and commit all changes
     there.
   - Never commit to or push `main`.
3. **Resolve any conflicts first**, before changing anything for a finding.
   Run `gh pr view <pr> --json mergeable,baseRefName`, again after a moment if
   `mergeable` is `UNKNOWN`. If it is `CONFLICTING`, in the worktree:
   - Run `git fetch origin`, then `git merge origin/<base>`. Don't rebase.
   - Resolve each conflict so that both sides' changes still do what they were
     for. If that isn't clear, run `git merge --abort` and ask the human.
   - Run the safe checks in step 6 on the merged files, commit the merge and
     `git push`. If the push is rejected by a hook, don't skip the hook. Stop
     and tell the user.
4. **Collect the open findings.** Get the review threads with GraphQL, which
   gives thread ids, resolved state and comment ids:

   ```bash
   gh api graphql -f query='
     query($owner:String!,$repo:String!,$pr:Int!){
       repository(owner:$owner,name:$repo){
         pullRequest(number:$pr){
           reviewThreads(first:100){
             nodes{ id isResolved isOutdated path line
               comments(first:20){ nodes{ databaseId author{login} body } } }
           }
         }
       }
     }' -F owner=<owner> -F repo=<repo> -F pr=<pr>
   ```

   Skip threads already resolved. Also read review bodies and PR comments
   (`gh pr view <pr> --comments`) for findings that have no thread.
5. **Triage each finding** into one of:
   - **Declined by a human:** the user, or a collaborator on the PR, has
     explicitly said not to make the change. A collaborator's comment has an
     `author_association` of `OWNER`, `MEMBER` or `COLLABORATOR`. Silence, "ok"
     to something else or your own disagreement is not a decline. If in doubt,
     ask.
   - **Clear:** the fix is specific and unambiguous, small and in the PR's own
     changes (a typo, a missing quote, a stale reference, a wording fix that the
     comment spells out, a link the comment names). Do it.
   - **Unclear:** more than one reasonable fix, a design or scope decision, a
     change outside the PR, a finding you disagree with, or one tagged
     `[Blocker]` whose fix isn't obvious. Don't guess. Ask the human with the
     finding, the options and a recommendation, and wait for the answer.
   - **No change needed:** the comment says so itself ("no change needed",
     "for awareness"), or it is already fixed. Reply and, if nothing is left to
     do, resolve.
6. **Make the clear changes.** Keep each one minimal. Don't touch anything the
   findings don't cover. Run the safe checks that apply (`bash -n`,
   `shellcheck`, `git grep` for leftovers, BATS per TESTING.md). Don't run
   `dotme` components or anything that changes the machine unless the user
   asks.
7. **Commit and push** if anything changed: one commit
   (or one per finding if they are unrelated) with a conventional message that
   names the findings addressed, then `git push`. If the push is rejected, merge
   the remote branch and push again. Never force-push.
8. **Reply on each finding** in its thread:

   ```bash
   gh api repos/{owner}/{repo}/pulls/<pr>/comments/<comment-id>/replies \
     -f body='Fixed in <short-sha>: <what changed>.'
   ```

   - Fixed: say what changed and the commit.
   - No change needed: say why.
   - Declined by a human: start the reply with `**Declined by a human:**`, then
     who declined it and their reason. Never use this marker otherwise. For a
     finding with no thread, put it in a PR comment that names the finding.
   - Waiting on the human: say what is being asked. Don't claim it is fixed.
   - Not done: say why.
9. **Resolve a thread if and only if it is resolved**, meaning the fix is
   pushed, the comment needs no change (as in step 5) or a human explicitly
   declined it. Leave it open when the fix is unpushed, partial, not verified,
   disputed or waiting on an answer. Never resolve a finding that you decided
   not to fix and no human declined.

   ```bash
   gh api graphql -f query='mutation($id:ID!){
     resolveReviewThread(input:{threadId:$id}){thread{isResolved}}}' -f id=<thread-id>
   ```

   Don't resolve threads started by someone else's finding that you only
   partly addressed, and never resolve to make the list look finished.
10. **Report** in the conversation: what was fixed (with commit), what was
    replied to, what was resolved, and what is open and why, with the questions
    for the human.

## Rules

- Only act on findings in the PR's own changes. Mention anything outside them
  briefly instead.
- Don't approve, request changes, merge or dismiss reviews.
- Never set the `review` commit status. Only `review-pr` does. New commits don't
  have it, so after a push tell the user the PR needs a re-review.
- Don't edit or delete anyone's comments. Reply instead.
- Reply once per finding per run. Check the thread for an existing reply from
  this run before posting.
- If a fix changes behavior beyond what the comment asked for, treat the
  finding as unclear.
- Report anything not verified as still to do.
