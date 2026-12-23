#!/usr/bin/env bash
# Everything review-pr needs to start a review, in one step: the PR data, a
# worktree of the reviewed commit, the diff, mechanical checks and the review
# guide.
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

# One request, so that the data, worktree and diff are all of the same commit
out=$(WITH_REFS=1 bash "$(dirname "$0")/pr-data.sh" "$pr" --new)
read -r state head base last <<<"${out%%$'\n'*}"
if [ "$state" != "OPEN" ]; then
  echo "PR $pr is $state, not OPEN. Nothing to review."
  exit 0
fi

echo "== PR data"
echo "${out#*$'\n'}"

git fetch -q origin "$base" main "pull/$pr/head"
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
  git diff "origin/$base...$head" >"$dir/pr.diff"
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

# The script from this checkout, not the PR's, as this one runs outside review.
# Only the shell check, as ESLint would run the PR's own config
root=$(cd "$(dirname "$0")" && pwd -P)/../../..
echo
echo "== Script checks"
(cd "$dir/wt" && bash "$root/test/scripts/lint.sh" shell 2>&1) |
  awk 'NR <= 40 { print } { last = $0 }
    END {
      if (NR > 41) print "... " NR - 41 " more lines cut"
      if (NR > 40) print last
    }' || true

echo
echo "== Lines naming a file the PR removes or renames"
git diff --name-status --diff-filter=DR "origin/$base...$head" |
  cut -f 2 |
  while IFS= read -r old; do
    name=${old##*/}
    terms=(-e "$name")
    # A dotme-<name> script is also run as "dotme <name>"
    case "$name" in dotme-*) terms+=(-e "dotme ${name#dotme-}") ;; esac
    git -C "$dir/wt" grep -nIF "${terms[@]}" -- . \
      ':!test/pnpm-lock.yaml' ':!dotfiles/dictionaries' |
      awk -v name="$name" 'NR <= 5 { print }
        END { if (NR > 5) print "... " NR - 5 " more lines name " name }' ||
      true
  done | cut -c 1-200 |
  awk 'NR <= 60 { print }
    END {
      if (!NR) print "none"
      if (NR > 60) print "... list cut: search for the other names with git grep"
    }'

echo
echo "== REVIEW.md on origin/main"
git show origin/main:REVIEW.md
