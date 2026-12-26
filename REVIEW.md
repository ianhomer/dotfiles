# Code review guide (`REVIEW.md`)

What a review of this repository checks beyond what the `review-pr` skill in
[`stream`](https://github.com/ianhomer/stream) does by default.

These files are symlinked into `$HOME` with GNU Stow, and the scripts in `bin/`
change the machine they run on (installs, updates, removals). Review with that
in mind. See [AGENTS.md](AGENTS.md) for conventions and [TESTING.md](TESTING.md)
for how to verify.

Every change MUST meet [GUARDRAILS.md](GUARDRAILS.md).

## Safe

- Sandbox and permission profiles (for example `dotfiles/nono`) are not loosened
  without a reason in the PR.
- `rm`, `mv`, `defaults write`, `stow` conflicts and anything that overwrites
  files in `$HOME` are guarded and idempotent.
- Re-running a `dotme-*` script on an already-configured machine is safe, and it
  works on a fresh machine too.
- macOS (Apple Silicon and Intel) is the primary target. Linux (Ubuntu, Alpine,
  Arch) must not break: no macOS-only commands outside macOS-guarded code, and
  no GNU/BSD flag differences (`sed -i`, `date`, `readlink`).
- `dotme` caches component runs (`should-run`, cleared with `should-run -a` or
  `dotme -F`). A change that needs existing machines to re-run says so, or
  invalidates the cache.
- Moves of the install location, symlink targets or config paths include
  migration steps in the PR description.
- Homebrew changes go in `config/brew/Brewfile`, with no hardcoded app versions
  in paths or names.
- In `test/`, held-back packages and overrides (`glob`, `typescript`) are
  respected.

## High quality

- Formatting is checked by tools. Don't raise findings about it.
- Neovim Lua, fish and shell stay consistent with existing patterns.
- Shared logic belongs in `bin/functions/`.
- No hardcoded user-specific paths or machine names. Local overrides go in
  `~/.config/dotme/.env`.
- Changes to `bin/` scripts have a test in `test/fixtures` where practical.
- For housekeeping, the original warning is gone when the command that raised it
  is re-run. Transitive deprecations are left alone unless the PR says
  otherwise.
