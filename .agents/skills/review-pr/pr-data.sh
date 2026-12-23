#!/usr/bin/env bash
# Print what an agent needs to know about a PR, as compact JSON in one request.
# GitHub's REST output is mostly user objects and URLs, which cost tokens.
set -e

usage() {
  cat <<'USAGE'
Usage: pr-data.sh <pr-number> [--new]

  --new  If the PR has a review from review-pr, print only what a re-review
         needs: unresolved threads, threads from or commented on since that
         review, and later review bodies. PR comments are all printed.

With WITH_REFS=1 in the environment, the JSON follows a first line of
"<state> <head> <base> <commit of the last review, if any>".
USAGE
}

pr=$1
case "$pr" in
  -h | --help) usage && exit 0 ;;
  '' | *[!0-9]*) usage >&2 && exit 1 ;;
esac
case "${2:-}" in
  '') only_new=0 ;;
  --new) only_new=1 ;;
  *) usage >&2 && exit 1 ;;
esac

# shellcheck disable=SC2016 # GraphQL variables, not shell
query='
query($owner:String!,$repo:String!,$pr:Int!){
  repository(owner:$owner,name:$repo){
    pullRequest(number:$pr){
      state headRefOid headRefName baseRefName title body
      files(first:100){ pageInfo{hasNextPage} nodes{ path } }
      reviews(last:100){ pageInfo{hasPreviousPage} nodes{
        databaseId submittedAt authorAssociation author{login}
        commit{oid committedDate} body } }
      reviewThreads(first:100){ pageInfo{hasNextPage} nodes{
        id isResolved isOutdated path line
        comments(first:50){ pageInfo{hasNextPage} nodes{
          databaseId createdAt authorAssociation author{login}
          pullRequestReview{databaseId} body } } } }
      comments(last:100){ pageInfo{hasPreviousPage} nodes{
        createdAt authorAssociation author{login} body } }
    }
  }
}'

# shellcheck disable=SC2016 # jq variables, not shell
filter='
def entry: {createdAt, author_association: .authorAssociation, author: .author.login, body};
.data.repository.pullRequest
| if ([.. | objects | .pageInfo? // empty | .hasNextPage, .hasPreviousPage]
      | any)
  then error("too much to fetch in one page, use gh api --paginate")
  else . end
| ([.reviews.nodes[]
    | select(.authorAssociation
        | . == "OWNER" or . == "MEMBER" or . == "COLLABORATOR")
    | select(.body | test("^\\*\\*(Verdict|Re-review)"))] | last) as $last
| (env.ONLY_NEW == "1" and $last != null) as $new
# The reviewed commit, not the post time, so that nothing said while that run
# was in progress is missed.
| $last.commit.committedDate as $since
| (if env.WITH_REFS == "1" then
    [.state, .headRefOid, .baseRefName, $last.commit.oid // ""] | join(" ")
  else empty end),
  {
    state, head: .headRefOid, branch: .headRefName, base: .baseRefName,
    title, body, files: [.files.nodes[].path],
    lastReview: (if $last == null then null else
      $last | {id: .databaseId, commit: .commit.oid, submittedAt}
        + (if $new then {body} else {} end) end),
    reviews: [.reviews.nodes[]
      | select(.body != "")
      | select(($new | not)
          or (.submittedAt > $since and .databaseId != $last.databaseId))
      | {submittedAt, author_association: .authorAssociation, author: .author.login,
         commit: .commit.oid, body}],
    threads: [.reviewThreads.nodes[]
      | select(($new | not) or (.isResolved | not)
          or any(.comments.nodes[];
            .createdAt > $since
            or .pullRequestReview.databaseId == $last.databaseId))
      | {id, isResolved, isOutdated, path, line,
         comments: [.comments.nodes[] | {id: .databaseId} + entry]}],
    comments: [.comments.nodes[] | entry]
  }
'

ONLY_NEW=$only_new gh api graphql -F owner='{owner}' -F repo='{repo}' \
  -F pr="$pr" -f query="$query" --jq "$filter"
