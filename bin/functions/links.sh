#!/usr/bin/env bash
# Links left over from the old ~/.dotfiles install location. Stow doesn't own
# them, so it reports them as conflicts.

# List the links in HOME for the files of a stow package that point into the old
# location and are broken. Anything else is left for stow to report.
function links::old() {
  local package=$1 file target
  while IFS= read -r file ; do
    target="${HOME}/${file#./}"
    [[ -L "$target" && ! -e "$target" ]] || continue
    case "$(readlink "$target")" in
      .dotfiles/dotfiles/* | */.dotfiles/dotfiles/*) echo "$target" ;;
    esac
  done < <(cd "$package" && find . -type f)
}

function links::remove_old() {
  local package=$1 target
  while IFS= read -r target ; do
    log::info "Removing old link $target"
    rm "$target"
  done < <(links::old "$package")
}
