# Skills

A skill is a set of instructions Claude loads when your request matches it. You can also call one directly with a slash, for example `/mc-build`. In Claude Code the full name is `/claudecraft:mc-build`.

## Foundation

### `mc-platforms`

Core knowledge of every Minecraft server/mod platform (Paper, Spigot, Folia, Purpur, Velocity, BungeeCord, Fabric, Quilt, NeoForge, Forge, Minestom, Sponge) from Minecraft 1.12 up to the year-based 26.x versions.

- **In Dutch:** "welk platform moet ik gebruiken" · "hoe werkt dit in Paper" · "welke Java-versie heb ik nodig"
- **Reference files:** [`platforms.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-platforms/references/platforms.md), [`legacy.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-platforms/references/legacy.md)

### `mc-init`

Creates or refreshes a compact CLAUDE.md project memory for a Minecraft plugin/mod (platform, versions, structure, conventions, commands, known pitfalls) so future sessions skip re-exploring the codebase and use far fewer tokens.

- **Say:** "init" · "set up ClaudeCraft for this project" · "remember this project" · "update project memory"
- **In Dutch:** "onthoud dit project" · "projectgeheugen" · "bespaar tokens"

## Building

### `mc-new-project`

Scaffolds a new Minecraft plugin or mod project from scratch for any platform (Paper, Spigot, Folia, Velocity, BungeeCord, Fabric, NeoForge, Forge, Minestom, Sponge, multi-loader) and any Minecraft version from 1.12 to 26.x.

- **Say:** "create a new Minecraft plugin" · "start a Paper plugin" · "set up a Fabric mod" · "new Velocity plugin"
- **In Dutch:** "maak een nieuwe plugin" · "nieuwe Paper plugin" · "start een Fabric mod"
- **Arguments:** `/mc-new-project [platform] [name] [mc-version]`
- **Reference files:** [`templates.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-new-project/references/templates.md)

### `mc-build`

Builds, packages and fixes the build of a Minecraft plugin or mod (Gradle or Maven): compiles the jar, configures shading/relocation, resolves dependency and compile errors, sets up dev servers and CI.

- **Say:** "build my plugin" · "compile" · "make the jar" · "the build fails"
- **In Dutch:** "bouw mijn plugin" · "maak de jar" · "de build faalt"
- **Reference files:** [`build-errors.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-build/references/build-errors.md)

### `mc-commands`

Designs and implements commands for Minecraft plugins and mods. Covers Brigadier (Paper Lifecycle API, Velocity, Fabric, NeoForge), Bukkit CommandExecutor and TabCompleter, command frameworks (Cloud, ACF, Lamp, CommandAPI), subcommands, argument parsing, suggestions, permissions, cooldowns and help output.

- **Say:** "add a command" · "subcommands" · "tab completion" · "Brigadier"
- **In Dutch:** "commando toevoegen" · "subcommando's" · "tab completion werkt niet"
- **Arguments:** `/mc-commands [/command description]`

### `mc-config`

Designs configuration and message files for Minecraft plugins and mods. Covers config.yml layout with comments, typed config classes, validation with clear errors, a reload command, versioned config migrations, messages.yml with MiniMessage and placeholders, and multi-language support (per-player locale).

- **Say:** "add a config" · "make this configurable" · "reload command" · "messages file"
- **In Dutch:** "config toevoegen" · "maak dit instelbaar" · "berichten aanpasbaar maken"

### `mc-database`

Designs and implements data storage for Minecraft plugins and mods. Covers choosing between YAML/JSON files, SQLite, MySQL/MariaDB, PostgreSQL, MongoDB and Redis, HikariCP pooling, async access with caching, schema migrations, player-data load/save lifecycle, cross-server sync, and migrating existing data.

- **Say:** "save player data" · "add a database" · "MySQL support" · "SQLite"
- **In Dutch:** "spelerdata opslaan" · "database toevoegen" · "MySQL ondersteuning"

