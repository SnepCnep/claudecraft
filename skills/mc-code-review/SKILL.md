---
name: mc-code-review
description: Reviews Minecraft plugin or mod source code for bugs, thread-safety violations, API misuse, memory leaks, security issues, performance problems and code quality, with platform-specific rules for Paper, Spigot, Folia, Velocity, BungeeCord, Fabric, NeoForge, Forge, Minestom and Sponge. Use when the user says "review my plugin", "check my code", "find bugs", "is this code good", "audit this mod", or "/mc-code-review".
when_to_use: 'Also Dutch requests, e.g. "review mijn plugin", "check mijn code", "zoek bugs", "is deze code goed", "volledige review".'
argument-hint: "[files | full]"
---

# Minecraft code review

## Scope

1. Load `mc-platforms`; detect platform, MC version, Java version.
2. Determine scope, cheapest first:
   - Files the user named → only those.
   - Otherwise, if in git → only changed code: `git diff --stat` + `git diff` (uncommitted) or `git diff main...HEAD` (branch). Read surrounding context only where a finding needs it.
   - Whole project only when the user says "full review"/"hele project" or there is no git history.
3. For full reviews of large projects, let `mc-scout` map the structure (main class, listeners, commands, storage, schedulers) and then review the riskiest areas first: async code, storage, event handlers, commands, packet/mixin code.

## Cheap first pass

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mc-lint.py <changed files or src>` and include its confirmed findings (check each one in context; drop false positives). Then spend your reading on what a regex cannot see: logic, races, lifecycle.

## Review passes

Work through the checklist in `references/checklist.md`, in this order:

1. **Correctness & crashes** – NPEs, wrong event usage, unchecked casts, logic errors, unhandled exceptions in tasks.
2. **Threading** – Bukkit API off main thread, Folia region violations, shared mutable state in async/Velocity/Bungee handlers, blocking calls on main/tick thread.
3. **Resource & memory leaks** – maps keyed by `Player`/`Entity`/`World`, listeners/tasks not cancelled in `onDisable`, unclosed connections/streams, static caches.
4. **Security** – SQL injection, permission checks missing on commands/GUI clicks, trusting client input (plugin messages, packets, inventory clicks), path traversal in file names, secrets in config committed to git, unsafe deserialization.
5. **Performance** – see `mc-performance` for depth; flag obvious hot-path issues here.
6. **Compatibility** – API or Java features newer than the oldest supported version (see `mc-platforms/references/legacy.md`), deprecated APIs, hard-coded MC version strings, NMS without version guards, missing `api-version`, Folia support claims that are false.
7. **Maintainability** – god classes, static abuse, duplicated logic, magic strings, missing config validation.

## Severity

- **Critical** – crash, data loss, security hole, server freeze/dupe exploit.
- **Major** – bug under realistic conditions, thread-safety violation, leak.
- **Minor** – performance or robustness improvement.
- **Nit** – style/readability.

## Output

Report findings grouped by severity. For each: file:line, what is wrong, a concrete failure scenario (e.g. "player logs out during async DB load → stale Player reference → memory leak"), and a fixed code snippet. End with a short list of what is done well and the top 3 things to fix first.

When the user asks to apply fixes, edit the code, keep changes minimal, and re-run the build (`mc-build`).

For a second, independent opinion on high-stakes code (e.g. economy, anti-dupe, before a public release), delegate to the `mc-reviewer` agent so the review is not done by the same context that wrote the code.
