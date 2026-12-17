# Automation

Three things work in Claude Code without you asking.

## Lint hook

After Claude writes or edits a `.java` or `.kt` file, a build file or a plugin descriptor, `mc-lint` checks that one file.

- No findings: nothing happens and nothing is added to the conversation.
- Findings: Claude gets the list and fixes them, or marks a line with `mc-lint: ignore` when the code is intended.
- Outside Minecraft projects the hook does nothing.
- Without Python 3.8 or newer the hook does nothing.

The hook looks for `python3`, then `python`, then `py`, and uses the first one that really runs. On Windows it runs through Git Bash, so you need [Git for Windows](https://git-scm.com/download/win) installed.

**Turn it off**

- Set the plugin option `auto_lint` to off in the plugin's settings, or
- set the environment variable `CLAUDECRAFT_LINT=off`.

## Dev-server monitor

When you build and run a dev server (`./gradlew runServer`), the monitor watches `run/logs/latest.log` and passes only error lines to Claude: `ERROR`, `SEVERE`, exceptions, `Caused by`, "Can't keep up" and watchdog messages. That way Claude can react to a crash without reading the whole log.

The monitor is an experimental Claude Code feature and starts when the `mc-build` skill is used. It expects the log at `run/logs/latest.log`, which is where run-paper and similar Gradle plugins put it.

## mc-terse output style

A style for short answers: the fix first, changed lines only, no recaps. Choose `mc-terse` as your output style in Claude Code's settings (`/config`). You can switch back to the default style whenever you like.
