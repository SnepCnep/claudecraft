---
name: mc-platforms
description: Core knowledge of every Minecraft server/mod platform (Paper, Spigot, Folia, Purpur, Velocity, BungeeCord, Fabric, Quilt, NeoForge, Forge, Minestom, Sponge) across the 1.x and year-based 26.x eras. Use whenever the user works on Minecraft plugin or mod code, asks which platform or Java version to use, or how something works on Paper/Fabric/Velocity, and whenever another ClaudeCraft skill needs platform facts.
when_to_use: Also for Dutch requests such as "welk platform moet ik gebruiken", "hoe werkt dit in Paper", "welke Java-versie heb ik nodig".
paths: ["**/plugin.yml", "**/paper-plugin.yml", "**/bungee.yml", "**/velocity-plugin.json", "**/fabric.mod.json", "**/neoforge.mods.toml", "**/mods.toml"]
---

# Minecraft platform knowledge

The shared foundation for all ClaudeCraft work. Per-platform facts are in `references/platforms.md`. Read the section for the platform in play before you write or judge code.

## Step 1: Detect the platform AND the era

| File or signal | Platform |
|---|---|
| `paper-plugin.yml` | Paper (Paper plugin loader) |
| `plugin.yml` + `io.papermc.paper:paper-api` | Paper (Bukkit-style plugin) |
| `plugin.yml` + `org.spigotmc:spigot-api` | Spigot / Bukkit |
| `folia-supported: true` | Folia-compatible |
| `@Plugin` from `com.velocitypowered.api` | Velocity |
| `bungee.yml` / `net.md-5:bungeecord-api` | BungeeCord / Waterfall (EOL) |
| `fabric.mod.json` + `net.fabricmc.fabric-loom` (or legacy `fabric-loom`) | Fabric (Quilt if `quilt.mod.json`) |
| `neoforge.mods.toml`, `net.neoforged` | NeoForge |
| `mods.toml`, `net.minecraftforge` | Forge |
| `net.minestom:minestom`, `MinecraftServer.init()` | Minestom |
| `org.spongepowered` + `@Plugin` | Sponge |
| Several loader subprojects / Architectury | Multi-loader |

**Era detection** comes from the Minecraft version in the build file. The two eras need different code and build setups, so mixing them is the #1 source of broken AI output:

| Era | Minecraft versions | Java | Obfuscation | Key signals |
|---|---|---|---|---|
| Year-based | **26.1, 26.2, 26.3 …** (`YY.drop.hotfix`, 2026+) | **25** | None (unobfuscated) | `paper-api:26.x.build.N-stable`, `net.fabricmc.fabric-loom`, no `mappings`, NeoForge `26.1.0.x` |
| Late 1.x | 1.20.5 – 1.21.11 | 21 | Obfuscated + mappings | `paper-api:1.21.x-R0.1-SNAPSHOT`, `fabric-loom` + `mappings`, `modImplementation` |
| Older | 1.18 – 1.20.4 → Java 17; 1.17 → 16; ≤1.16 → 8 | | | |

Also read the build tool (Gradle KTS, Gradle Groovy, Maven) and the toolchain version.

## Step 2: Apply platform rules

- Never mix APIs across platforms or eras. Examples: Bukkit classes in Velocity, Yarn names on 26.x, `R0.1-SNAPSHOT` versions for 26.x.
- Prefer the most specific API. Use Paper API over Spigot API (Paper hard-forked from Spigot at 1.21.4). Use Adventure/MiniMessage over `ChatColor` on Paper, Velocity and Minestom. For new Paper code, prefer Brigadier via `LifecycleEvents.COMMANDS`.
- Respect the platform's threading model (see references). It is the largest single source of bugs.
- Never assume a version string starts with `1.`. Parse `26.2`, `26.1.2` and `1.21.4` alike.
- For a new project, default to the newest stable era unless the user targets a specific server version.

## Step 3: Verify versions online (with cache)

Versions change constantly. Before you write one into a build file, look up the current one: PaperMC downloads/Maven, `fabricmc.net/develop`, NeoForge project listing, Velocity docs, Minestom releases, Modrinth API.

Cache lookups in `${CLAUDE_PLUGIN_DATA}/versions.json`. Fall back to `~/.cache/claudecraft/versions.json` if that variable did not resolve. Trust an entry younger than 24 hours. After a lookup, write `{"<artifact>": {"version": "...", "checked": "<ISO date>"}}` back. If lookup is impossible, write a clearly marked `TODO_VERSION` placeholder and tell the user.

## Token discipline (applies to every ClaudeCraft skill)

- If `CLAUDE.md` has a "ClaudeCraft project memory" section, trust it and skip detection. If there is none and the work spans more than one request, suggest `/mc-init` once.
- Run the cheap deterministic checker before reading code for review/deslop/porting: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mc-lint.py <path>`. Then read only the regions it and `grep` point to.
- Search before reading. Use `grep -rn` or Glob, then read only that region.
- The scripts need Python 3.8+. Where `python3` is missing or is only the Microsoft Store stub (common on Windows), run the same command with `python` or `py -3`. Without Python, skip the script and fall back to `grep`.
- Never read a full server log. Use `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/trim-log.py <log> --package <pkg>` or the `mc-scout` agent.
- Reviews and audits default to `git diff` unless the user asks for a full review.
- Hand mechanical multi-file searches to `mc-scout` (cheap model).
- Answer with the fix first, plus one or two sentences. If the user says "short"/"kort", give code plus one line. The `claudecraft:mc-terse` output style makes this permanent.
- Answer in the user's language. Code, identifiers and commit messages stay English unless the project uses another language.
