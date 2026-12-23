# Guardrails (`GUARDRAILS.md`)

Safety boundaries for this repository. They apply to every change, whether a
person or an agent makes it. [AGENTS.md](AGENTS.md) applies them when writing a
change and [REVIEW.md](REVIEW.md) when reviewing one.

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as defined in
[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and
[RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

---

## G1. Dependencies are pinned and listed in one place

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
  move a pin on their own (for example `update --latest` or `self-update`).
- The upstream diff or release notes SHOULD be reviewed before a pin is changed.

#### OS package manager exception

Homebrew, apt, pacman, apk and Termux `pkg` cannot reliably install an exact
version. Their packages MAY be unpinned, but MUST be listed by name in a
manifest, and third-party taps or repositories SHOULD NOT be added.

### Where dependencies are listed

- Dependency lists MUST live in the manifests below. Scripts MUST read from a
  manifest and MUST NOT name packages or versions inline.
- A new manifest SHOULD NOT be added if an existing one can hold the entry.
- A new or renamed manifest MUST be added to this table in the same change.

| Manifest                                                                             | Lists                       |
| ------------------------------------------------------------------------------------ | --------------------------- |
| [`config/brew/Brewfile`](config/brew/Brewfile)                                       | Homebrew formulae and casks |
| [`config/pacman/pkglist.txt`](config/pacman/pkglist.txt)                             | Arch packages               |
| [`config/node/global.txt`](config/node/global.txt)                                   | Global node packages        |
| [`config/python/requirements.txt`](config/python/requirements.txt)                   | Python packages             |
| [`dotfiles/fish/.config/fish/fish_plugins`](dotfiles/fish/.config/fish/fish_plugins) | Fish plugins                |
| [`test/package.json`](test/package.json)                                             | Test node packages          |
| [`test/pnpm-lock.yaml`](test/pnpm-lock.yaml)                                         | Test node lockfile          |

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
exception above covers unpinned installs, not upgrades):

| File               | Upgrades                             |
| ------------------ | ------------------------------------ |
| `bin/dotme`        | `brew upgrade` and `npm update -g`   |
| `bin/dotme-brew`   | `brew upgrade`                       |
| `bin/dotme-node`   | `pnpm self-update` and global update |
| `bin/dotme-pacman` | `pacman -Syu`                        |
| `bin/dotme-rust`   | `rustup -q update`, `cargo install`  |
| `bin/dotme-test`   | `pnpm update --latest` in `test/`    |

Files that load dependencies outside a manifest:

| File                                                       | Loads                                            | Pinned       |
| ---------------------------------------------------------- | ------------------------------------------------ | ------------ |
| `.github/workflows/test.yaml`                              | CI actions, `stow`, `ubuntu-latest` runner       | No (tags)    |
| `Dockerfile`                                               | `archlinux` image and packages                   | No           |
| `test/os/alpine-base/Dockerfile`                           | `alpine` image                                   | No           |
| `test/os/arch-base/Dockerfile`                             | `archlinux` image and packages                   | No           |
| `test/os/arch-base/explore.sh`                             | AUR `neovim-nightly-bin` clone                   | No           |
| `test/os/ubuntu/Dockerfile`                                | `ubuntu` image and packages                      | No           |
| `test/os/ubuntu/install.sh`                                | Packages, Neovim `stable` download, `vader.vim`  | No           |
| `docs/manual-osx.md`                                       | Manual `brew` installs and a `brew tap`          | No           |
| `TESTING.md`                                               | BATS tap and packages                            | No           |
| `bin/dotme-apk`                                            | Alpine packages                                  | OS exception |
| `bin/dotme-apt`                                            | Ubuntu packages                                  | OS exception |
| `bin/dotme-pkg`                                            | Termux packages                                  | OS exception |
| `bin/dotme-bash`                                           | Latest node through `nvm`                        | No           |
| `bin/dotme-brew`                                           | Homebrew installer from `HEAD`                   | No           |
| `bin/dotme-fisher`                                         | `fisher` bootstrap (repeats the SHA)             | Yes          |
| `bin/dotme-gem`                                            | Ruby toolchain, `neovim` gem                     | Ruby only    |
| `bin/dotme-lua`                                            | `magick` and `busted` rocks                      | No           |
| `bin/dotme-nnn`                                            | `nnn` clone and `git pull`                       | No           |
| `bin/dotme-node`                                           | `pnpm@latest`                                    | No           |
| `bin/dotme-pip`                                            | `poetry` through `pipx`                          | No           |
| `bin/dotme-rust`                                           | Rust toolchain, `stylua`                         | No           |
| `bin/dotme-rust-analyzer-nightly`                          | `rust-analyzer` nightly binary                   | No           |
| `bin/dotme-termux`                                         | Nerd font from `master`                          | No           |
| `bin/dotme-tmux`                                           | tmux plugins                                     | Yes          |
| `bin/mind-map`                                             | `npx markmap-lib`                                | No           |
| `dotfiles/vale/Library/Application Support/vale/.vale.ini` | Vale style packages, fetched by `bin/dotme-vale` | No           |

`test/package.json` also runs `pnpx prettier` in its `prettier` scripts, which
loads a version outside the lockfile.

`archive/` is not installed or run, so it is out of scope. Anything restored
from it MUST meet this guardrail.
