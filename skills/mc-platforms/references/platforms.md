# Platform reference

Version numbers below are examples only. Always confirm the current version before writing it into a build file.

## 26.x era at a glance (Minecraft 26.1+, 2026 onward)

- Versions are year-based: `26.1`, `26.1.2`, `26.2`, `26.3`, `26.4.1`. Mojang ships **unobfuscated** jars from 26.1, so all class, method and field names are Mojang's own names. There are no Spigot, Yarn or intermediary mappings for 26.x.
- **Java 25** is required for running the server and for compiling against paper-api 26.x and velocity-api 4. Target Java 21 for 1.20.5–1.21.11. Gradle needs 9.1 or newer to run on JDK 25.
- Paper hard-forked from Spigot at 1.21.4. Build Paper plugins against `paper-api`, not Spigot.
- Paper artifacts: `io.papermc.paper:paper-api:<mc>.build.<N>-<channel>`, e.g. `26.3.build.277-stable`. Pin a build, or use a range that keeps the `build` segment: Gradle `26.3.build.+`, Maven `[26.3.build,)`. A loose `26.1.+` can pull in a breaking hotfix.
  - `<mc>` is the full Minecraft version, patch included: `26.1.2.build.<N>`, `26.4.1.build.<N>`. There is no `26.1.build.<N>` for a `26.1.2` server.
  - The channel matters. A new Minecraft version starts with `-alpha` builds only, and `build.+` then resolves to alpha. For a release, pick the newest Minecraft version that has `-stable` builds unless the user wants the newest one.
  - Only Paper dropped `-R0.1-SNAPSHOT`. `spigot-api` still uses it on 26.x (`26.4-R0.1-SNAPSHOT`).
- `Bukkit.getBukkitVersion()` returns e.g. `26.2.build.126-stable` and `getMinecraftVersion()` returns `26.2`. Code that checks for a leading `1.` breaks.
- **Adventure 5** ships with Paper 26.2+, Velocity 4 and Minestom, and needs Java 21 or newer. Removed: `MessageType`, `sendMessage(Identity, …)` overloads, `ClickEvent#value()` (use `payload()`), `Style.of`, `TranslationRegistry` (use `TranslationStore`) and `PlainComponentSerializer` (use `PlainTextComponentSerializer`). `ClickEvent.Action` is no longer an enum. Nullness annotations are JSpecify. Never shade Adventure; `adventure-platform` is archived.
- Since JDK 23, `javac` runs annotation processors only when they are configured explicitly (Gradle `annotationProcessor(...)`, Maven `annotationProcessorPaths`) or with `-proc:full`. This affects Velocity's `@Plugin` processor and Lombok.
- `maven-shade-plugin` older than 3.6.1 cannot read Java 25 classes; use 3.6.1 or newer.
- If a Gradle build targets Java 21 while depending on 26.x APIs (which declare JVM 25), add `java { disableAutoTargetJvm() }`.

---

---

## Bukkit / Spigot

- Descriptor: `src/main/resources/plugin.yml` (`name`, `version`, `main`, `api-version`, `commands`, `permissions`, `depend`, `softdepend`, `loadbefore`).
- Main class extends `org.bukkit.plugin.java.JavaPlugin`; lifecycle `onLoad` → `onEnable` → `onDisable`.
- Maven repo: `https://hub.spigotmc.org/nexus/content/repositories/snapshots/`, artifact `org.spigotmc:spigot-api:<mc>-R0.1-SNAPSHOT` (Spigot kept this suffix on 26.x) (scope `provided` / `compileOnly`). Check the current version string for the target release.
- NMS on ≤1.21.11 requires a BuildTools-built `spigot` jar plus Mojang↔Spigot remapping (`specialsource-maven-plugin`). On 26.x the server is unobfuscated and there is no remapping. Discourage NMS unless it is needed.
- Paper no longer pulls Spigot changes (hard fork at 1.21.4). For servers running Paper, recommend paper-api.
- Threading: the world/entity/inventory API is main-thread only. Use `BukkitScheduler#runTaskAsynchronously` for I/O, then `runTask` to return to main thread.
- Chat: legacy `ChatColor` / `§` codes. `adventure-platform-bukkit` adds components but is archived and unmaintained; for Paper servers use paper-api instead.

