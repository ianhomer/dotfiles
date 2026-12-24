#!/usr/bin/env bash
# The one way to lint this repository. Run by hand, by the pre-commit hook, by
# CI and by review-pr (in ianhomer/stream), so add new checks here. It never
# runs what it checks.
set -eo pipefail

usage() {
  cat <<'USAGE'
Usage: lint.sh [--changed] [--fix] [shell] [format] [js]

Lint the files of the checkout it is run in. With no checks named, runs all.

  shell      syntax of shell, zsh and fish scripts, and shellcheck errors
  format     Prettier, for every file type it knows
  js         ESLint, for JavaScript and TypeScript

  --changed  only files that differ from main, committed or not
  --fix      fix what Prettier and ESLint can
USAGE
}

# Kinds of shellcheck error that existing scripts already have. Remove each code
# as its errors are fixed. SC2148 is a missing shebang, which sourced files
# don't have.
BASELINE=SC2045,SC2068,SC2071,SC2145,SC2157,SC2261,SC2148

# A change to one of these can affect files that didn't change
LINT_CONFIG='^(\.editorconfig|\.prettier.*|test/(eslint\.config\.mjs|package\.json|pnpm-lock\.yaml|scripts/lint\.sh))$'

changed='' fix='' checks=''
for arg in "$@"; do
  case "$arg" in
    --changed) changed=y ;;
    --fix) fix=y ;;
    shell | format | js) checks+=" $arg" ;;
    -h | --help) usage && exit 0 ;;
    *) usage >&2 && exit 2 ;;
  esac
done
checks=${checks:- shell format js}

# The checkout it is run in, which may not be the one holding this script
cd "$(git rev-parse --show-toplevel)"

failed=0

# CI has to run every check. Elsewhere, a missing tool is only reported.
have() {
  command -v "$1" >/dev/null && return
  echo "Not run: $1 is not installed"
  [ -z "$CI" ] || failed=1
  return 1
}

list_files() {
  local base names
  if [ -n "$changed" ]; then
    if base=$(git merge-base origin/main HEAD 2>/dev/null); then
      names=$(git diff --name-only "$base" --
        git ls-files --others --exclude-standard)
      if ! grep -qE "$LINT_CONFIG" <<<"$names"; then
        git diff --name-only -z --diff-filter=d "$base" --
        git ls-files -z --others --exclude-standard
        return
      fi
      echo "Lint config changed, so checking every file" >&2
    else
      echo "No origin/main to compare with, so checking every file" >&2
    fi
  fi
  git ls-files -z --cached --others --exclude-standard
}

# Through a file, as a failure inside <(...) would be ignored
list=$(mktemp)
trap 'rm -f "$list"' EXIT
list_files >"$list"
files=()
while IFS= read -r -d '' f; do
  if [ -f "$f" ] && [ ! -L "$f" ]; then files+=("$f"); fi
done <"$list"
if [ ${#files[@]} -eq 0 ]; then
  echo "Lint passed, nothing to check"
  exit 0
fi

check_shell() {
  local f first sh=sh
  local shell_files=() fish_files=() zsh_files=()
  command -v dash >/dev/null && sh=dash

  for f in "${files[@]}"; do
    case "$f" in
      *.fish) fish_files+=("$f") && continue ;;
    esac
    first=$(head -n 1 "$f" | LC_ALL=C tr -d '\0')
    # Sourced files have no shebang, so go by their name
    if [[ $first != '#!'* ]]; then
      case "${f##*/}" in
        *.zsh | .zshrc | .zshenv | .zprofile | .zlogin) first='#!zsh' ;;
        *.sh | *.bash | .bashrc | .bash_profile | .profile) first='#!bash' ;;
      esac
    fi
    case "$first" in
      '#!'*zsh*) zsh_files+=("$f") && continue ;;
      '#!'*bash*) bash -n "$f" || failed=1 ;;
      '#!/bin/sh'* | '#!/usr/bin/env sh'*) "$sh" -n "$f" || failed=1 ;;
      *) continue ;;
    esac
    shell_files+=("$f")
  done
  echo "Syntax checked ${#shell_files[@]} shell scripts"

  if [ ${#fish_files[@]} -gt 0 ] && have fish; then
    for f in "${fish_files[@]}"; do fish -n "$f" || failed=1; done
    echo "Syntax checked ${#fish_files[@]} fish scripts"
  fi
  if [ ${#zsh_files[@]} -gt 0 ] && have zsh; then
    for f in "${zsh_files[@]}"; do zsh -n "$f" || failed=1; done
    echo "Syntax checked ${#zsh_files[@]} zsh scripts"
  fi
  if [ ${#shell_files[@]} -gt 0 ] && have shellcheck; then
    shellcheck -S error -e "$BASELINE" "${shell_files[@]}" || failed=1
    echo "Ran shellcheck on ${#shell_files[@]} scripts"
  fi
}

# Agents and GUI clients may not have node on PATH, so fall back to the newest
# one that nvm has
find_node() {
  local newest
  command -v node >/dev/null && return
  newest=$(
    for f in "$HOME"/{.nvm,.local/share/nvm}/{versions/node/,}v*/bin/node; do
      [ ! -x "$f" ] || printf '%s\t%s\n' "$(basename "${f%/bin/node}")" "$f"
    done | sort -V | tail -n 1 | cut -f 2
  )
  [ -z "$newest" ] || PATH="$PATH:${newest%/node}"
}

# Run a tool from test/node_modules
node_tool() {
  local tool=test/node_modules/.bin/$1 main_checkout
  shift
  find_node
  if [ ! -x "$tool" ]; then
    # A new worktree has no packages. Prettier also works from the main checkout
    main_checkout=$(git rev-parse --path-format=absolute --git-common-dir)
    [ "${tool##*/}" != prettier ] || tool=${main_checkout%/.git}/$tool
  fi
  if [ ! -x "$tool" ]; then
    # Not "pnpm --dir test", which can miss the pnpm version pinned there
    echo "${tool##*/} not found. Run:"
    echo "  (cd test && pnpm install --frozen-lockfile)"
    return 1
  fi
  "$tool" "$@"
}

check_format() {
  node_tool prettier --ignore-unknown "$([ -n "$fix" ] && echo --write ||
    echo --check)" --log-level warn "${files[@]}" || failed=1
  echo "Ran Prettier"
}

check_js() {
  local f js_files=()
  for f in "${files[@]}"; do
    case "$f" in *.js | *.mjs | *.cjs | *.ts) js_files+=("$f") ;; esac
  done
  [ ${#js_files[@]} -gt 0 ] || return 0
  node_tool eslint --config test/eslint.config.mjs ${fix:+--fix} \
    "${js_files[@]}" || failed=1
  echo "Ran ESLint on ${#js_files[@]} files"
}

for check in $checks; do "check_$check"; done

if [ "$failed" -ne 0 ]; then
  echo "Lint FAILED"
  exit 1
fi
echo "Lint passed"
