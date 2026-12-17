# Saving tokens

ClaudeCraft tries to use as little of your usage limit as it can. This page lists what it does for that, and what you can do yourself.

## What the plugin does

| Technique | Effect |
|---|---|
| Project memory (`/mc-init`) | Claude reads one short `CLAUDE.md` section instead of exploring the project every session |
| Scripts first | `mc-lint`, `trim-log` and `gen-docs` do mechanical work without the model |
| Log trimming | A log of thousands of lines becomes a few dozen |
| Changes-first reviews | Reviews and deslop read your `git diff`, not the whole project |
| Search before reading | Claude greps for the spot and reads only that region |
| Cheap helper | `mc-scout` runs on a fast, cheap model for searches and log scans |
| Version cache | Looked-up library versions are reused for 24 hours |
| Progressive loading | A skill's reference files are read only when that topic comes up |
| Short answers | Fix first, one or two sentences |

## What you can do

- Run `/mc-init` once per project, and again after big changes.
- Give Claude the log file path instead of pasting the log.
- Name the files or the feature you mean: "review ShopListener" costs less than "review everything".
- Ask for a full review only when you need one, for example before a release.
- Use the `mc-terse` output style when you want only the result.
- Say "short" or "kort" for a one-off brief answer.
- Start a new conversation for a new task. Long conversations cost more per message.
- Install a Java language server plugin (`jdtls-lsp` from the official marketplace), so Claude sees compile errors without a full build.
