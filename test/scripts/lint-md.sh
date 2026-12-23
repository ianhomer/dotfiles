#!/usr/bin/env bash
# Check, or with --write fix, the wrapping and formatting of Markdown files.
# Line width comes from .editorconfig, exclusions from .prettierignore.
set -e

case "${1:-}" in
  '') mode=--check ;;
  --write) mode=--write ;;
  *) echo "Usage: lint-md.sh [--write]" >&2 && exit 1 ;;
esac

cd "$(dirname "$0")/../.."
prettier=${PRETTIER:-test/node_modules/.bin/prettier}
if [ ! -x "$prettier" ]; then
  echo "Run: pnpm --dir test install --frozen-lockfile" >&2
  exit 1
fi

# Embedded formatting is off so that skill frontmatter stays on one line
git ls-files -z '*.md' |
  xargs -0 "$prettier" --prose-wrap always \
    --embedded-language-formatting off "$mode"
