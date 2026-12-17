---
name: mc-new-project
description: Scaffolds a new Minecraft plugin or mod project from scratch for any platform (Paper, Spigot, Folia, Velocity, BungeeCord, Fabric, NeoForge, Forge, Minestom, Sponge, multi-loader). Use when the user says "create a new Minecraft plugin", "start a Paper plugin", "set up a Fabric mod", "new Velocity plugin", "make a Minestom server", or "/mc-new-project".
when_to_use: 'Also Dutch requests, e.g. "maak een nieuwe plugin", "nieuwe Paper plugin", "start een Fabric mod", "nieuw Velocity project".'
argument-hint: "[platform] [name] [mc-version]"
---

# New Minecraft project

Load the `mc-platforms` skill first and read the matching section of its `references/platforms.md`.

## 1. Gather requirements

Ask only what is missing (one short question round):
- Platform(s) and target Minecraft version(s).
- Project name, group/package (e.g. `com.example.myplugin`), author.
- Build tool: default Gradle Kotlin DSL; use Maven only if asked.
- Features to stub: commands, listeners, config, database, permissions, messages/i18n, GUI, metrics (bStats), update checker.

## 2. Look up current versions

Fetch the latest stable versions of: the platform API / loader, Gradle wrapper, shadow plugin, run-paper / loom / moddev plugins, and any libraries. Never guess. If offline, write `TODO_VERSION` placeholders and list them at the end.

## 3. Generate the project

Use the template in `references/templates.md` for the chosen platform. Always produce:

- Build file with Java toolchain set correctly, `compileOnly` platform API, shading + relocation for bundled libraries (relocate to `<group>.libs.<lib>`).
- Descriptor (`plugin.yml` / `paper-plugin.yml` / `fabric.mod.json` / `neoforge.mods.toml` / etc.) with `version` filled from the build (`processResources` expansion), never hard-coded twice.
- Main class with clean lifecycle; register listeners/commands in separate classes, not in the main class.
- `config.yml` (or platform equivalent) with defaults and a config wrapper class; call `saveDefaultConfig()`.
- `.gitignore` (build/, .gradle/, run/, .idea/, *.iml, out/), `README.md`, `LICENSE` (ask; default MIT), `CHANGELOG.md`.
- `.github/workflows/build.yml`: build on push/PR with the correct JDK, upload the jar as artifact.
- `.editorconfig`.
- A dev-server task where available (`runServer` via run-paper / run-velocity, `runClient`/`runServer` via loom or moddev).

## 4. Project conventions to enforce

- Package by feature (`command/`, `listener/`, `config/`, `service/`, `storage/`).
- No static plugin instance abuse; pass dependencies through constructors.
- All blocking I/O (DB, HTTP, files) async; Folia-aware scheduling if Folia is targeted.
- Messages in config / MiniMessage, not hard-coded strings.
- Semantic versioning starting at `0.1.0` (see `mc-versioning`).

Related skills for the stubs: `mc-commands`, `mc-config`, `mc-database`, `mc-gui`, `mc-integrations`.

## 5. Finish

Run the build (`./gradlew build` or `mvn package`) when a JDK is available and fix errors. Summarize the generated structure in a short tree and give the command to start a test server.
