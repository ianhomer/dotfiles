# agent-claude

[`agent-claude`](../bin/agent-claude) runs Claude Code in a nono sandbox, on its
own clone, acting on GitHub as the stream app. To set the app up, see
[GitHub App](https://github.com/ianhomer/stream/blob/main/docs/github-app.md) in
`stream`. Claude needs to be logged in outside the sandbox.

## Design decisions

### Commits are yours, pull requests are the app's

The app pushes and opens pull requests, so you can approve them. Commits keep
your name and are signed with your GPG key, as `main` requires signed commits.

The app has no signing key. Committing as the app, verified, would mean creating
commits through GitHub's API, which isn't worth the extra tooling for now.

The cost is that the sandbox can use your `gpg-agent`, so the agent can use your
keys, to decrypt as well as sign, subject to any passphrase prompt or caching.
Your approval of the pull request, not the signature, says you have seen a
change.

### Your own Claude login, for now

The sandbox has its own Claude config directory and no keychain, so
`agent-claude` reads your login outside it and passes in the access token.
Separating the agent's Claude account is left for later.

The agent can read the token, and it has your login's permissions, not only
running the model. It expires within hours, and the refresh token stays outside.
A session that outlives the token stops working: start `agent-claude` again.

An earlier version took a year-long token in `~/agent/claude-token`. Nothing
reads it now: if you made one, delete the file and revoke the token.
