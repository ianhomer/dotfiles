# opencode

On macOS, `dotme` installs [opencode](https://opencode.ai/) and makes it ask
before it runs a command, edits a file, reaches outside the project, uses the
web, starts a subagent or calls an MCP tool. On its own, opencode does these
without asking.

`dotme-opencode` merges
[`safe-settings.json`](../config/opencode/safe-settings.json) into your global
config in `~/.config/opencode` on every run. It removes your allow rules, keeps
your deny and ask rules and other settings, and saves the previous file beside
it with a `.bak-*` suffix.

It warns and changes nothing where the file has comments, trailing commas, older
V1 keys (`permission`, `tools`, `agent`, `mode`) or wrong types, or where both
`opencode.json` and `opencode.jsonc` exist. opencode then isn't set to ask until
you fix that and run `dotme-opencode`.

Rules for every agent come after opencode's own rules for each built-in agent,
so `safe-settings.json` repeats the denials of the limited ones. A new opencode
release can change the built-in agents, so check those repeats after an upgrade.

For the same reason, your top level deny and ask rules are repeated under those
agents. When you remove one, remove its copies under `agents` too.

`plan` still edits its own plan files, in `~/.opencode/plan`, without asking,
even where you have an ask rule for `edit`.

## Limits

This isn't a sandbox like [agent-claude](agent-claude.md). A command you approve
can do anything you can.

- A project's own opencode config can allow what these rules ask about, and its
  plugins and MCP servers can run code without asking. Check them before you run
  opencode in a repository you don't trust.
- Some of opencode's own tools, such as creating a worktree or stopping another
  session, don't ask.
- Agents you define in Markdown files keep their own allow rules.
- "Allow always" is remembered for the project, and `--auto` approves whatever
  would be asked.
- Searching can show lines of a `.env` file without asking.
- A rule at the start of a limited built-in agent's `permissions`, identical to
  one that `dotme-opencode` repeats there, is taken for a copy from an earlier
  run and dropped. For example, `{"action":"*","resource":"*","effect":"deny"}`
  as your first `explore` rule is removed, so `explore` then asks before shell
  commands instead of refusing them.
