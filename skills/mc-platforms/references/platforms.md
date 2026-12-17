# Platform reference

Version numbers below are examples only. Always confirm the current version before writing it into a build file.

## 26.x era at a glance (Minecraft 26.1+, 2026 onward)

- Versions are year-based: `26.1`, `26.1.2`, `26.2`, `26.3`. Mojang ships **unobfuscated** jars from 26.1, so all class, method and field names are Mojang's own names. There are no Spigot, Yarn or intermediary mappings for 26.x.
- **Java 25** is required for running the server and for compiling against paper-api 26.x and velocity-api 4. Target Java 21 for 1.20.5–1.21.11.
- Paper hard-forked from Spigot at 1.21.4. Build Paper plugins against `paper-api`, not Spigot.
- Paper artifacts: `io.papermc.paper:paper-api:26.2.build.<N>-stable` (also `-beta`, `-alpha` channels). Pin a build, or use a range that keeps the `build` segment: Gradle `26.2.build.+`, Maven `[26.2.build,)`. A loose `26.1.+` can pull in a breaking hotfix. The `-R0.1-SNAPSHOT` suffix is gone.
- `Bukkit.getBukkitVersion()` returns e.g. `26.2.build.126-stable` and `getMinecraftVersion()` returns `26.2`. Code that checks for a leading `1.` breaks.
- **Adventure 5** ships with Paper 26.2+, Velocity 4 and Minestom. Removed: `MessageType`, `sendMessage(Identity, …)` overloads, `ClickEvent#value()` (use `payload()`), `Style.of`, `TranslationRegistry` (use `TranslationStore`) and `PlainComponentSerializer` (use `PlainTextComponentSerializer`). `ClickEvent.Action` is no longer an enum. Nullness annotations are JSpecify. Never shade Adventure; `adventure-platform` is archived.
- Since JDK 23, `javac` runs annotation processors only when they are configured explicitly (Gradle `annotationProcessor(...)`, Maven `annotationProcessorPaths`) or with `-proc:full`. This affects Velocity's `@Plugin` processor and Lombok.
- `maven-shade-plugin` older than 3.6.1 cannot read Java 25 classes.
- If a Gradle build targets Java 21 while depending on 26.x APIs (which declare JVM 25), add `java { disableAutoTargetJvm() }`.

---

---

## Bukkit / Spigot

- Descriptor: `src/main/resources/plugin.yml` (`name`, `version`, `main`, `api-version`, `commands`, `permissions`, `depend`, `softdepend`, `loadbefore`).
- Main class extends `org.bukkit.plugin.java.JavaPlugin`; lifecycle `onLoad` → `onEnable` → `onDisable`.
- Maven repo: `https://hub.spigotmc.org/nexus/content/repositories/snapshots/`, artifact `org.spigotmc:spigot-api:<version>` (scope `provided` / `compileOnly`). Check the current version string for the target release.
- NMS on ≤1.21.11 requires a BuildTools-built `spigot` jar plus Mojang↔Spigot remapping (`specialsource-maven-plugin`). On 26.x the server is unobfuscated and there is no remapping. Discourage NMS unless it is needed.
- Paper no longer pulls Spigot changes (hard fork at 1.21.4). For servers running Paper, recommend paper-api.
- Threading: the world/entity/inventory API is main-thread only. Use `BukkitScheduler#runTaskAsynchronously` for I/O, then `runTask` to return to main thread.
- Chat: legacy `ChatColor` / `§` codes; recommend `adventure-platform-bukkit` for components.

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
  - Dialogs (`Dialog.create`, `Audience#showDialog`, `PlayerCustomClickEvent`).
  - Configuration-phase connection events.
  - Registry API.
  - `AsyncChatEvent`, `getChunkAtAsync`, `teleportAsync`.
- Deprecated, so avoid it in new code:
  - Metadata API: use PDC instead.
  - `PlayerLoginEvent`: use `PlayerConnectionValidateLoginEvent`, which fires twice and has no `Player`.
  - Sync `PlayerSpawnLocationEvent`: use the async one.
  - Integer CustomModelData: use `setCustomModelDataComponent`.
  - `GameRule` constants: use the `GameRules` class.
  - Conversation API.
  - `World#setPVP`.
  - `/reload`.
- `plugin.yml` commands and `BukkitScheduler` are NOT deprecated.
- Removed or renamed since 1.21.4 (examples):
  - Material `CHAIN` → `IRON_CHAIN`.
  - `EntityType.POTION` → `SPLASH_POTION` / `LINGERING_POTION`.
  - `HIDE_TOOLTIP` → `TOOLTIP_DISPLAY`.
  - `RegistryFreezeEvent` → `RegistryComposeEvent`.
  - `MushroomCow` no longer extends `Cow`, and `MagmaCube` is no longer a `Slime`.
  - paper-api no longer bundles json-simple.
- 26.x behavior changes:
  - World folders live at `world/dimensions/minecraft/<name>`. Use `World#getWorldFolder()`.
  - `new WorldCreator(name)` keys are `minecraft:<lowercase>`.
  - Each world has its own clock. `getTime()` returns 0 in the Nether, and `setFullTime` throws there.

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
  - Velocity 4.x (`4.x.y-SNAPSHOT`) needs Java 25 and ships Adventure 5.
  - Velocity 3.4 needed Java 17.