### `mc-gui`

Builds and fixes in-game menus and UI for Minecraft plugins. Covers inventory GUIs (chest menus, paginated lists, confirm dialogs, shops), anvil/sign input, Paper Dialogs, boss bars, scoreboards, and Bedrock forms via Floodgate, all without dupe bugs.

- **Say:** "make a GUI" · "inventory menu" · "shop menu" · "paginated menu"
- **In Dutch:** "maak een menu" · "inventory GUI" · "winkelmenu"
- **Arguments:** `/mc-gui [menu type]`

### `mc-datapack`

Creates and debugs Minecraft datapacks and resource packs, alone or bundled with a plugin or mod. Covers pack.mcmeta and pack formats, functions, advancements, recipes, loot tables, tags, predicates, custom enchantments, worldgen, item models and custom model data, fonts and sounds, and Paper's datapack and registry support.

- **Say:** "make a datapack" · "custom recipe" · "loot table" · "custom enchantment"
- **In Dutch:** "maak een datapack" · "eigen recept" · "custom enchantment"

### `mc-integrations`

Integrates a Minecraft plugin with popular third-party plugins and services: Vault (economy/permissions/chat), PlaceholderAPI (provide and use placeholders), LuckPerms, WorldGuard/WorldEdit, ProtocolLib/PacketEvents, MiniPlaceholders, Citizens, Geyser/Floodgate, bStats and Discord (DiscordSRV, webhooks).

- **Say:** "add Vault support" · "hook into PlaceholderAPI" · "use LuckPerms" · "WorldGuard region check"
- **In Dutch:** "koppel met Vault" · "PlaceholderAPI toevoegen" · "LuckPerms gebruiken"
- **Arguments:** `/mc-integrations [plugin]`
- **Reference files:** [`integrations.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-integrations/references/integrations.md)

## Quality

### `mc-code-review`

Reviews Minecraft plugin or mod source code for bugs, thread-safety violations, API misuse, memory leaks, security issues, performance problems and code quality, with platform-specific rules for Paper, Spigot, Folia, Velocity, BungeeCord, Fabric, NeoForge, Forge, Minestom and Sponge.

- **Say:** "review my plugin" · "check my code" · "find bugs" · "is this code good"
- **In Dutch:** "review mijn plugin" · "check mijn code" · "zoek bugs"
- **Arguments:** `/mc-code-review [files | full]`
- **Reference files:** [`checklist.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-code-review/references/checklist.md)

### `mc-deslop`

Removes AI-generated "slop" from Minecraft plugin/mod code and docs: hallucinated or outdated APIs, narrator comments, needless defensive checks, swallowed exceptions, legacy ChatColor in Paper code, copy-paste boilerplate, inflated README/changelog prose.

- **Say:** "deslop" · "clean up AI code" · "remove AI slop" · "this looks AI-generated"
- **In Dutch:** "haal AI slop weg" · "ruim AI code op" · "dit lijkt AI-code"
- **Arguments:** `/mc-deslop [path]`
- **Reference files:** [`patterns.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-deslop/references/patterns.md)

### `mc-security`

Security and anti-exploit audit for Minecraft plugins and mods: item and money duplication, GUI exploits, crash exploits (books, NBT, packets, huge inputs), command abuse and missing permission checks, spoofed plugin messages and mod network payloads, SQL injection, race conditions in economies, unsafe file and config handling, leaked secrets.

- **Say:** "security check" · "find dupes" · "is my plugin exploitable" · "anti-exploit"
- **In Dutch:** "beveiligingscheck" · "zoek dupes" · "kan mijn plugin misbruikt worden"
- **Reference files:** [`exploits.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-security/references/exploits.md)

### `mc-performance`

Finds and fixes performance problems in Minecraft plugins, mods and servers: main-thread blocking, TPS/MSPT drops, lag spikes, memory leaks, heavy event listeners, chunk loading, inefficient loops and database calls. Analyzes Spark profiler reports, timings and heap dumps.

