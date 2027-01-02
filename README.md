# My dotfiles

Configure my computers.

## Getting started

First time, clone repository:

    git clone https://github.com/ianhomer/dotfiles ~/dotfiles

And install with

    ~/dotfiles/start

Update and run administrative actions with:

    dotme

### Set up commit signing

The install turns on commit signing, so commits fail until you set up your GPG
key. Put your secret key in `~/.gnupg`, then set it and run `dotme-gpg`:

    git config --global user.signingkey <key-id>
    dotme-gpg

On macOS, the install includes GnuPG. Elsewhere, install it first.

## Why

The configuration process in this repository provides me with my preferred way
of working for coding without distractions. This includes:

- **brew**: package manager
- **fish** and **zsh**: friendly interactive shells
- **git**: source control
- **wezterm**: terminal
- **[zed](https://zed.dev/)**: code editor
- **[opencode](https://opencode.ai/)**: AI coding agent, set to
  [ask before it acts](./docs/opencode.md)
- **FiraCode Nerd Font**: ligatures, powerline and more

MacOS with

- **[rectangle](https://rectangleapp.com/)**: window manager

I also use these, which I [install and set up by hand](./docs/manual-osx.md):

- **[alfred](https://www.alfredapp.com/)**: better hotkeys
- **[hiddenbar](https://github.com/dwarvesf/hidden)**: focused status bar

Other tools woven into these dotfiles include **fzf**, **java**, **node**, and
**python**.

## How

The dotfiles are all located in sub-folders in the `dotfiles/` folder for the
associated tools. Installation stows these in your home directory, i.e. original
backed up and dotfiles linked into place. Further installation and configuration
takes place with scripts in the `bin` directory. Look at `bin/dotme` to see what
actually happens.

Components are initialised separately, see `dotme -h` to get a list of each
part.

I configure some components on my system [manually](./docs/manual-osx.md) for
minor tweaks and enhancements.

[agent-claude](./docs/agent-claude.md) runs Claude Code sandboxed, as a GitHub
App. See [testing agent claude](./docs/agent-claude-testing.md) for what it can
reach.

To customise local `dotme` configuration, `vi ~/.config/dotme/.env` and edit a
properties to look like:

```properties
MY_NOTES=my-notes
```

## Thanks

A large number of dotfiles projects out there that have given me inspiration to
mention them all, although
[Awesome dotfiles](https://github.com/webpro/awesome-dotfiles) make a good
attempt to. Particular thanks to:

- [webpro](https://github.com/webpro/dotfiles)
- [Mathias](https://github.com/mathiasbynens/dotfiles)
- [Paul Irish](https://github.com/paulirish/dotfiles)
- [Managing dotfiles with stow](https://alexpearce.me/2016/02/managing-dotfiles-with-stow/)
- [egel](https://github.com/egel/dotfiles)
- [Ultimate vim configuration](https://github.com/amix/vimrc)
- [noctuid - keyboard-based workflows](https://github.com/noctuid/dotfiles)
