# Legacy versions: Minecraft 1.12.2 to 1.20.4

Read this when the project targets anything older than 1.20.5, or supports a range that starts there (for example "1.12 to 1.21"). Version numbers are examples: look up the exact artifact version before writing it into a build file.

Models tend to write modern Paper code for every project. On a legacy target that compiles against nothing or crashes at runtime. Write for the **oldest version the project supports**, and check the "since" table before using an API.

## Java per Minecraft version

| Minecraft | Java the server runs | Compile target |
|---|---|---|
| 1.12 to 1.16.5 | 8; Paper recommends 11 for 1.12 to 1.16.4 and 16 for 1.16.5. Paper 1.16.5 refuses Java 17 | 8 |
| 1.17.x | 16 | 16 |
| 1.18 to 1.20.4 | 17 | 17 |
| 1.20.5 to 1.21.11 | 21 | 21 |
| 26.x | 25 | 25 |

A plugin that supports several versions compiles for the lowest Java in its range. A jar compiled for a newer Java fails on an older server with `UnsupportedClassVersionError`.

Java 8 has no `var` (10), no `List.of`/`Map.of`/`Optional.isEmpty`/`String.isBlank` (9 to 11), no switch expressions (14), no text blocks (15), no records and no `instanceof` patterns (16), no sealed types (17). Use plain classes with final fields, `Collections.unmodifiableList(Arrays.asList(...))`, classic `switch` and explicit casts.

## Build setup for Java 8 targets

- Gradle itself needs a recent JDK to run, but it can compile for 8 with a toolchain:
  ```kotlin
  java { toolchain.languageVersion.set(JavaLanguageVersion.of(8)) }
  ```
  Add the `org.gradle.toolchains.foojay-resolver-convention` plugin in `settings.gradle.kts` so Gradle can download JDK 8 when it is not installed. The alternative is a newer toolchain with `tasks.withType<JavaCompile> { options.release.set(8) }`. JDK 25 still compiles `--release 8` and prints an "obsolete option" warning, which is not an error; release 7 is gone.
- Maven: `<maven.compiler.source>1.8</maven.compiler.source>` and `<maven.compiler.target>1.8</maven.compiler.target>` (or `<maven.compiler.release>8</maven.compiler.release>` on JDK 9+).
- Libraries must also be Java 8 compatible. Many current releases are not (HikariCP 5+ needs 11, Caffeine 3 needs 11, newer Configurate and Cloud versions need 17). Use the last Java 8 line (HikariCP 4.x, Caffeine 2.x) and look up which one that is.

## Bukkit, Spigot and Paper artifacts

| Target | Artifact | Repository |
|---|---|---|
| Spigot, any version | `org.spigotmc:spigot-api:<mc>-R0.1-SNAPSHOT`, e.g. `1.12.2-R0.1-SNAPSHOT` | `https://hub.spigotmc.org/nexus/content/repositories/snapshots/`. Old versions depend on a `bungeecord-chat` snapshot that is no longer on Sonatype (`oss.sonatype.org` was shut down in 2025): add `https://repo.papermc.io/repository/maven-public/`, which serves old `spigot-api` and `bungeecord-chat` |
| Paper 1.12 to 1.16.5 | `com.destroystokyo.paper:paper-api:<mc>-R0.1-SNAPSHOT` | `https://repo.papermc.io/repository/maven-public/` |
| Paper 1.17 to 1.21.11 | `io.papermc.paper:paper-api:<mc>-R0.1-SNAPSHOT` | same |

The group id changed at 1.17. `io.papermc.paper:paper-api:1.16.5-R0.1-SNAPSHOT` does not exist.

A plugin that must run on Spigot and Paper compiles against `spigot-api` of its oldest version. Paper-only APIs are then reached by feature detection, or not at all.

## What exists since when (Bukkit/Spigot/Paper)