- **Say:** "optimize my plugin" · "my plugin causes lag" · "TPS drops" · "spark report"
- **In Dutch:** "mijn plugin laggt" · "TPS daalt" · "spark rapport"
- **Arguments:** `/mc-performance [spark-link]`

### `mc-debug`

Debugs Minecraft plugin and mod errors: reads stack traces, server logs, latest.log, crash reports, and "plugin failed to enable" errors, finds the root cause and fixes it. Covers Paper, Spigot, Folia, Velocity, BungeeCord, Fabric, NeoForge, Forge, Minestom and Sponge.

- **Say:** "my plugin doesn't work" · "crash" · "exception" · "NullPointerException"
- **In Dutch:** "mijn plugin werkt niet" · "foutmelding" · "crash"
- **Arguments:** `/mc-debug [log file]`
- **Reference files:** [`common-errors.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-debug/references/common-errors.md)

### `mc-testing`

Writes and runs automated tests for Minecraft plugins and mods: JUnit 5 unit tests, MockBukkit for Bukkit/Paper plugins, Fabric GameTests / NeoForge GameTests, Minestom test environments, and CI test runs.

- **Say:** "write tests" · "test my plugin" · "MockBukkit" · "unit test this command/listener"
- **In Dutch:** "schrijf tests" · "test mijn plugin" · "unit tests voor dit commando"

## Releasing

### `mc-docs`

Generates and updates documentation for a Minecraft plugin or mod from its real code. Produces README sections, a commands and permissions table, a config reference, placeholder lists, a wiki, Javadoc for a public API, and store pages for Modrinth, Hangar and SpigotMC.

- **Say:** "write a README" · "document my plugin" · "commands and permissions list" · "Modrinth description"
- **In Dutch:** "schrijf een README" · "documenteer mijn plugin" · "lijst met commando's en permissies"
- **Arguments:** `/mc-docs [readme | commands | config | store | wiki]`

### `mc-port`

Ports Minecraft plugin/mod code between platforms: Spigot→Paper, Paper→Folia, Bukkit→Fabric/NeoForge, Forge→NeoForge, BungeeCord→Velocity, Paper/Velocity→Minestom, Skript→Java: or makes one codebase support several platforms.

- **Say:** "convert to Paper" · "make it Folia compatible" · "port to Velocity" · "port my Forge mod to NeoForge"
- **In Dutch:** "zet om naar Paper" · "maak Folia-compatibel" · "port naar Velocity"
- **Arguments:** `/mc-port [from] [to]`
- **Reference files:** [`mappings.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-port/references/mappings.md)

### `mc-versioning`

Handles version management, releases and updaters for Minecraft plugins and mods: semantic versioning, changelogs, git tags, GitHub Releases, publishing to Modrinth/Hangar/SpigotMC/CurseForge, in-plugin update checkers, config/data migrations, updating dependencies, and porting to a new Minecraft version.

- **Say:** "release a new version" · "bump version" · "add an update checker" · "auto updater"
- **In Dutch:** "nieuwe versie uitbrengen" · "update checker toevoegen" · "publiceer op Modrinth"
- **Arguments:** `/mc-versioning [bump | release | port <version> | update-checker]`
- **Reference files:** [`port-to-26.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-versioning/references/port-to-26.md), [`release-workflow.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-versioning/references/release-workflow.md), [`update-checker.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-versioning/references/update-checker.md)

### `mc-release-check`

Runs a complete pre-release gate for a Minecraft plugin or mod. Checks the build, lint, tests, an independent code review, a security audit, the descriptor and version, the changelog, docs and the release pipeline, then gives a go or no-go with a list of blockers.

- **Say:** "is this ready to release" · "pre-release check" · "check everything before I publish" · "release checklist"
- **In Dutch:** "is dit klaar voor release" · "controleer alles voor ik publiceer" · "release checklist"
