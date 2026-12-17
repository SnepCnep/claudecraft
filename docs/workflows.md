# Workflows

Examples of what to say and what happens.

## New plugin from idea to jar

1. "Create a Paper plugin for 26.2 called HomesPlus." → `mc-new-project` generates and builds the project.
2. `/mc-init` → project memory saved.
3. "Add /home, /sethome and /delhome with tab completion." → `mc-commands`.
4. "Save homes in SQLite, with a MySQL option." → `mc-database`.
5. "Add a menu that lists a player's homes." → `mc-gui`.
6. "Make all messages configurable, in English and Dutch." → `mc-config`.
7. "Write tests for the home limit." → `mc-testing`.

## A bug or crash

1. "Plugin won't enable, see logs/latest.log." → `mc-debug` trims the log, finds the root cause and shows the fix.
2. "Add a test so this can't come back." → `mc-test-writer`.

## Lag

1. In game: `/spark profiler start --timeout 120`, then share the link or the export.
2. "My plugin causes lag, here is the spark report." → `mc-performance` or the `mc-perf-analyst` agent ranks the causes.
3. Apply the fixes, then profile again to confirm. ClaudeCraft does not claim a speed-up it has not measured.

## Cleaning up AI-written code

1. "Deslop my changes." → `mc-deslop` runs `mc-lint`, removes wrong-era and invented APIs, narrator comments and swallowed errors, and reports anything that changes behavior.

## Release

1. "Is this ready to release?" → `mc-release-check` runs build, lint, tests, an independent review and a security audit, and answers GO or NO-GO.
2. Fix the blockers it lists.
3. "Bump the version and write the changelog." → `mc-versioning`.
4. "Update the README tables and write the Modrinth description." → `mc-docs`.
5. "Set up the release workflow for GitHub and Modrinth." → `mc-versioning`. Tokens go into GitHub Secrets.
6. Tag and push yourself, or ask Claude to.

## Moving to another platform or version

- "Make my plugin Folia compatible." / "Port from BungeeCord to Velocity." → `mc-port`.
- "Port to 26.2." → `mc-versioning` with the 26.x checklist.