## Paper (and forks: Purpur, Pufferfish)

- Repo: `https://repo.papermc.io/repository/maven-public/`.
  - 26.x: `io.papermc.paper:paper-api:26.x.build.<N>-stable` (see the era section). Java 25.
  - ≤1.21.11: `io.papermc.paper:paper-api:<mc>-R0.1-SNAPSHOT`. Java 21.
- Two plugin styles:
  - Bukkit-style `plugin.yml` (works on Spigot-forks too).
  - Paper plugins `paper-plugin.yml` with `bootstrapper`, `loader` (PluginLoader for runtime library downloads), dependency `load: BEFORE|AFTER`. Paper plugins cannot use `plugin.yml` `commands:`; register commands via the Lifecycle API (`LifecycleEvents.COMMANDS`) with Brigadier.
- Adventure (`net.kyori.adventure`) is native: `Component`, `MiniMessage`. Prefer over legacy strings.
- Useful Gradle plugins:
  - `io.papermc.paperweight.userdev` for server internals. It is Gradle-only, and only its latest version is supported. Use `paperweight.paperDevBundle("26.x.build.+")`.
  - `xyz.jpenilla.run-paper` (`./gradlew runServer`).
  - `com.gradleup.shadow` for shading.
- Remapping:
  - 26.1+: Paper's plugin remapper is removed. Ship the plain jar. `reobfJar` output fails on 26.x, and so do jars with Spigot or obfuscated names.
  - 1.20.5–1.21.11: Paper runs Mojang-mapped. Reobf is only needed for Spigot.
- Stable modern APIs (non-experimental in 26.2):
  - Brigadier commands via `LifecycleEvents.COMMANDS`.
  - Data components (`ItemStack#getData/setData`).
  - Dialogs (`Dialog.create`, `Audience#showDialog`, `PlayerCustomClickEvent`), in the Paper API from 1.21.7.
  - Configuration-phase connection events.
  - Registry API (still marked experimental; registry changes belong in a `PluginBootstrap`).
  - `AsyncChatEvent`, `getChunkAtAsync`, `teleportAsync`.
- Deprecated, so avoid it in new code:
  - Metadata API (deprecated for removal): use PDC instead.
  - `PlayerLoginEvent` (deprecated since 1.21.6): use `PlayerConnectionValidateLoginEvent`, available from 1.21.7, which fires twice and has no `Player`. `PlayerServerFullCheckEvent` covers the full-server bypass.
  - Sync `PlayerSpawnLocationEvent`: use `AsyncPlayerSpawnLocationEvent` (from 1.21.9).
  - Integer CustomModelData (deprecated since 1.21.5): use `setCustomModelDataComponent`.
  - `GameRule` constants: use the `GameRules` class. `GameRule` is a registry now.
  - Conversation API (deprecated for removal): use `AsyncChatEvent` or a Dialog.
  - `World#setPVP` (since 1.21.9): use the `GameRules.PVP` game rule.
  - Since 26.3: `PlayerAnimationEvent` → `PlayerArmSwingEvent`, `PotionBrewer` → `BrewingRecipe`, `PotionEffectTypeCategory` → `PotionEffectType.Category`.
  - `/reload`.
- `plugin.yml` commands and `BukkitScheduler` are NOT deprecated.
- Removed or renamed between 1.21.5 and 1.21.11, so these hit late 1.21.x plugins as well as 26.x ports (examples):
  - Material `CHAIN` → `IRON_CHAIN`.
  - `EntityType.POTION` → `SPLASH_POTION` / `LINGERING_POTION`.
  - `HIDE_TOOLTIP` → `TOOLTIP_DISPLAY`.
  - `RegistryFreezeEvent` → `RegistryComposeEvent`.
  - `MushroomCow` no longer extends `Cow`, and `MagmaCube` is no longer a `Slime` (26.2: both cube mobs share `AbstractCubeMob`).
  - 26.2: `BookMeta` no longer extends Adventure's `Book`; beds can no longer hold a PDC; the world upgrade to 26.2 is one-way.
  - paper-api no longer bundles json-simple.