| API or feature | Since | Before that |
|---|---|---|
| `api-version` in plugin.yml | 1.13 | Leave it out. A plugin without it runs on 1.13+ in legacy-material mode |
| Flattened `Material` names, `BlockData`, `Tag`, `NamespacedKey`-based registries | 1.13 | Numeric ids and data values: `new ItemStack(Material.WOOL, 1, (short) 14)`, `MaterialData`, `block.getData()` |
| Brigadier in the vanilla server | 1.13 | String commands only |
| `PersistentDataContainer` (PDC) | 1.14 | NBT through a library (NBT-API, `de.tr7zw:item-nbt-api`, shaded and relocated), or your own UUID-keyed storage. Never lore or display names as data |
| `CustomModelData` (integer) | 1.14 | Durability-based models |
| `Inventory#getTitle()` removed | 1.14 | It exists up to 1.13.2. `InventoryView#getTitle()` exists on every version from 1.12. Identify menus by `InventoryHolder` on every version |
| Hex colours, `net.md_5.bungee.api.ChatColor.of("#rrggbb")` | 1.16 | 16 legacy colours |
| Adventure native in Paper (`Component`, `sendMessage(Component)`, `AsyncChatEvent`) | Paper 1.16.5 | `ChatColor` and `§` codes, BungeeCord chat components (`player.spigot().sendMessage`). `adventure-platform-bukkit` can be shaded, but the project is archived and no longer maintained |
| MiniMessage bundled in paper-api | Paper 1.18.2 | Shade `adventure-text-minimessage`, or use legacy codes |
| Mojang mappings for server internals, paperweight-userdev | 1.17 | Versioned NMS packages: `net.minecraft.server.v1_12_R1`, `org.bukkit.craftbukkit.v1_12_R1` |
| World height below 0 and above 255 | 1.18 | Y from 0 to 255 |
| Signed chat, chat previews | 1.19 | n/a |
| `paper-plugin.yml` (Paper plugins) | Paper 1.19.3 | `plugin.yml` only |
| Folia | 1.19.4 | n/a |
| Display entities, `Interaction` entities | 1.19.4 | Armor stands |
| Item data components replace item NBT | 1.20.5 | `ItemMeta` and NBT |
| Paper Brigadier command API (`LifecycleEvents.COMMANDS`) | Paper 1.20.6 | `plugin.yml` `commands:` + `CommandExecutor`/`TabCompleter`, or a command framework that supports the version |
| Paper Dialog API | Paper 1.21.7 | Inventory, anvil or sign input |

When the answer matters and you are not sure, check the Javadoc of the oldest supported version instead of trusting this table.

Below the version where the replacement exists, the old tool is the correct one and not "outdated": `ChatColor` on Spigot and on Paper below 1.16.5, the Metadata API below 1.14, `plugin.yml` commands below 1.20.6. `BukkitRunnable` and the Bukkit scheduler are fine everywhere except Folia. Once the oldest supported version has the replacement, prefer it.

## The Flattening (1.12 to 1.13)

1.13 renamed almost every material and removed numeric ids and data values. This is the hard line for plugins.

- Compiled against 1.12 without `api-version`: the server maps legacy names at runtime. That works but is slow on first use and lossy for some blocks.
- Compiled against 1.13+ with `api-version: 1.13`: modern names only. Constants such as `Material.WOOL` or `Material.SKULL_ITEM` no longer exist and throw `NoSuchFieldError`.
- One jar for both sides: look materials up by name at runtime (`Material.matchMaterial`, try the new name and then the old one), or use XSeries (`com.github.cryptomorin:XSeries`: `XMaterial`, `XSound`), shaded and relocated. Sounds and particles were renamed too (1.9 and 1.13).
- Updating a 1.12 plugin to 1.13+: replace every `MaterialData`/`getData()`/`setData(byte)` with `BlockData`, replace durability-as-data with the new materials, add `api-version`, and retest every item and block comparison.

## Supporting a range of versions in one plugin

Pick the cheapest strategy that works:

