#!/usr/bin/env bash
# Check, or with --write fix, the wrapping and formatting of Markdown files.
# Line width comes from .editorconfig, exclusions from .prettierignore.
set -e

case "${1:-}" in
  '') mode=--check ;;
  --write) mode=--write ;;
  *) echo "Usage: lint-md.sh [--write]" >&2 && exit 1 ;;
esac

# The checkout it is run in, which may not be the one holding this script
cd "$(git rev-parse --show-toplevel)"

# Agents and GUI clients may not have node on PATH, so fall back to nvm
if ! command -v node >/dev/null; then
  nvm_node=$(printf '%s\n' "$HOME"/.nvm/versions/node/*/bin/node | sort -V |
    tail -n 1)
  [ -x "$nvm_node" ] && PATH="$PATH:${nvm_node%/node}"
fi

# A new worktree has no test/node_modules, so use the main checkout's
prettier=test/node_modules/.bin/prettier
if [ ! -x "$prettier" ]; then
  main_checkout=$(git rev-parse --path-format=absolute --git-common-dir)
  prettier=${main_checkout%/.git}/test/node_modules/.bin/prettier
fi
if [ ! -x "$prettier" ]; then
  echo "Run: pnpm --dir test install --frozen-lockfile" >&2
  exit 1
fi

# Embedded formatting is off so that skill frontmatter stays on one line
git ls-files -z '*.md' |
  xargs -0 "$prettier" --prose-wrap always \
    --embedded-language-formatting off "$mode"
