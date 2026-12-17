---
name: mc-deslop
description: Removes AI-generated "slop" from Minecraft plugin/mod code and docs: hallucinated or outdated APIs, narrator comments, needless defensive checks, swallowed exceptions, legacy ChatColor in Paper code, copy-paste boilerplate, inflated README/changelog prose. Use when the user says "deslop", "clean up AI code", "remove AI slop", "this looks AI-generated", "clean before commit", or "/mc-deslop". Also run on code Claude itself just generated for a release.
when_to_use: 'Also Dutch requests, e.g. "haal AI slop weg", "ruim AI code op", "dit lijkt AI-code", "opschonen voor commit".'
argument-hint: "[path]"
---

# Deslop Minecraft code

Scope: by default the changed code (`git diff` / `git diff main...HEAD`); the whole project only when asked. Load `mc-platforms` for API facts.

## Rules

- Only remove or rewrite something when confident it is slop. When in doubt, leave it and list it as "check".
- Never change behavior silently. A removed check that changes behavior is a bug fix and must be reported as such.
- Keep comments that explain *why* (non-obvious logic, workarounds, version quirks, license headers).
- Match the surrounding code style of the project, not a generic style.

## Start with the linter

`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mc-lint.py <scope>` flags wrong-era build setups, swallowed exceptions, legacy text APIs, Yarn names on 26.x and more in one cheap pass. Fix its confirmed hits first, then hunt the rest manually.

## What to hunt

Full catalogue with before/after examples in `references/patterns.md`. Highest value first:

1. **Hallucinated / wrong-platform APIs** – methods that do not exist on the target API version, Bukkit classes in Velocity code, Forge APIs in NeoForge code, invented config keys. Verify against the real API (javadocs via web lookup when unsure) before changing.
2. **Outdated APIs** – deprecated constructors and methods, `ChatColor`/`§` in Paper/Velocity code, `getDescription()` where `getPluginMeta()` exists, `Material` IDs/names from old versions, `BukkitRunnable` boilerplate where a lambda task is enough. Judge "outdated" against the oldest version the project supports. On a legacy target (see `mc-platforms/references/legacy.md`) `ChatColor`, `plugin.yml` commands and the Metadata API are correct as long as the oldest supported version lacks the replacement, and PDC, Adventure, `BlockData`, records or `List.of` used below the version that introduced them are the slop.
3. **Swallowed failures** – `catch (Exception e) {}`, `e.printStackTrace()`, catch-and-return-null that hides bugs.
4. **Pointless defensive code** – null checks on values the API guarantees non-null (`getServer()`, `event.getPlayer()`), `if (plugin != null)` on constructor-injected fields, try/catch around code that cannot throw.
5. **Narrator comments** – comments that restate the next line (`// Get the player`, `// Register listener`), section banners, "This method does X" Javadoc on trivial getters.
6. **Dead generality** – interfaces/factories/managers with one implementation and no reason, unused parameters, config options never read, `Utils` grab-bags.
7. **Tests that test mocks** – tests asserting what a mock was told to return.
8. **Doc slop** – README/CHANGELOG/Modrinth text with hype words ("seamless", "robust", "powerful", "elevate", "delve"), emoji walls, features listed that do not exist in the code. Every claimed feature, command and permission must exist in the code/descriptor.

## Output

1. Apply the confident fixes as edits.
2. Report in at most ~15 lines: counts per category, any behavior-changing fixes called out explicitly, and a short "check" list of doubtful spots with `file:line`.
3. Rebuild (`mc-build`) when code changed.