- 26.x behavior changes:
  - World folders live at `world/dimensions/minecraft/<name>`. Use `World#getWorldFolder()`.
  - `new WorldCreator(name)` keys are `minecraft:<lowercase>`.
  - Each world has its own clock by default (26.1 added `ClockTimeSkipEvent`). `getTime()` returns 0 in the Nether, and `setFullTime` throws there.
  - `WorldInfo#getName` is obsolete; use the key.
  - Paper plans to merge the Bukkit, Spigot and Paper config files in 26.4. Plugins that read `bukkit.yml`, `spigot.yml` or the Paper configs directly may break.
  - Paper posts the API changes of every release at `papermc.io/news`. Read the post for the target version before porting.

## Folia

- Paper fork with regionized multithreading. Declare `folia-supported: true` in plugin.yml.
- There is NO single main thread. `Bukkit.getScheduler()` throws `UnsupportedOperationException`.
- Schedulers:
  - `Bukkit.getGlobalRegionScheduler()` – world-independent tasks (time, weather, global state).
  - `Bukkit.getRegionScheduler().run(plugin, location, task)` – blocks/chunks at a location.
  - `entity.getScheduler().run(plugin, task, retired)` – follows an entity across regions.
  - `Bukkit.getAsyncScheduler()` – off-thread work.
- Use `teleportAsync`. Never touch an entity or block from another region's thread. Use `Bukkit.isOwnedByCurrentRegion(...)` to check.
- For dual Paper/Folia support, abstract scheduling behind an interface or use a library (e.g. FoliaLib, UniversalScheduler).

## Velocity

- Proxy: no worlds, no blocks. Artifact `com.velocitypowered:velocity-api` from the PaperMC repo. Add it as `compileOnly` AND `annotationProcessor`.
  - Velocity 4.x needs Java 25 and ships Adventure 5. The API artifact is `velocity-api:<4.x.y>-SNAPSHOT` for the released version (look up the current one), used for both `compileOnly` and `annotationProcessor`.
  - Velocity 3.4 needed Java 17.
- Main class annotated `@Plugin(id = "lowercase-id", name, version, authors, dependencies = @Dependency(id=...))`. `velocity-plugin.json` is generated from it.
- Use Guice constructor injection: `@Inject ProxyServer server, Logger logger, @DataDirectory Path dataDir`.
- Velocity 3.5.1+/4 uses **Guice 7**, so import `com.google.inject.Inject`. `javax.inject.Inject` no longer compiles, and old jars fail with `Guice/MissingConstructor`.
- Velocity 4 API classpath: Guava 33, SnakeYAML 2, Gson 2.x, Guice 7, Configurate 4.2. The proxy internals (`velocity-proxy`) are not published to Maven.
- Initialize in `@Subscribe public void onProxyInitialization(ProxyInitializeEvent e)`.
- Events are async-capable; use `EventTask` / `continuation` for async handlers. Commands via `BrigadierCommand`, `SimpleCommand`, `RawCommand`.
- Plugin messaging: register `MinecraftChannelIdentifier`, handle `PluginMessageEvent`, set result `forward()`/`handled()`.

## BungeeCord / Waterfall

- Waterfall is end-of-life; recommend Velocity for new projects but support existing code.
- Descriptor `bungee.yml` (`name`, `main`, `version`, `depends`). Main extends `net.md_5.bungee.api.plugin.Plugin`.
- Listeners implement `Listener`, methods `@EventHandler`. Commands extend `Command`.
- Scheduler `getProxy().getScheduler()`; events fire on Netty/async threads, so guard shared state.

## Fabric / Quilt

