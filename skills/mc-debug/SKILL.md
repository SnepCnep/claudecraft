---
name: mc-debug
description: Debugs Minecraft plugin and mod errors: reads stack traces, server logs, latest.log, crash reports, and "plugin failed to enable" errors, finds the root cause and fixes it. Covers Paper, Spigot, Folia, Velocity, BungeeCord, Fabric, NeoForge, Forge, Minestom and Sponge. Use when the user pastes an error, says "my plugin doesn't work", "crash", "exception", "NullPointerException", "plugin won't load", "mixin error", "server crashes", or "/mc-debug".
when_to_use: 'Also Dutch requests, e.g. "mijn plugin werkt niet", "foutmelding", "crash", "plugin laadt niet", "wat betekent deze error".'
argument-hint: "[log file]"
---

# Debugging

Load `mc-platforms` first.

## 1. Collect evidence

Ask only for what is missing:
- Full error / stack trace (not a screenshot crop) or `logs/latest.log`, `crash-reports/*.txt`, `hs_err_pid*.log`.
- Server software + exact version (`/version`), Java version, plugin/mod list with versions.
- Steps to reproduce; when it started (after update?).

When given a log file (not a short pasted trace), never read it whole. Trim it first:
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/trim-log.py logs/latest.log --package <base package>
```
or hand it to the `mc-scout` agent. Fallback without Python: `grep -n -E "ERROR|SEVERE|Exception|Caused by" logs/latest.log | head -80`, then read only those regions.

## 2. Read the trace correctly

- Find the first `Caused by:` deepest in the chain; that is usually the root cause.
- Find the first stack frame in the user's own package; that is where to look.
- Note the thread name: `Server thread` (main), `Craft Scheduler Thread`, `Region Scheduler Thread` (Folia), `Netty`, `Velocity Async Event Executor`, `Render thread` (client).

## 3. Match against known causes

See `references/common-errors.md`. Cross-check versions: many errors come from a plugin built for a different MC/API version.

## 4. Fix & prevent

- Explain the cause in one or two sentences, in plain language.
- Show the minimal fix with code, and apply it if the code is available.
- Add a guard or test so it cannot return (null-check, version check, unit test via `mc-testing`).
- Rebuild with `mc-build` and tell the user exactly how to verify (command to run, action to perform in-game).

If the trace points into another plugin/mod or the server itself, say so clearly and suggest what to report upstream (with the relevant trace section), instead of patching the user's code blindly.
