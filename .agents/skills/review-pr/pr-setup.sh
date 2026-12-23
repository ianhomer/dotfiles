#!/usr/bin/env bash
# Everything review-pr needs to start a review, in one step: the PR data, a
# worktree of the reviewed commit, the diff and the review guide.
set -eo pipefail

# Larger diffs are only written to a file, so the output isn't cut off
MAX_DIFF_BYTES=15000

usage() {
  cat <<'USAGE'
Usage: pr-setup.sh <pr-number>

Prints the PR data, adds a worktree of the head commit and prints the diff and
REVIEW.md. The diff is what changed since the last review-pr review, or the
whole PR if there is none. Does nothing more if the PR isn't open.
USAGE
}

pr=$1
case "$pr" in
  -h | --help) usage && exit 0 ;;
  '' | *[!0-9]*) usage >&2 && exit 1 ;;
esac

state=$(gh pr view "$pr" --json state --jq .state)
if [ "$state" != "OPEN" ]; then
  echo "PR $pr is $state, not OPEN. Nothing to review."
  exit 0
fi

echo "== PR data"
bash "$(dirname "$0")/pr-data.sh" "$pr" --new

head=$(gh pr view "$pr" --json headRefOid --jq .headRefOid)
# The commit of the last review from this skill, matching pr-data.sh
last=$(gh api --paginate "repos/{owner}/{repo}/pulls/$pr/reviews" --jq '.[]
  | select(.author_association
      | . == "OWNER" or . == "MEMBER" or . == "COLLABORATOR")
  | select(.body | test("^\\*\\*(Verdict|Re-review)"))
  | .commit_id' | tail -n 1)

git fetch -q origin main "pull/$pr/head"
dir=$(mktemp -d)
git worktree add -q --detach "$dir/wt" "$head" >&2

# Only what is new since the last review, unless that commit is gone or the
# branch was rebased
if [ -n "$last" ] && git merge-base --is-ancestor "$last" "$head" 2>/dev/null
then
  since="since the last review ($last)"
  git diff "$last" "$head" >"$dir/pr.diff"
else
  since="of the whole PR"
  gh pr diff "$pr" >"$dir/pr.diff"
fi

echo
echo "== Reviewed commit: $head"
echo "== Worktree: $dir/wt"
echo "Remove it with: git worktree remove --force $dir/wt"
echo
echo "== Diff $since: $dir/pr.diff"
if [ "$(wc -c <"$dir/pr.diff")" -le "$MAX_DIFF_BYTES" ]; then
  cat "$dir/pr.diff"
else
  echo "Too big to print ($(wc -l <"$dir/pr.diff") lines). Read the file."
fi
echo
echo "== REVIEW.md on origin/main"
git show origin/main:REVIEW.md
