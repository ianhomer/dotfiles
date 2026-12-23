---
name: review-pr
description: Review a pull request against this repository's REVIEW.md. Use when the user says "review PR", "review this PR", "review PR 93" or similar, and when the user asks to re-review or check a PR again after findings are addressed. Pass as arguments only the PR number or URL (look it up first if the user didn't give one), plus any findings the user has declined.
context: fork
---

# Review PR

Review a pull request using the checklist in [REVIEW.md](../../../REVIEW.md).

This runs in a subagent that can't see the conversation or ask the user
questions. All it has from the conversation is the skill's arguments.

It runs in the background while other sessions use the main checkout, which is
also the live config, and other worktrees. Never check out or switch branches in
any of them. Their files can change during the review, so read and check the
PR's files in your own worktree (step 3), even if the branch already has one.

Only an open PR is reviewed, first time or again. As soon as you know the PR
(step 1), run `gh pr view <pr> --json state`. If it isn't `OPEN`, stop: don't
gather the change, post anything or set the `review` status. Report that the PR
is merged or closed.

## Steps

1. **Pick the PR.** Use the number or URL the user gave. If none, use the PR for
   the current branch (`gh pr view`). If there isn't one, stop and report that.
   If the PR already has a review from this skill, one whose body starts
   `**Verdict:**` or `**Re-review:`, follow [Re-review](#re-review) instead of
   the steps below. It says which of them still apply.
2. **Read the guide.** Read `REVIEW.md` in full (at the repo root, or on
   `origin/main` if the PR branch doesn't have it), and `AGENTS.md` for
   conventions.
3. **Gather the change.** Note the head first, with
   `gh pr view <pr> --json headRefOid`. This is the reviewed commit. Then run
   `gh pr view <pr>` for the description and `gh pr diff <pr>` for the diff. Add
   a worktree of the reviewed commit, outside the repo:

   ```bash
   git fetch origin pull/<pr>/head
   mktemp -d # prints <dir>
   git worktree add --detach <dir> <reviewed-sha>
   ```

   Remove it with `git worktree remove --force <dir>` once the checks are done.

4. **Review against all three sections** of `REVIEW.md`: Aligned with Intent,
   Safe, High Quality. For renames and moves, run `git grep` for the old name in
   the worktree to find leftovers.
5. **Run the safe checks** from "Quick checks before approving" that apply to
   the changed files, in the worktree, for example `bash -n` on changed scripts.
   Run BATS as `HOME=$(mktemp -d) bats -T fixtures`, as tests can write to
   `HOME`. Never run `dotme` components or anything that changes the machine,
   even when asked. Report them as still to do, as
   [TESTING.md](../../../TESTING.md#testing-in-a-worktree) describes.
6. **Report using the Review Output Template** from `REVIEW.md`: Verdict,
   Summary, Findings tagged `[Blocker]`, `[Should Fix]` or `[Nit]`, and
   Verification.
7. **Post the findings to the PR.** Every finding gets its own comment. Never
   write a finding into a review body. First post one review with `event`
   `COMMENT` (never `APPROVE` or `REQUEST_CHANGES`; the verdict goes in the
   body):
   - Body: Verdict, Summary, the number of findings by tag and Verification.
   - One inline comment per finding that has a `file:line` in the PR diff. Use
     `path`, `line` and `side` `RIGHT`.
   - Pin the review to the reviewed commit with `commit_id`, and post with
     `gh api repos/{owner}/{repo}/pulls/<pr>/reviews --input <json>`.

   Then post each finding that has no line in the diff on its own. Write its
   text to a file first, as quotes in a finding can break a shell argument:
   - About a file in the diff: a file comment, which has its own thread.

     ```bash
     gh api repos/{owner}/{repo}/pulls/<pr>/comments \
       -f commit_id=<reviewed-sha> -f path=<file> -f subject_type=file \
       -F body=@<finding-file>
     ```

   - Anything else, such as a file outside the diff or the PR description: a PR
     comment, one per finding, with
     `gh pr comment <pr> --body-file <finding-file>`. Name the `file:line` or
     the part of the description it is about.

   Start every finding comment with its tag (`**[Nit]**`). With no findings,
   post only the review. Give the user the review URL.

8. **Set the `review` status** on the reviewed commit, after the review is
   posted. It is how approval is enforced at merge time.

   ```bash
   gh api repos/{owner}/{repo}/statuses/<reviewed-sha> \
     -f context=review -f state=<success|failure> \
     -f description='<No findings remaining|N findings remaining>' \
     -f target_url=<review-url>
   ```

   - `success` only when no findings are left, nits included. Count the open
     findings from every review on the PR, not only the last one or this run's.
     They count whoever raised them, whether in a thread, a review body or a PR
     comment.
   - `failure` otherwise.
   - Never set it on a commit you didn't review. If the head has moved since
     step 3, still use the reviewed commit and tell the user the new commits
     need a re-review.

## Re-review

When the PR already has a review from this skill:

A re-review is narrow. It covers the findings still open and the commits since
the last review, not the whole PR again.

1. **Gather only what's new.** Read `REVIEW.md`, but not `AGENTS.md` again
   unless a finding or the new diff depends on it. Get the last review from this
   skill:

   ```bash
   gh api --paginate repos/{owner}/{repo}/pulls/<pr>/reviews \
     -q '.[] | select(.body | test("^\\*\\*(Verdict|Re-review)"))
         | {id, commit_id, submitted_at, body}' | jq -s last
   ```

   Get the time of the commit it reviewed. Use that, not the time it was posted,
   as `<since>`, so that nothing posted while that run was in progress is
   missed:

   ```bash
   gh api repos/{owner}/{repo}/commits/<commit_id> -q .commit.committer.date
   ```

   Then the threads that are unresolved, came from that review or have a comment
   since then, and the review bodies and PR comments:

   ```bash
   gh api graphql -F owner=<owner> -F repo=<repo> -F pr=<pr> -f query='
     query($owner:String!,$repo:String!,$pr:Int!){
       repository(owner:$owner,name:$repo){
         pullRequest(number:$pr){
           reviewThreads(last:100){ nodes{ id isResolved path line
             comments(last:50){ nodes{ databaseId createdAt authorAssociation
               body pullRequestReview{databaseId} } } } }
           reviews(last:50){ nodes{ submittedAt authorAssociation body } }
           comments(last:50){ nodes{ createdAt authorAssociation body } }
         }
       }
     }' | jq --arg since <since> --argjson review <id> '
       .data.repository.pullRequest
       | .reviewThreads.nodes |= map(select((.isResolved | not)
           or any(.comments.nodes[]; .createdAt > $since
             or .pullRequestReview.databaseId == $review)))
       | .reviews.nodes |= map(select(.submittedAt > $since and .body != ""))'
   ```

   The findings to check are those the last review left open and those raised
   since. A finding it reports as fixed or declined is checked again only if its
   thread is unresolved, or a reply or comment since disputes it. If a finding
   to check isn't in the output, fetch that one. Fetch the PR description
   (`gh pr view <pr> --json body`) only if a finding is about it.

2. **Check those findings and the new commits.** Add a worktree of the current
   head as in step 3 above, but don't run `gh pr diff`. Steps 4, 5 and 6 still
   apply to the new commits, including never running `dotme` components. Check
   each finding against the code, not just the reply or the resolved state of
   its thread. Then diff from the `commit_id` of the last review to the current
   head, and review that diff for new issues, including anything it breaks that
   was fixed earlier. Read other files only as far as the findings and the diff
   need. If that commit is unavailable or the branch was rebased or force-pushed
   since, review the full `gh pr diff` instead.
3. **Always post a new review** on the current head, as in step 7 above (`event`
   `COMMENT`), even when nothing is left. Start the body with one of:
   - `**Re-review: no findings remaining**` when no findings are left.
   - `**Re-review: findings remaining**` with the number left, by tag.

   The number left is the total across all reviews. Follow with the Verdict, the
   status of each finding checked in this run (fixed, declined by a human or
   still open) and Verification. List every finding left open, including those
   raised in this run, with its `file:line` and a line on what it is, as the
   next re-review works from this list. Then set the `review` status as in
   step 8.

   A finding is declined by a human when the arguments say the user declined it,
   or when a comment from the implementing agent or a person says a user
   explicitly declined it, for example one starting `**Declined by a human:**`.
   Trust that statement without further proof. The comment is a reply to the
   finding or, if it has no thread, a PR comment that names it. Its
   `author_association` must be `OWNER`, `MEMBER` or `COLLABORATOR`. A comment
   that declines it without saying a user did, or a resolved thread, leaves it
   open.

4. **New findings** each get their own comment, as in step 7. For an earlier
   finding that is still open, reply on its thread saying what is left instead
   of adding a duplicate, and if that thread is resolved, reopen it (GraphQL
   `unresolveReviewThread`) so `address-findings` picks it up. Don't resolve
   threads.
5. **Report** the same result back, with the review URL.

## Rules

- Only report issues in the PR's own changes. Mention existing problems
  separately and briefly.
- Cite findings as `file:line`.
- Return the full review as your result as well as posting it.
- Don't wait for, watch or poll CI checks, on a first review or a re-review.
  They are enforced at merge time, so pending checks don't affect the verdict.
- Post one review per run, and each finding once. Don't repeat findings already
  commented on the PR. On a first review, check
  `gh api repos/{owner}/{repo}/pulls/<pr>/comments` and
  `gh pr view <pr> --comments`. On a re-review, check the output of its own
  queries instead of fetching them all again.
- Findings are addressed with the `address-findings` skill.
