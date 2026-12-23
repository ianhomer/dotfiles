#!/usr/bin/env bash
# Syntax check and lint the shell and fish scripts of the repository in the
# current directory. Nothing is run. Used by CI and by review-pr.
set -eo pipefail

# Kinds of shellcheck error that existing scripts already have. Remove each code
# as its errors are fixed.
BASELINE=SC2045,SC2068,SC2071,SC2145,SC2157,SC2261

cd "$(git rev-parse --show-toplevel)"
sh=sh
command -v dash >/dev/null && sh=dash

failed=0
shell_files=()
fish_files=()
while IFS= read -r f; do
  [ -f "$f" ] && [ ! -L "$f" ] || continue
  case "$f" in
    *.fish) fish_files+=("$f") && continue ;;
  esac
  case "$(head -n 1 "$f" | LC_ALL=C tr -d '\0')" in
    '#!'*bash*) bash -n "$f" || failed=1 ;;
    '#!/bin/sh'* | '#!/usr/bin/env sh'*) "$sh" -n "$f" || failed=1 ;;
    *) continue ;;
  esac
  shell_files+=("$f")
done < <(git ls-files)
echo "Syntax checked ${#shell_files[@]} shell scripts"

if command -v fish >/dev/null; then
  for f in "${fish_files[@]}"; do
    fish -n "$f" || failed=1
  done
  echo "Syntax checked ${#fish_files[@]} fish scripts"
else
  echo "Not run: fish is not installed"
fi

if command -v shellcheck >/dev/null; then
  shellcheck -S error -e "$BASELINE" "${shell_files[@]}" || failed=1
  echo "Ran shellcheck"
else
  echo "Not run: shellcheck is not installed"
fi

if [ "$failed" -ne 0 ]; then
  echo "Script checks FAILED"
  exit 1
fi
echo "Script checks passed"
