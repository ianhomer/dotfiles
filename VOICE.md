# Voice

How we write docs, code comments and messages. Plain, short and practical. MUST
and SHOULD are as in [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119).

## Words

- MUST use British spelling: "initialise", "customise", "colour". Names in code
  and tools keep their own spelling.
- SHOULD use everyday words and short sentences.
- SHOULD leave out hype and filler.
- SHOULD state facts, not slogans. Write "Commits are attributed to the local
  git user", not "Commits are yours: they have your name".

## Person

- Instructions SHOULD be imperative: "Run `dotme`".
- The README and personal notes MAY use "I" and "my". Elsewhere, SHOULD address
  the reader as "you".

## Shape

- Headings SHOULD be in sentence case.
- Commands, paths and file names SHOULD be in backticks or code blocks.
- Comments SHOULD say why, not repeat the code.
- Log messages SHOULD have no full stop.
- Errors SHOULD say what to do next.

## Documentation

- SHOULD NOT copy what a configuration file holds, such as allowed hosts,
  package lists or settings. Link to the file as the source of truth.
- SHOULD explain what the configuration is for and how to change it.