1. **API only, compiled against the oldest version.** Enough for most plugins. Newer features are guarded by feature detection, not version strings:
   ```java
   private static final boolean HAS_PDC = classExists("org.bukkit.persistence.PersistentDataContainer");
   ```
   Put code that touches a newer class in its own class, and only load that class when the check passes. Otherwise the JVM throws `NoClassDefFoundError` on old servers.
2. **Adapter modules.** A `common` module plus `v1_12`, `v1_13`, `v1_17`... modules behind one interface, chosen at startup. Needed for NMS or for APIs with different signatures.
3. **Separate jars per era.** The honest choice when the range crosses Java versions and the code differs a lot (for example 1.12 to 1.16 on Java 8, and 1.20.5+).

Parse versions without assumptions: `1.12.2`, `1.21.11` and `26.2` are all valid. Prefer `Bukkit.getBukkitVersion()` parsing over the NMS package name; the versioned CraftBukkit package is gone on modern Paper.

ViaVersion and ViaBackwards let other client versions join. They do not change which API the server offers.

## Forge on legacy versions

- **1.12.2** is still widely used for modpacks and is very different from modern Forge: MCP names, `@Mod(modid = ..., name = ..., version = ...)`, `mcmod.info`, `FMLPreInitializationEvent`/`FMLInitializationEvent`/`FMLPostInitializationEvent` handlers, `@SidedProxy`, registry events (`RegistryEvent.Register<Block>`), `@GameRegistry.ObjectHolder`, JSON models registered with `ModelLoader`, Java 8.
- The original ForgeGradle 2.3 for 1.12.2 is unsupported and only runs on a very old Gradle. Current 1.12.2 projects use community tooling such as RetroFuturaGradle. Some target the Cleanroom loader, which is still alpha and runs 1.12.2 on a modern Java (25 or newer) instead of Java 8. Look up the current template before generating a build file, and ask which loader the modpack uses.
- **1.13 to 1.16.5**: rewritten loader. `META-INF/mods.toml`, `@Mod("modid")`, mod event bus via `FMLJavaModLoadingContext`, `DeferredRegister`, capabilities, Java 8.
- **1.17+**: official Mojang names, Java 16 and then 17. NeoForge's first real release is for 1.20.2; a 1.20.1 build exists, but Forge is the usual choice there.
- A 1.12.2 mod and a 1.16+ mod share almost no code. Treat a port between them as a rewrite and say so.

## Other platforms

- **Fabric** starts at 1.14, **Quilt** (QSL) at 1.18.2. For 1.13.2 and older, including 1.12.2, there is the separate Legacy Fabric project with its own Loom add-on (`legacy-looming`); look up its template. Legacy Fabric projects use the remapping Loom (`net.fabricmc.fabric-loom-remap`, older alias `fabric-loom`) with Yarn or Mojang mappings and `modImplementation`. Fabric API module names and events changed often: check the version in use.
- **Velocity and BungeeCord** are proxies. One proxy plugin serves every backend version, and the proxy's own Java requirement applies, not the backend's.
- **Sponge**: API 7 is 1.12.2, API 8 is 1.16.5. They differ heavily (commands, data, text). Later API majors each belong to fixed Minecraft versions (API 12 is 1.20 to 1.21.1); see the Sponge section of `platforms.md`.
- **Minestom** only tracks recent Minecraft versions.
- **Datapacks** exist from 1.13. 1.12 only has advancements, functions, loot tables, recipes and structures in the world's `data` folder. Folder names were plural until 1.21 (`functions`, `recipes`, `loot_tables`).

## Things to tell the user

- Old server versions get no fixes. Paper only supports its latest version, and 1.7 to 1.18 servers were affected by the Log4j vulnerability of December 2021: they need the last build of that version and Mojang's mitigation. Mention this once when the user runs such a server; do not lecture.
- MockBukkit's maintained artifacts are for recent versions. Branches for old versions (1.12 to 1.20) exist and can be pulled through JitPack, but they get no fixes. For old targets, prefer keeping logic in plain classes and testing those with JUnit.
- Many current libraries and Gradle plugins dropped Java 8. Check before adding one.
