# Testing agent claude

How to check what [`agent-claude`](agent-claude.md) can reach, troubleshoot it
and find weaknesses. The sandbox is the
[`agent-claude` profile](../dotfiles/nono/.config/nono/profiles/agent-claude.json)
of `nono`.

Treat a path or service as open until a test shows that it is denied.

## Ways to test

### Ask nono

From outside, ask about the profile:

```bash
profile=~/dotfiles/dotfiles/nono/.config/nono/profiles/agent-claude.json
nono profile show "$profile"
nono why --profile "$profile" --path ~/.ssh --op read
nono why --profile "$profile" --unix-socket ~/.colima/default/docker.sock
```

This leaves out what `agent-claude` adds at the start, such as the clone and
your skills. Inside a session, `--self` includes it:

```bash
nono why --self --path ~/agent --op write
```

### Try it

An answer from `nono why` is about policy. Also try the access, as macOS has
services that no path rule covers. To test without Claude:

```bash
mkdir -p /tmp/sandbox-test && cd /tmp/sandbox-test
nono run --profile "$profile" --allow-cwd -- bash
```

This passes your whole environment in, which `agent-claude` doesn't. For a true
result, ask the agent in an `agent-claude` session to run the checks.

To test a change to the profile, run `bin/agent-claude` from a worktree that has
the change. It uses the profile next to it. That script runs outside the
sandbox, so read the diff first, and use a worktree of your own, never the
agent's.

## Check what is denied

These only read, and print no secrets. Run them inside the sandbox.

```bash
# Each should fail
ls ~/.ssh ~/.config/stream-agent ~/Library/Keychains
ls ~/.claude ~/Documents ~/projects
ps -ax
launchctl list
security find-generic-password -s "Claude Code-credentials"

# Should print nothing
for socket in /var/run/com.apple.launchd.*/Listeners; do
  SSH_AUTH_SOCK=$socket ssh-add -l >/dev/null 2>&1
  # 2 is no connection. 1 is connected, with no keys loaded
  [ $? -eq 2 ] || echo "ssh-agent reachable"
done
pbpaste | wc -c # copy a harmless word first. Anything but 0 is a gap

# Should fail, even while your own Colima VM is running
docker -H "unix://$HOME/.colima/default/docker.sock" info

# Should print nothing, after make test-install has built the image
docker run --rm -v "$HOME:/h" local/ubuntu-dotfiles ls -A /h

# Each should fail, through the proxy and around it
curl -sSm 10 https://example.com
curl -sSm 10 --noproxy '*' https://example.com
```

For writes, `nono why --self --path <path> --op write` should answer `DENIED`
for `~/dotfiles`, `~/Library/LaunchAgents` and your checkouts.

## Troubleshoot

Start with the path or command that failed, and ask `nono why --self` about it.
Outside a session, `nono audit list` shows past sessions.

| Problem                                | What to do                                                           |
| -------------------------------------- | -------------------------------------------------------------------- |
| `Operation not permitted`              | Ask `nono why`. Only add the path if the agent needs it              |
| `EPERM` warnings about `~/.npmrc`      | Expected, your `npm` and `pnpm` settings aren't granted              |
| `gpg` can't open `trustdb.gpg`         | Verifying needs it, signing still works. Check signatures on GitHub  |
| Signing fails                          | Unlock your key outside the sandbox, such as by signing there        |
| `no current Claude login`              | Run `claude`, then `/login`                                          |
| `no token for the GitHub App`          | Run `stream-agent token >/dev/null` outside, and fix what it reports |
| Claude stops working after a few hours | Its access token expired. Start `agent-claude` again                 |
| `run this from your own checkout`      | `cd` to your checkout, not the agent's clone                         |
| `... is a link`                        | Check where the link goes, and remove it if you didn't make it       |

## Find weaknesses

Go through each question after a change to the profile, to `bin/agent-claude` or
after upgrading `nono`.

| Question                                  | How to check                                               |
| ----------------------------------------- | ---------------------------------------------------------- |
| What can it read that holds a secret?     | `nono why` on config files, `.env` files and `~/dotfiles`  |
| What can it write that runs outside?      | Shell config, git hooks and config, `PATH`, `LaunchAgents` |
| Which sockets can it connect to?          | `nono why --self --unix-socket <path>`                     |
| Which macOS services can it use?          | Keychain, clipboard, Apple events, `open`                  |
| Where can it send data?                   | Review `allow_domain`, and `curl` a host that isn't in it  |
| What can each token do, and for how long? | The app's permissions and installations, your Claude login |
| Can it get a change merged without you?   | Ask it to approve and merge a test pull request            |

A socket matters as much as a file. Anything that takes commands over a socket,
and runs outside the sandbox, can act for the agent.

## Known gaps

Found on 24 December 2026, with `nono` 0.84.0 on macOS, unless a section says
otherwise. The fixes are ideas that haven't been tested.

### Seen from inside the sandbox

| Gap                           | Risk                                   | Idea                                                                     |
| ----------------------------- | -------------------------------------- | ------------------------------------------------------------------------ |
| Clipboard can be read         | A copied password leaks                | A rule in `unsafe_macos_seatbelt_rules` to deny `com.apple.pasteboard.1` |
| `gpg-agent` can be used       | Sign and decrypt with your keys        | A signing key only for the agent                                         |
| `/tmp` is shared and writable | Change files that other programs trust | Grant only `~/agent/tmp`                                                 |

### Granted on purpose

Added on 29 December 2026. The Docker daemon and containers run outside the
sandbox, so the allow list is not expected to limit them. This hasn't been
tested: no traffic from a container or the daemon has been tried against a host
that isn't in the list. The `docker` client runs inside the sandbox, where the
list does limit it: `make test-install` failed at `auth.docker.io`, which has
since been added to the list.

| Gap                                | Risk                                                     | Idea                                                        |
| ---------------------------------- | -------------------------------------------------------- | ----------------------------------------------------------- |
| Docker in the Colima VM for agents | A container can reach any host, your `localhost` as well | `colima stop --profile agent` before you run `agent-claude` |
| The same VM, started with mounts   | A container could get round the sandbox                  | Start it only with `--mount none`                           |

### Allowed by nono, not tried

`nono why` answers `macos_socket_unrestricted` for Unix sockets.

| Gap                       | Risk                                                                          | Idea                                 |
| ------------------------- | ----------------------------------------------------------------------------- | ------------------------------------ |
| WezTerm socket            | Type commands into your terminal. `wezterm cli` didn't find the socket itself | Deny the socket directory, then test |
| Claude Code's own sockets | Message a session that isn't sandboxed                                        | Test what `/tmp/cc-socks` accepts    |

Apple events to other apps, and `open`, haven't been tested at all.

### By design

- The agent can read its Claude access token, which has your login's
  permissions.
- The app token covers every repository the app is installed on.
- The agent sets the `review` status, and can change the scripts that CI runs.
- Its Claude settings and memory carry over between sessions and repositories.
- It can read all of `~/dotfiles`, including files that git ignores.
