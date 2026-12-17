# Porting from 1.21.x to the 26.x era

The biggest discontinuity in Minecraft tooling in years. Work through the section for the platform, build after every step, and fix errors from the top.

## All platforms
1. Install JDK 25. Set the toolchain to 25 and the CI `java-version: '25'`.
2. Update Gradle (9.1 or newer for JDK 25; Fabric Loom wants 9.4+) and the build plugins: shadow, run-paper, Loom, ModDevGradle.
3. Remove every version check that assumes a leading `1.`. Prefer feature detection.
4. Replace Adventure 4-only APIs. See `mc-platforms/references/platforms.md` → 26.x era.
5. Re-test anything with world folders, world time and packets. Packet indexes and the time packet changed.
6. Bump your plugin's MAJOR version if config, data or API compatibility changes. Otherwise bump MINOR, and state "26.x only" or the supported range clearly on Modrinth/Hangar.

## Paper / Folia / Purpur
- [ ] `paper-api:<mc>-R0.1-SNAPSHOT` → `paper-api:<mc>.build.+` (or a pinned `<mc>.build.N-stable`). `<mc>` is the full version including the patch (`26.1.2`), and `build.+` takes alpha builds when no stable build exists yet.
- [ ] `api-version: '26.x'` in plugin.yml / paper-plugin.yml.
- [ ] Remove `reobfJar` / reobf configuration. Ship the plain jar. Paper's plugin remapper is gone.
- [ ] Any NMS/reflection code: rebuild with paperweight-userdev (`paperDevBundle("26.x.build.+")`) using Mojang names. Spigot or obfuscated names fail at runtime.
- [ ] Renamed constants: `CHAIN` → `IRON_CHAIN`, `EntityType.POTION` → `SPLASH_POTION`/`LINGERING_POTION`, `HIDE_TOOLTIP` → `TOOLTIP_DISPLAY`, `RegistryFreezeEvent` → `RegistryComposeEvent`, GameRule constants → `GameRules`. Most of these already changed between 1.21.5 and 1.21.11. Paper's load-time rewriter patches many of them in old jars based on `api-version`, but fix the source anyway.
- [ ] Deprecations worth fixing now: Metadata API → PDC, `PlayerLoginEvent` → `PlayerConnectionValidateLoginEvent`, integer CustomModelData → the component.
- [ ] json-simple is no longer provided. Use Gson.
- [ ] World paths: `World#getWorldFolder()`. Worlds may have no clock, so handle `getTime() == 0` and do not call `setFullTime` there.
- [ ] Check third-party API versions: ProtocolLib (`net.dmulloy2`), Multiverse-Core 5, WorldEdit 7.4.4+, DiscordSRV, PlaceholderAPI.
- [ ] MockBukkit → `mockbukkit-v26.x` (check that one exists for the target; it trails Paper).
- [ ] Read the Paper release posts (`papermc.io/news`) for every version you cross: 26.2 and 26.3 each changed and deprecated API.
- [ ] Decide on Spigot support. Paper hard-forked at 1.21.4, so supporting both means testing both.

## Velocity
- [ ] `velocity-api` 4.x, Java 25.
- [ ] `javax.inject.Inject` → `com.google.inject.Inject` (Guice 7).
- [ ] Explicit `annotationProcessor` for velocity-api (JDK 23+ no longer auto-runs processors).
- [ ] Adventure 5 changes. SnakeYAML 2 API changes if you use it directly.

## Fabric
1. **On 1.21.11 first**, migrate Yarn → Mojang mappings: `mappings loom.officialMojangMappings()` plus Loom's migrate task or the IntelliJ migration map from Fabric Docs. Commit.
2. Then switch to 26.x:
   - [ ] Plugin `net.fabricmc.fabric-loom`. Delete the `mappings` line.
   - [ ] `modImplementation`/`modCompileOnly`/`modRuntimeOnly` → `implementation`/`compileOnly`/`runtimeOnly`.
   - [ ] `remapJar` → `jar` (publishing tasks too).
   - [ ] `fabric.mod.json`: depend on `fabric-api`, not `fabric`. `java: ">=25"`. Update the `minecraft` range.
   - [ ] Fabric API renames to Mojang names (e.g. `ItemGroupEvents` → `CreativeModeTabEvents`). `HudRenderCallback` → `HudElementRegistry`. `ColorProviderRegistry` → `BlockColorRegistry`. Recipe serializers → `MapCodec` + `StreamCodec`. Trades are data-driven, so drop `TradeOfferHelper`.
   - [ ] `ItemStack` can't be created before a world loads, so many APIs now return `ItemStackTemplate`.
   - [ ] Re-check every mixin target. Names now match the runtime.

## NeoForge
- [ ] MDK/ModDevGradle for 26.1, version `26.1.0.x`.
- [ ] Read every NeoForge release primer between your version and 26.1 (21.2, 21.4, 21.5, 21.6, 21.9, 21.11, 26.1).
- [ ] `ResourceLocation` → `Identifier` (renamed in 1.21.11).

## Minestom
- [ ] Version `<date>-26.x`. Adventure 5. `InstanceContainer` no longer auto-loads `./world`, so set a chunk loader explicitly. Typed `GameRule`. World clocks.

## Multi-version support
If you must support both 1.21.x and 26.x, you need two build variants (different Java, different API artifacts, Fabric remap vs non-remap). Use a multi-module project with a shared `common` module, or ship separate jars per era. Label them clearly in releases (`myplugin-2.0.0-mc26.2.jar`).
