# Code Review Guide (`REVIEW.md`)

Checklist for reviewing any change to this dotfiles repository (pull request,
patch or commit). A change is ready to merge only when it is **aligned with
intent**, **safe** and **high quality**.

Context: these files are symlinked into `$HOME` with GNU Stow, and the scripts
in `bin/` change the machine they run on (installs, updates, removals). Review
with that in mind. See [AGENTS.md](AGENTS.md) for conventions and
[TESTING.md](TESTING.md) for how to verify.

Every change MUST meet [GUARDRAILS.md](GUARDRAILS.md). A breach is a
**[Blocker]**.

---

## 1. Aligned with Intent

Does the change solve the right problem without unnecessary extras?

- **Matches requirements:** The diff addresses the PR description or linked
  issue.
- **Minimal scope:** No unrelated refactors, formatting churn or unrequested
  tools mixed in. Housekeeping (upgrades, warning fixes) is separate from
  feature changes.
- **Completeness:**
  - A renamed or moved path is updated everywhere. Search the whole repo,
    including `bin/`, `dotfiles/`, `test/os/`, `docs/`, `config/`, `Dockerfile`
    and the man page `bin/man/man1/dotme.1`.
  - A new tool has its `dotfiles/<tool>/` Stow layout, a `bin/dotme-<tool>`
    script if it needs install steps, and a call from `bin/dotme`.
  - User-facing changes update `README.md`, `docs/` or the `dotme -h` help text.
- **Convention fit:**
  - Stow layout is `dotfiles/<tool>/.<path>/<to>/<config>`.
  - New scripts in `bin/` are executable, use `#!/usr/bin/env bash` (or `sh`),
    have help text, and use the logging functions in `bin/functions/log.sh`.
  - Fish and Zsh stay in step where a setting applies to both.

## 2. Safe

Could this change break a machine, leak data or take away something the user
relies on?

- **Security:**
  - No secrets, tokens or credentials committed (`.env`, keys, API tokens in
    configs or plists).
  - Variables are quoted in shell, and external input never reaches `eval`,
    `rm`, `sudo` or `curl | sh` unchecked.
  - `sudo` use is justified and limited.
  - Sandbox and permission profiles (for example `dotfiles/nono`) are not
    loosened without a reason in the PR.
- **Destructive actions:**
  - `rm`, `mv`, `defaults write`, `stow` conflicts and anything that overwrites
    files in `$HOME` are guarded and idempotent.
  - Re-running a `dotme-*` script on an already-configured machine is safe.
  - Check the target before deleting or overwriting.
- **Correctness & edge cases:**
  - Scripts handle a missing tool, a missing file or an unset variable.
  - `set -e` is used where appropriate, and failures are not silently swallowed.
  - Paths with spaces work.
  - Fresh-machine and already-installed cases both work.
- **Portability:**
  - macOS (Apple Silicon and Intel) is the primary target.
  - Linux (Ubuntu, Alpine, Arch) must not break: no macOS-only commands outside
    macOS-guarded code, and no GNU/BSD flag differences (`sed -i`, `date`,
    `readlink`).
- **Rollout & caching:**
  - `dotme` caches component runs (`should-run`, see [TESTING.md](TESTING.md)
    for clearing it with `should-run -a` or `dotme -F`). A change that needs
    existing machines to re-run says so, or invalidates the cache.
  - Moves of the install location, symlink targets or config paths include
    migration steps in the PR description.
- **Pinned versions & dependencies:**
  - Dependencies are pinned and listed as required by
    [GUARDRAILS.md](GUARDRAILS.md#g1-dependencies-are-pinned-and-listed-in-one-place).
    Its exclusions are not precedent.
  - Homebrew changes go in `config/brew/Brewfile`, with no hardcoded app
    versions in paths or names.
  - Existing ranges in `config/node/global.txt` are excluded until a follow-up
    PR, and new entries use an exact version. Don't update them with `--latest`.
  - In `test/`, held-back packages and overrides (`glob`, `typescript`) are
    respected.
  - New dependencies are justified and maintained.

## 3. High Quality

Is it easy to understand, verify and maintain?

- **Line length and formatting:** CI checks Markdown (see
  [TESTING.md](TESTING.md)). Don't raise findings about wrapping or formatting.
- **Readability:**
  - Names say what they do, and non-obvious decisions have a short "why"
    comment.
  - Follows the style of the surrounding file.
  - Neovim Lua, fish and shell stay consistent with existing patterns.
- **Maintainability:**
  - No duplicated logic that belongs in `bin/functions/`.
  - No hardcoded user-specific paths or machine names. Local overrides go in
    `~/.config/dotme/.env`.
  - No dead or commented-out config left behind. Old config goes to `archive/`
    only on purpose.
- **Testing:**
  - Changes to `bin/` scripts have a BATS test in `test/fixtures` where
    practical.
  - Tests are deterministic, and existing tests were not weakened to get green.
  - CI job `test` covers `test-scripts`, `test-dotme` and `lint-markdown`. It is
    enforced at merge time, so don't hold a review for it.
- **Verification of warnings:** For housekeeping, the original warning is gone
  when the command that raised it is re-run. Transitive deprecations are left
  alone unless the PR says otherwise.

---

## Quick checks before approving

```bash
bash -n bin/<changed-script>          # syntax check, changes nothing
shellcheck bin/<changed-script>       # if installed
cd test && bats -T fixtures           # BATS suite
git grep -n '<old-path-or-name>'      # leftovers after a rename
```

Also confirm:

- The branch is not `main` (the `.hooks/` pre-commit and pre-push hooks block
  it).
- The diff has no unintended files (`noice.log`, `tmp/`, scratch files).

## Review Output Template

- **Verdict:** `Approve` | `Approve with minor notes` | `Request changes`
- **Summary:** 1–2 sentences on what the change does and the overall assessment.
- **Findings:**
  - **[Blocker]** Must be fixed before merging (breaks a machine, loses user
    data, leaks a secret, wrong intent).
  - **[Should Fix]** Important quality, portability or edge-case concern.
  - **[Nit]** Optional polish. It still blocks the merge until it is fixed or a
    human explicitly declines it.
- **Verification:** Which checks were run (syntax, BATS, a
  `dotme-<component> -f` run on which OS) and which still need to be run.