- **26.1+ (unobfuscated)**:
  - Gradle plugin id `net.fabricmc.fabric-loom`, a non-remapping Loom. Use a current Loom with Gradle 9.4+ running on Java 25.
  - **No `mappings` line.** Mojang names only. Yarn is no longer supported.
  - Use `implementation`/`compileOnly`, not `modImplementation`/`modCompileOnly`.
  - Use `jar`, not `remapJar`.
  - Depend on mod id `fabric-api`, not `fabric`.
  - Fabric API names now follow Mojang names, e.g. `ItemGroupEvents` → `CreativeModeTabEvents`.
  - `HudRenderCallback` is removed; use `HudElementRegistry`.
  - `fabric-convention-tags-v1` and `fabric-loot-api-v2` are removed.
  - There are new block and item use events; check the Fabric API docs for the current class names.
  - Mods from 1.21.11 or older must at least be recompiled.
- **≤1.21.11**: Gradle plugin `net.fabricmc.fabric-loom-remap` (the bare id `fabric-loom` is the older alias and still works there). Neither is valid on 26.x. Use the `mappings` line (`loom.officialMojangMappings()` or Yarn), `modImplementation` and `remapJar`. Migrate Yarn → Mojang names on 1.21.11 BEFORE porting to 26.1.
- `fabric.mod.json` with `entrypoints` (`main`, `client`, `server`), `mixins`, `depends`.
- Entrypoints implement `ModInitializer`, `ClientModInitializer`, `DedicatedServerModInitializer`.
- Fabric API supplies events (`ServerTickEvents`, `CommandRegistrationCallback`, `UseBlockCallback`…). Prefer events over mixins; use mixins only when no event exists.
- Mixins: keep injections narrow, prefer `@Inject`/`@ModifyExpressionValue` (MixinExtras) over `@Overwrite`/`@Redirect` to stay compatible with other mods. Client-only classes must never load on a dedicated server (`@Environment(EnvType.CLIENT)`, separate client source set via `splitEnvironmentSourceSets()`).
- Mappings (≤1.21.11 only): Yarn or official Mojang mappings. Stay consistent across the project. IntelliJ IDEA 2025.3+ is needed for mixins on 26.x.
- Quilt: `quilt.mod.json`, mostly Fabric-compatible. Quilt is low-activity now: Quilt Mappings was discontinued in February 2026, and on 26.x Quilt mods use the plain Fabric API. For a new mod, target Fabric unless the user asks for Quilt.

## NeoForge

- Gradle plugin `net.neoforged.moddev` (ModDevGradle). Metadata `src/main/resources/META-INF/neoforge.mods.toml` (often generated from `templates/`).
- NeoForge's first real release is for Minecraft 1.20.2 (a 1.20.1 build exists). 26.x needs Java 25 and a current Gradle (9.1 or newer at the 26.1 release).
- Versioning since 26.1 has four parts: `26.1.0.10-beta` means MC 26.1, hotfix 0, NeoForge release 10, beta channel. Older versions used `21.x.y` for MC 1.21.x. 26.1 is expected to replace 1.21.1 as the main stable modding version. Read the NeoForge release blog/primer for each target version.
- In 1.21.11, Mojang renamed `ResourceLocation` → `Identifier`.
- Main class `@Mod("modid")`, constructor receives `IEventBus modEventBus` and `ModContainer`.
- Registration via `DeferredRegister` (`DeferredRegister.Blocks`, `.Items`) registered on mod event bus.
- Two buses: mod bus (lifecycle, registration, `FMLCommonSetupEvent`) and `NeoForge.EVENT_BUS` (gameplay). `@EventBusSubscriber` for static listeners.
- Networking: payloads registered in `RegisterPayloadHandlersEvent` with `StreamCodec`.
- Side safety: client code under `Dist.CLIENT` only.

## Forge (MinecraftForge)

- ForgeGradle, `META-INF/mods.toml`, `@Mod`, `DeferredRegister`, `MinecraftForge.EVENT_BUS` vs `FMLJavaModLoadingContext` mod bus.
- Forge is still released for current versions. Versions read `<mc>-<forge>`, e.g. `26.1-62.0.1`. From 26.1 (Forge 62) the game is unobfuscated, Java 25 is required and the MDK uses ForgeGradle 7. Start from the MDK of the exact version.
- Forge 1.12.2 and 1.13 to 1.16.5 are different worlds: see `legacy.md`.
- For new projects on modern versions, mention NeoForge as the actively community-driven alternative; still support Forge projects fully.