- Main class annotated `@Plugin(id = "lowercase-id", name, version, authors, dependencies = @Dependency(id=...))`. `velocity-plugin.json` is generated from it.
- Use Guice constructor injection: `@Inject ProxyServer server, Logger logger, @DataDirectory Path dataDir`.
- Velocity 3.5.1+/4 uses **Guice 7**, so import `com.google.inject.Inject`. `javax.inject.Inject` no longer compiles, and old jars fail with `Guice/MissingConstructor`.
- Velocity 4 API classpath: Guava 33, SnakeYAML 2, Gson 2.14, Configurate 4.2. The proxy internals (`velocity-proxy`) are not published to Maven.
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
  - New `BlockEvents`/`ItemEvents` use callbacks.
  - Mods from 1.21.11 or older must at least be recompiled.
- **≤1.21.11**: Gradle plugin `fabric-loom` (later `net.fabricmc.fabric-loom-remap`). Use the `mappings` line (`loom.officialMojangMappings()` or Yarn), `modImplementation` and `remapJar`. Migrate Yarn → Mojang names on 1.21.11 BEFORE porting to 26.1.
- `fabric.mod.json` with `entrypoints` (`main`, `client`, `server`), `mixins`, `depends`.
- Entrypoints implement `ModInitializer`, `ClientModInitializer`, `DedicatedServerModInitializer`.
- Fabric API supplies events (`ServerTickEvents`, `CommandRegistrationCallback`, `UseBlockCallback`…). Prefer events over mixins; use mixins only when no event exists.
- Mixins: keep injections narrow, prefer `@Inject`/`@ModifyExpressionValue` (MixinExtras) over `@Overwrite`/`@Redirect` to stay compatible with other mods. Client-only classes must never load on a dedicated server (`@Environment(EnvType.CLIENT)`, separate client source set via `splitEnvironmentSourceSets()`).
- Mappings (≤1.21.11 only): Yarn or official Mojang mappings. Stay consistent across the project. IntelliJ IDEA 2025.3+ is needed for mixins on 26.x.
- Quilt: `quilt.mod.json`, Quilt Standard Libraries; mostly Fabric-compatible.

## NeoForge

- Gradle plugin `net.neoforged.moddev` (ModDevGradle). Metadata `src/main/resources/META-INF/neoforge.mods.toml` (often generated from `templates/`).
- Versioning since 26.1 has four parts: `26.1.0.10-beta` means MC 26.1, hotfix 0, NeoForge release 10, beta channel. Older versions used `21.x.y` for MC 1.21.x. 26.1 is expected to replace 1.21.1 as the main stable modding version. Read the NeoForge release blog/primer for each target version.
- In 1.21.11, Mojang renamed `ResourceLocation` → `Identifier`.
- Main class `@Mod("modid")`, constructor receives `IEventBus modEventBus` and `ModContainer`.
- Registration via `DeferredRegister` (`DeferredRegister.Blocks`, `.Items`) registered on mod event bus.
- Two buses: mod bus (lifecycle, registration, `FMLCommonSetupEvent`) and `NeoForge.EVENT_BUS` (gameplay). `@EventBusSubscriber` for static listeners.
- Networking: payloads registered in `RegisterPayloadHandlersEvent` with `StreamCodec`.
- Side safety: client code under `Dist.CLIENT` only.

## Forge (MinecraftForge)

- ForgeGradle, `META-INF/mods.toml`, `@Mod`, `DeferredRegister`, `MinecraftForge.EVENT_BUS` vs `FMLJavaModLoadingContext` mod bus.
- For new projects on modern versions, mention NeoForge as the actively community-driven alternative; still support Forge projects fully.

## Multi-loader (Architectury / MultiLoader-Template)

- `common` module with vanilla-only code, loader modules (`fabric`, `neoforge`, `forge`) for entrypoints and platform hooks. Use service loaders or Architectury `@ExpectPlatform` for platform calls.

## Minestom

- Not a plugin platform: a from-scratch server library. You write the server. Artifact `net.minestom:minestom`, versioned `<date>-<mc>`, e.g. `2026.10.07-26.2`. Branches exist for older MC versions, e.g. `-1.21.11`. Java 25 for 26.x builds.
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

---

## Cross-platform libraries worth knowing

- Adventure / MiniMessage – text components.
- Cloud (Incendo), Lamp, ACF – command frameworks.
- Configurate (SpongePowered), BoostedYAML – configs.
- HikariCP – DB pooling (always async).
- bStats – metrics (Bukkit, Bungee, Velocity, Sponge).
- PacketEvents, ProtocolLib – packets. ProtocolLib coordinates are `net.dmulloy2:ProtocolLib` since 5.4.0; it was `com.comphenix.protocol`.
- MockBukkit – unit testing for Bukkit/Paper. Use `org.mockbukkit.mockbukkit:mockbukkit-v<mc>`, e.g. `mockbukkit-v26.2`.
- WorldEdit 7.4.4+ / FAWE 2.15.3+ support 26.2. Multiverse-Core 5 API: `org.mvplugins.multiverse.core`, `MultiverseCoreApi.get()`.
