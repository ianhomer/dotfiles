# Guardrails (`GUARDRAILS.md`)

Safety boundaries for this repository. They apply to every change, whether a
person or an agent makes it. [AGENTS.md](AGENTS.md) applies them when writing a
change and [REVIEW.md](REVIEW.md) when reviewing one.

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as defined in
[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and
[RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

---

## G1. Stay within the intent

**Purpose:** configure the owner's computers with their preferred way of
working, for coding without distractions.

**Scope:** dotfiles for the tools used, the scripts that install and manage
them, and personal utilities for working on those computers, such as backing up
and syncing files and running coding agents safely.

- A change MUST NOT take this repository beyond that purpose and scope.
- An agent MUST NOT go beyond what the user has approved, whether in setting
  guardrails, the scope of the repository or a change to it.
- A renamed or moved path MUST be updated everywhere, including `bin/`,
  `dotfiles/`, `test/os/`, `docs/`, `config/`, `Dockerfile` and the user guide
  `bin/dotme.md`.
- Housekeeping (upgrades, warning fixes) SHOULD be separate from feature
  changes.
- A new tool SHOULD have its `dotfiles/<tool>/.<path>/<to>/<config>` Stow
  layout, a `bin/dotme-<tool>` script if it needs install steps, and a call from
  `bin/dotme`.
- User-facing changes SHOULD update `README.md`, `docs/` or the `dotme -h` help
  text.
- New scripts in `bin/` SHOULD be executable, use `#!/usr/bin/env bash` (or
  `sh`), have help text, and use the logging functions in
  `bin/functions/log.sh`.
- Fish and Zsh SHOULD stay in step where a setting applies to both.

## G2. Dependencies are pinned and listed in one place

A **dependency** is anything fetched from outside this repository to be
installed or run: packages, plugins, toolchains, installer scripts, downloaded
binaries and fonts, git clones, container images and CI actions.

### Pinning

- Every dependency MUST be pinned to an immutable or exact version:

  | Source                      | Pin                                            |
  | --------------------------- | ---------------------------------------------- |
  | Git repository, script, URL | Full commit SHA                                |
  | Downloaded binary or font   | Release version and checksum                   |
  | Container image             | Digest (`image@sha256:...`)                    |
  | CI action                   | Full commit SHA                                |
  | Language packages           | Exact version, or a committed lockfile         |
  | Toolchains                  | Exact version                                  |
  | OS package managers         | See [exception](#os-package-manager-exception) |

- Branches, `HEAD`, `latest`, `stable`, `nightly`, version ranges and tags that
  can be moved MUST NOT be used as pins.
- A lockfile MUST be committed where the package manager supports one, and
  installs SHOULD refuse to change it (for example `--frozen-lockfile`).
- Upgrades MUST be a deliberate change to the pin in a commit. Scripts MUST NOT
  move a pin on their own (for example `update --latest` or `self-update`),
  except as in the [`pnpm` exception](#pnpm-self-update-exception).
- The upstream diff or release notes SHOULD be reviewed before a pin is changed.

#### OS package manager exception

Homebrew, apt, pacman and apk cannot reliably install an exact version. Their
packages MAY be unpinned, but MUST be listed by name in a manifest, and
third-party taps or repositories SHOULD NOT be added. Upgrading them MUST be a
deliberate step, in the
[controlled upgrade process](docs/specs/active/upkeep.md#upgrades), and not part
of a normal `dotme` run.

#### `pnpm` self-update exception

`bin/dotme-node` MAY run `pnpm self-update`, which moves the global `pnpm` past
the version pinned in [`test/package.json`](test/package.json).

### Where dependencies are listed

- Dependency lists MUST live in the manifests below. Scripts MUST read from a
  manifest and MUST NOT name packages or versions inline.
- A new manifest SHOULD NOT be added if an existing one can hold the entry.
- A new or renamed manifest MUST be added to this table in the same change.

| Manifest                                                                             | Lists                          |
| ------------------------------------------------------------------------------------ | ------------------------------ |
| [`config/brew/Brewfile`](config/brew/Brewfile)                                       | Homebrew formulae and casks    |
| [`config/apt/lint.txt`](config/apt/lint.txt)                                         | Ubuntu packages for lint in CI |
| [`config/pacman/pkglist.txt`](config/pacman/pkglist.txt)                             | Arch packages                  |
| [`config/node/global.txt`](config/node/global.txt)                                   | Global node packages           |
| [`config/nono/packs.txt`](config/nono/packs.txt)                                     | nono packs                     |
| [`dotfiles/node/.node-version`](dotfiles/node/.node-version)                         | Node.js version                |
| [`config/python/requirements.txt`](config/python/requirements.txt)                   | Python packages                |
| [`dotfiles/fish/.config/fish/fish_plugins`](dotfiles/fish/.config/fish/fish_plugins) | Fish plugins                   |
| [`test/package.json`](test/package.json)                                             | Test node packages             |
| [`test/pnpm-lock.yaml`](test/pnpm-lock.yaml)                                         | Test node lockfile             |

### Exclusions

The cases listed here are excluded from this guardrail until they are fixed in
follow-up PRs. They predate it. Anything not listed is not excluded.

- A change MUST NOT add an exclusion or widen one.
- A change that touches an excluded dependency SHOULD fix it.
- A change that fixes an exclusion MUST remove it from this list.

Manifests:

| File                             | Excluded                                                                                      |
| -------------------------------- | --------------------------------------------------------------------------------------------- |
| `config/node/global.txt`         | Existing version ranges and no lockfile. New entries MUST use an exact version                |
| `config/python/requirements.txt` | Minimum versions and no lockfile. Nothing installs from it, as `bin/dotme-pip` only echoes it |
| `test/package.json`              | Ranges, including on new entries. The committed lockfile holds the exact versions             |

Upgrades that move versions without a commit, including of OS packages (the
[OS package manager exception](#os-package-manager-exception) covers unpinned
installs, not upgrades). This is a known gap until the
[upgrade TODOs](docs/specs/active/upkeep.md#todo) are done:

| File               | Upgrades                           |
| ------------------ | ---------------------------------- |
| `bin/dotme`        | `brew upgrade` and `npm update -g` |
| `bin/dotme-apt`    | `apt install`                      |
| `bin/dotme-brew`   | `brew upgrade` and `brew bundle`   |
| `bin/dotme-node`   | Global update                      |
| `bin/dotme-pacman` | `pacman -Syu`                      |

Files that load dependencies outside a manifest:

| File                             | Loads                                           | Pinned       |
| -------------------------------- | ----------------------------------------------- | ------------ |
| `.github/workflows/build.yaml`   | `stow`, `ubuntu-latest` runner                  | No           |
| `Dockerfile`                     | `archlinux` image and packages                  | No           |
| `test/os/alpine-base/Dockerfile` | `alpine` image                                  | No           |
| `test/os/arch-base/Dockerfile`   | `archlinux` image and packages                  | No           |
| `test/os/arch-base/explore.sh`   | AUR `neovim-nightly-bin` clone                  | No           |
| `test/os/ubuntu/Dockerfile`      | `ubuntu` image and packages                     | No           |
| `test/os/ubuntu/install.sh`      | Packages, Neovim `stable` download, `vader.vim` | No           |
| `docs/manual-osx.md`             | Manual `brew` installs and a `brew tap`         | No           |
| `bin/dotme-apk`                  | Alpine packages                                 | OS exception |
| `bin/dotme-apt`                  | Ubuntu packages                                 | OS exception |
| `bin/dotme-brew`                 | Homebrew installer from `HEAD`                  | No           |
| `bin/dotme-fisher`               | `fisher` bootstrap (repeats the SHA)            | Yes          |
| `bin/dotme-pip`                  | `poetry` through `pipx`                         | No           |