## Multi-loader (Architectury / MultiLoader-Template)

- `common` module with vanilla-only code, loader modules (`fabric`, `neoforge`, `forge`) for entrypoints and platform hooks. Use service loaders or Architectury `@ExpectPlatform` for platform calls.
- Architectury has a 26.x line for Fabric and NeoForge. Check whether it covers Forge before promising a three-loader setup.

## Minestom

- Not a plugin platform: a from-scratch server library. You write the server. Artifact `net.minestom:minestom` on Maven Central, versioned `<yyyy.MM.dd><optional letter>-<mc>`, e.g. `2026.12.05a-26.2`. Branches exist for older MC versions, e.g. `-1.21.11`. Java 25 for 26.x builds.
- Recent changes:
  - Adventure 5.
  - `InstanceContainer` defaults to a no-op chunk loader; it no longer auto-loads `./world`.
  - Strongly typed `GameRule`.
  - Per-world clocks.
- Bootstrap: `MinecraftServer server = MinecraftServer.init(); ... server.start("0.0.0.0", 25565);`
- No vanilla gameplay by default: create `InstanceContainer` via `MinecraftServer.getInstanceManager().createInstanceContainer()`, set a `ChunkGenerator`/`Generator`, handle `AsyncPlayerConfigurationEvent` to set spawning instance and `player.setRespawnPoint`.
- Events: `MinecraftServer.getGlobalEventHandler()`, `EventNode` trees with filters; scheduler `MinecraftServer.getSchedulerManager()`.
- Threading: instances/chunks are ticked in thread groups; use `acquirable` API or schedule on the owning tick thread when touching entities from other threads.
- Extensions system was removed; modularize with your own code or libraries. Auth: `Auth.Online`/`Auth.Velocity(secret)`/`Auth.Bungee` passed to `init`, depending on version; check current API.

## Sponge

- SpongeAPI with `@Plugin("id")`, `META-INF/sponge_plugins.json` (generated by SpongeGradle), lifecycle events like `ConstructPluginEvent`, `StartingEngineEvent`, `RegisterCommandEvent`. Data API with `Keys`.
- Each API major belongs to fixed Minecraft versions: API 7 is 1.12.2, API 8 is 1.16.5, API 12 is 1.20 to 1.21.1, API 13 is 1.21.2 and 1.21.3, API 14 is 1.21.4, API 17 is 1.21.9/1.21.10. API 7 and API 8+ differ heavily. Look up the API version for the target (`docs.spongepowered.org`, plugin API versions page).
- Sponge publishes builds for 26.x, but check the downloads page for their state before promising 26.x support.

---

## Cross-platform libraries worth knowing

- Adventure / MiniMessage – text components.
- Cloud (Incendo), Lamp, ACF – command frameworks. Cloud 2 lives at `org.incendo:cloud-core` plus platform modules such as `cloud-paper`; the 1.x `cloud.commandframework` coordinates are old.
- Configurate (SpongePowered), BoostedYAML – configs.
- HikariCP – DB pooling (always async).
- bStats – metrics (Bukkit, Bungee, Velocity, Sponge).
- PacketEvents (`com.github.retrooper:packetevents-spigot` / `-velocity`, repo `https://repo.codemc.io/repository/maven-releases/`), ProtocolLib – packets. ProtocolLib coordinates are `net.dmulloy2:ProtocolLib` since 5.4.0; it was `com.comphenix.protocol`.
- MockBukkit – unit testing for Bukkit/Paper. Use `org.mockbukkit.mockbukkit:mockbukkit-v<mc>`, e.g. `mockbukkit-v26.3`. It trails Paper by a version, so check that an artifact for the target exists.
- WorldEdit 7.4.4+ / FAWE 2.15.3+ support 26.2. Multiverse-Core 5 API: `org.mvplugins.multiverse.core`, `MultiverseCoreApi.get()`.
