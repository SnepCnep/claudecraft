---
name: mc-versioning
description: Handles version management, releases and updaters for Minecraft plugins and mods: semantic versioning, changelogs, git tags, GitHub Releases, publishing to Modrinth/Hangar/SpigotMC/CurseForge, in-plugin update checkers, config/data migrations, updating dependencies, and porting to a new Minecraft version. Use when the user says "release a new version", "bump version", "add an update checker", "auto updater", "publish to Modrinth", "update to Minecraft 1.x", "update dependencies", "changelog", or "/mc-versioning".
when_to_use: 'Also Dutch requests, e.g. "nieuwe versie uitbrengen", "update checker toevoegen", "publiceer op Modrinth", "updaten naar 26.x", "changelog maken", "dependencies updaten".'
argument-hint: "[bump | release | port <version> | update-checker]"
---

# Versioning, releases & updaters

Load `mc-platforms` first. Pick the matching workflow below.

## A. Version bump & release

1. Keep ONE source of truth for the version (`version` in build.gradle.kts / gradle.properties / pom.xml); descriptors get it through resource expansion.
2. Apply Semantic Versioning: MAJOR = breaking config/API/data change, MINOR = new feature, PATCH = bug fix. Suggest the bump from the commits since the last tag (`git log $(git describe --tags --abbrev=0)..HEAD --oneline`). Conventional Commits (`feat:`, `fix:`, `feat!:`) make this automatic.
3. Update `CHANGELOG.md` in Keep a Changelog format (Added / Changed / Fixed / Removed), newest on top.
4. Commit, tag `vX.Y.Z`, push the tag, but only when the user asks to commit/push.
5. Release automation: add `.github/workflows/release.yml` from `references/release-workflow.md` that builds on tag push, creates a GitHub Release with the jar and changelog section, and optionally publishes to Modrinth/Hangar/CurseForge. Tokens go in GitHub Secrets, never in the repo.

## B. Update checker (in the plugin)

Implement an update checker that notifies admins. See `references/update-checker.md` for source-specific code (Modrinth, Hangar, SpigotMC, GitHub Releases).

Rules:
- Run the HTTP request asynchronously, with timeout (≤5 s), User-Agent header, and failure tolerated silently (log at debug/fine).
- Compare versions semantically (not string equality); ignore pre-releases unless configured.
- Notify in console on startup and to players with permission `<plugin>.update.notify` on join (main thread for messaging on Bukkit).
- Make it configurable (`update-checker.enabled: true`).
- Check at most on startup + every few hours, never every join.

**Auto-download updaters:** only build one when the user explicitly wants it. Then: download to the server's `update/` folder (Bukkit's built-in update folder, applied on next restart) rather than replacing the running jar; verify the SHA-256/SHA-512 hash from the API; HTTPS only; default disabled; document it. Note that SpigotMC and some hosts' rules restrict auto-updaters; check the target platform's resource rules and tell the user.

## C. Config & data migrations

- Store `config-version` in config.yml. On load, if older, run ordered migration steps (v1→v2→v3), back up the old file first (`config.yml.bak-<version>`), add new keys with defaults without wiping user values.
- For databases: versioned schema table + ordered migration scripts (or Flyway/Liquibase), executed async on startup before features enable.

## D. Porting to a new Minecraft version

**Moving from 1.21.x to 26.x?** Follow `references/port-to-26.md`. It is a different era: Java 25, an unobfuscated game, new Paper version strings and a new Fabric Loom.

**Updating a 1.12 plugin past the Flattening (1.13+), or supporting a range that starts at 1.12?** Read `mc-platforms/references/legacy.md`: Java per version, what exists since when, and the multi-version strategies.

1. Look up the official changes for the target version (Paper/Spigot announcements, Fabric blog "Fabric for Minecraft 1.x", NeoForge blog/primers, Minestom releases) and summarize breaking changes that affect this codebase.
2. Update API/loader/mappings/Java versions in the build, then `mc-build` and fix compile errors one by one.
3. Search for removed/renamed things: Material/registry renames, ItemMeta → data components, event changes, NMS/mixin targets.
4. Update `api-version`, `depends` ranges in fabric.mod.json / mods.toml.
5. Decide support strategy: single latest version, or multi-version (abstraction modules, NMS adapters per version, or Paper API only).
6. Run tests (`mc-testing`) and a dev server.

## E. Dependency updates

List outdated dependencies (Gradle: `com.github.ben-manes.versions` plugin `./gradlew dependencyUpdates`; Maven: `mvn versions:display-dependency-updates`). Offer to add Dependabot or Renovate config (`references/release-workflow.md`). Group updates; flag major bumps with breaking changes.
