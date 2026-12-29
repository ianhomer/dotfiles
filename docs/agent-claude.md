# agent-claude

[`agent-claude`](../bin/agent-claude) runs Claude Code so that it can work by
itself, while nothing it writes merges without your approval. It runs:

- in a `nono` sandbox
- on its own clone of your repository
- as a GitHub App on GitHub, not as you

```mermaid
flowchart LR
  subgraph outside["Your machine, outside the sandbox"]
    key["GitHub App private key"]
    login["Your Claude login"]
    gpg["gpg-agent"]
    script["agent-claude"]
  end
  subgraph sandbox["nono sandbox"]
    claude["Claude Code"]
    clone["Its own clone and worktrees"]
  end
  subgraph github["GitHub"]
    pr["Pull request"]
    main["main"]
  end
  key -->|"token, 1 hour"| script
  login -->|"access token"| script
  script -->|"both tokens"| claude
  claude --> clone
  clone -->|"signed by"| gpg
  clone -->|"push as the app"| pr
  pr -->|"checks and your approval"| main
```

## Set up

1. Install `nono` and the other packages with `dotme-brew -f`.
2. Register the GitHub App, set up `stream-agent` and protect your branch, as
   [GitHub App](https://github.com/ianhomer/stream/blob/main/docs/github-app.md)
   in `stream` describes.
3. Log in to Claude by running `claude`, then `/login`.
4. Set up
   [commit signing](https://docs.github.com/en/authentication/managing-commit-signature-verification/signing-commits)
   with a GPG key, and turn on `commit.gpgsign`.

## Run it

From your own checkout of a repository:

```bash
agent-claude
```

Any arguments go to `claude`. It stops before starting if the GitHub App or your
Claude login isn't ready.

When Claude exits, it lists the repository and the directories that the session
used, described in [A separate file space](#a-separate-file-space).

To restart an earlier session, run this from a checkout of the same repository:

```bash
agent-claude --resume
```

It lists the sessions to pick from. Add a session ID to go straight to one, or
use `--continue` for the latest. When Claude exits, it suggests
`claude --resume`, but plain `claude` can't see the agent's sessions, so use
`agent-claude`.

## The GitHub App

The agent is a separate actor on GitHub, so that GitHub can tell its work from
your approval. `stream-agent`, from the `stream` repository, holds the app's
private key in `~/.config/stream-agent` and swaps it for an installation token,
which lasts an hour.

The key stays outside the sandbox. For each session, `agent-claude`:

1. writes a token to a new `~/agent/.session.*` directory, which the sandbox can
   only read
2. refreshes it from outside, checking every minute
3. gives the sandbox a `gh` and a `git` credential helper that read it
4. rewrites SSH GitHub URLs to HTTPS, so that `git` pushes as the app
5. deletes the directory when Claude exits

The app can push branches, open and review pull requests, set commit statuses
and read CI results. Don't give it the Administration permission, which could
change the branch rules, or Workflows, which could change what CI runs with your
secrets.

A token covers every repository the app is installed on, not only the one you
started in. Install it only where you want the agent to work.

## Your Claude login

The sandbox has no keychain, so `agent-claude` reads your login outside it, from
the macOS keychain or `~/.claude/.credentials.json`. It passes in only the
access token, as `CLAUDE_CODE_OAUTH_TOKEN`. The refresh token stays outside.

The access token expires within hours and isn't renewed in a running session.
When it stops working, start `agent-claude` again.

## A separate file space

The agent never works in your checkout. For `owner/repo` it uses:

| Path                                | Holds                                |
| ----------------------------------- | ------------------------------------ |
| `~/agent/<owner>_<repo>-agent`      | Its clone                            |
| `~/.worktrees/<owner>_<repo>-agent` | A worktree for each change           |
| `~/agent/.claude`                   | Its Claude settings, history, memory |
| `~/agent/.gh`                       | Its `gh` configuration               |
| `~/agent/local`                     | Tools it installs                    |
| `~/agent/tmp`                       | Temporary files                      |

The last four are kept between sessions and shared by every repository, so what
the agent writes there can affect later sessions. Those are sandboxed too.

It sets `STREAM_WORKTREES_DIR` to `~/.worktrees`. The `stream` skills add the
clone's name to it, so worktrees go in the folder above, which the sandbox can
write to.

It sets `STREAM_LOG_LEVEL` to `debug`, so that the `stream` skills log their
steps to `steps.csv` in `~/.local/state/stream`.

`pnpm` keeps its packages in `~/agent/local/pnpm`, set with `PNPM_HOME`, as the
sandbox can't write to its default.

Your skills and agents in `~/.claude` are linked into its Claude directory at
each start, and are read only. It takes only your model, theme and attribution
settings.

Don't run `git` or scripts in the agent's clone or worktrees yourself. A
repository's config and hooks can run commands, and there they would run outside
the sandbox. Review its work on GitHub. `agent-claude` refuses to start from
those directories.

## The sandbox

The
[`agent-claude` profile](../dotfiles/nono/.config/nono/profiles/agent-claude.json)
extends nono's `default` profile.

| The agent can                                | Access         |
| -------------------------------------------- | -------------- |
| Its clone, worktrees and directories above   | Read and write |
| Docker in a Colima VM kept for agents        | Use            |
| `~/dotfiles`, your skills, `stream`'s code   | Read           |
| `stream`'s state, in `~/.local/state/stream` | Read and write |
| `stream`'s settings, in `~/.config/stream`   | Read           |
| Your git config and GPG public keyring       | Read           |
| System tools, Homebrew, Node.js and Python   | Read           |
| `gpg-agent`, through its socket              | Use            |
| System temporary directories, such as `/tmp` | Read and write |
| Your clipboard                               | Use            |
| The hosts in the [allow list](#network)      | Use            |

It can't read your SSH key files, keychains, browser data, shell history or the
app's private key. Your other projects aren't granted either. `/tmp` is shared
with processes outside the sandbox.

The profile also denies the socket of the macOS `ssh-agent`, so the agent can't
sign in with the keys loaded in it. It reaches GitHub over HTTPS as the app, so
it needs no SSH key.

Only a short list of environment variables is passed in, such as `HOME` and
`TERM`, so that secrets your shell exports stay outside.

`nono` restricts access, so Claude's own sandbox is turned off and it runs in
auto mode, without asking about each command. Plain `claude` keeps the
[safe settings](../config/claude/safe-settings.json) instead.

To ask what the profile allows, run:

```bash
nono why --profile ~/dotfiles/dotfiles/nono/.config/nono/profiles/agent-claude.json \
  --path ~/.ssh --op read
```

## Docker

The agent can run containers, for example for the
[install test](../TESTING.md#full), in a Colima virtual machine (VM) kept for
agents. It isn't the VM you use, and none of your files are mounted in it. Start
it before `agent-claude`, as `nono` skips the grant for a socket that isn't
there:

```bash
colima start --profile agent --mount none --activate=false
```

- Always start it with this command. Without `--mount none`, a new VM gets your
  home directory, so a container could read your keys and change the profile. If
  you started it that way, delete it with
  `colima delete --profile agent --data`. `agent-claude` doesn't check this, so
  the protection depends on it.
  [DOT003](decisions/DOT003-give-agents-their-own-docker-vm.md) records why.
- `--activate=false` leaves your own `docker` context as it is.

Starting, stopping and checking it stay with you, as the sandbox can't read the
rest of `~/.colima`, which holds the SSH key of the VM. `agent-claude` points
`docker` at its socket with `DOCKER_HOST`, so in a session `docker info` shows
whether it's running. If it isn't, `docker` fails, and doesn't use your VM.

Nothing in `~/.docker` is granted, so your registry logins and contexts stay
with you. The agent's `docker` keeps its settings in `~/agent/local/docker`,
where `agent-claude` links the `buildx` plugin.

A container can't mount the agent's files either. A build still gets them, as
`docker` sends them to the VM.

A container runs outside the sandbox. See the [limits](#limits). Run
`colima stop --profile agent` if you don't want that for a session.

## Network

The sandbox reaches the network only through a proxy that `nono` runs. It allows
the hosts in `allow_domain` in the
[`agent-claude` profile](../dotfiles/nono/.config/nono/profiles/agent-claude.json),
and denies everything else, including SSH. Programs that ignore the
`HTTPS_PROXY` variable can't connect at all.

The agent can't download CI job logs, as GitHub serves them from a host that
isn't allowed. Read them on GitHub.

Claude Code's usage metrics are turned off with `DISABLE_TELEMETRY`, as their
host isn't allowed either. This also stops Claude Code fetching its feature
flags, so
[some features](https://code.claude.com/docs/en/env-vars#features-that-need-feature-flag-fetching)
are unavailable.

To allow another host, add it to the profile. To ask about one, run:

```bash
nono why --profile ~/dotfiles/dotfiles/nono/.config/nono/profiles/agent-claude.json \
  --host example.com
```

## Signed commits

Commits on a pull request branch are attributed to the local git user, and
signed with that user's GPG key, as the git config sets. The sandbox asks
`gpg-agent` to sign, over its socket, and can't read the private key files. A
passphrase prompt may appear, depending on what `gpg-agent` has cached.

The squash commit on `main` is authored by the app and signed by GitHub.

GitHub shows the commits as verified. Inside the sandbox, `gpg` can't open its
trust database to verify them, so check signatures on GitHub.

## From change to merge

With the `implement-change`, `review-pr` and `address-findings` skills from
`stream`, you ask for a change and the agent:

1. makes it on a new branch, in a worktree
2. commits, pushes and opens a pull request as the app
3. turns on auto-merge
4. reviews the pull request, and fixes the clear findings from the first review
5. reviews it again, and sets the `review` status

It asks you when a decision is yours. Your part is then to read the pull request
and approve it, and GitHub merges it.

The branch rules on `main` in this repository enforce this:

| Rule                                     | Set by                                       |
| ---------------------------------------- | -------------------------------------------- |
| A pull request, with no force push       | GitHub                                       |
| `lint` and `test` pass                   | GitHub Actions                               |
| `review` passes                          | The `review-pr` skill                        |
| Review threads are resolved              | Agent or you                                 |
| Commits are signed                       | Your GPG key on the branch, GitHub on `main` |
| A code owner approves the latest changes | You                                          |

The agent can't give your approval. It does set `review` itself, and can change
the scripts that `lint` and `test` run. Approval needs you, as
[`CODEOWNERS`](../.github/CODEOWNERS) names only you, and a new commit dismisses
your approval.

The ruleset's bypass list should hold only **Repository admin**, for pull
requests only, so that you can merge your own pull requests, which you can't
approve. Never add the app.

In another repository, set the same rules before using the agent there.
`/stream-healthcheck` reports what is missing.

## Limits

- **Docker.** While the [VM for agents](#docker) is running, a container can
  reach any host, not only those in the allow list, including services that your
  Mac runs on `localhost`. So the agent can send what it can read anywhere. A
  container can also open ports on your Mac, which others on your network may
  reach.
- **Your own Colima VM.** The profile doesn't grant its socket, but
  [whether the sandbox blocks it](agent-claude-testing.md#allowed-by-nono-not-tried)
  hasn't been tried. Until it has, stop your own VM with `colima stop` before
  you run `agent-claude`.
- **What stays in Docker.** Every session and repository shares that VM, so one
  session can change the images and containers that a later one uses, and a
  container with `--restart=always` comes back when the VM starts again. To
  clear it, run `colima delete --profile agent --data`.
- **Your GPG key.** The agent can use your `gpg-agent`, to decrypt as well as
  sign. A verified signature doesn't show that you made or saw a commit.
- **`stream`'s state.** The `stream` skills keep state in
  `~/.local/state/stream`, so the agent can change what later sessions read, in
  any repository, including sessions of yours outside the sandbox.
- **Your clipboard.** The agent can read it, including a copied password.
- **Your Claude account.** The agent can read the access token, which has your
  login's permissions, not only running the model. If your account is connected
  to GitHub, a connector could act there as you. Disconnect it.
- **The network.** The allow list narrows where data can go, but doesn't stop it
  leaving. The agent could send what it can read to an allowed host, such as
  with a token for another GitHub or Anthropic account.
- **Approving.** Anything you approve merges, so read the whole change. Take
  extra care with `dotfiles/nono`, `bin/agent-claude` and CI scripts, which
  decide what the agent can do.

## Design decisions

### Commits are attributed to you, pull requests to the app

The app pushes and opens pull requests, so you can approve them. Branch commits
are attributed to the local git user and signed with their GPG key, as `main`
requires signed commits.

The app has no signing key. Committing as the app, verified, would mean creating
commits through GitHub's API, which isn't worth the extra tooling for now.

### Your own Claude login, for now

Separating the agent's Claude account is left for later.

An earlier version took a year-long token in `~/agent/claude-token`. Nothing
reads it now: if you made one, delete the file and revoke the token.
