---
name: mc-init
description: Creates or refreshes a compact CLAUDE.md project memory for a Minecraft plugin/mod (platform, versions, structure, conventions, commands, known pitfalls) so future sessions skip re-exploring the codebase and use far fewer tokens. Use when the user says "init", "set up ClaudeCraft for this project", "remember this project", "update project memory", "save tokens", or "/mc-init". Also suggest it once when working in a Minecraft project that has no CLAUDE.md.
when_to_use: 'Also Dutch requests, e.g. "onthoud dit project", "projectgeheugen", "bespaar tokens", "zet ClaudeCraft op voor dit project".'
---

# Project memory

Goal: one short file that lets every future session start working immediately. Keep the result under ~80 lines: every line is loaded each session, so it must earn its place.

## 1. Collect facts cheaply

Do not read every file. Use targeted commands:
```bash
ls; cat settings.gradle* gradle.properties 2>/dev/null | head -40
sed -n '1,80p' build.gradle.kts 2>/dev/null || sed -n '1,120p' pom.xml
find src -name 'plugin.yml' -o -name 'paper-plugin.yml' -o -name 'bungee.yml' -o -name 'fabric.mod.json' -o -name '*mods.toml' | head
find src/main/java -type d | head -40
grep -rl 'extends JavaPlugin\|@Plugin(\|implements ModInitializer\|@Mod(\|MinecraftServer.init' src | head
git log --oneline -10 2>/dev/null
```
Then read only the descriptor and the main class.

## 2. Write CLAUDE.md

If a CLAUDE.md exists, update the ClaudeCraft section in place and keep the user's own content. Use this template:

```markdown
## ClaudeCraft project memory
- Platform: <Paper 1.21.x (plugin.yml) | Fabric 1.21.x + Fabric API | ...>; also supports: <Folia?>
- Java: <21> · Build: <Gradle KTS> · Jar: `<build/libs/x.jar>` via `<./gradlew build>`
- Dev server: `<./gradlew runServer>` · Tests: `<./gradlew test>` (<MockBukkit|none>)
- Base package: `<com.example.plugin>` · Main: `<HomesPlugin>`
- Layout: command/ (<Brigadier|CommandExecutor|Cloud>) · listener/ · storage/ (<SQLite via HikariCP>) · config/
- Integrations: <Vault (soft), PlaceholderAPI (soft), LuckPerms>
- Conventions: <Adventure/MiniMessage messages in messages.yml>, <UUID-keyed caches>, <async DB via ...>
- Version: <0.3.1>, release via <tag v* → GitHub Actions → Modrinth>
- Pitfalls: <e.g. GUI identified by HomesHolder; never by title>
```

Facts only, no prose, no restating of general Minecraft knowledge (the skills already have that).

## 3. Recommend code intelligence (once)

For Java projects, suggest the official Java language server plugin. It gives Claude compiler diagnostics after each edit, which saves build round-trips: `/plugin install jdtls-lsp@claude-plugins-official` (needs the `jdtls` binary, e.g. `brew install jdtls`).

## 4. Confirm

Tell the user in one line that the project memory was saved and that `/mc-init` refreshes it after big changes.
