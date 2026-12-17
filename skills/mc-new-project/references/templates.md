# Project templates

Replace `<...>` values. Replace every `VERSION` with a looked-up current version. Templates default to the **26.x era** (Java 25). Era differences are noted inline. For a 1.21.x target, use Java 21 and the legacy notes.

---

## Paper (Gradle Kotlin DSL, Bukkit-style plugin.yml)

`build.gradle.kts`
```kotlin
plugins {
    java
    id("com.gradleup.shadow") version "VERSION"
    id("xyz.jpenilla.run-paper") version "VERSION"
}

group = "<group>"
version = "0.1.0"

repositories {
    mavenCentral()
    maven("https://repo.papermc.io/repository/maven-public/")
}

dependencies {
    compileOnly("io.papermc.paper:paper-api:<mc>.build.+")   // e.g. 26.2.build.+ ; 1.21.x: "<mc>-R0.1-SNAPSHOT"
}

java { toolchain.languageVersion.set(JavaLanguageVersion.of(25)) }   // 1.20.5–1.21.11: 21

tasks {
    processResources {
        val props = mapOf("version" to project.version)
        inputs.properties(props)
        filesMatching("plugin.yml") { expand(props) }
    }
    shadowJar {
        archiveClassifier.set("")
        // relocate("org.bstats", "<group>.libs.bstats")
    }
    build { dependsOn(shadowJar) }
    runServer { minecraftVersion("<mc>") }
}
```

`src/main/resources/plugin.yml`
```yaml
name: <Name>
version: '${version}'
main: <group>.<Name>Plugin
api-version: '<major.minor>'
authors: [<author>]
description: <description>
# folia-supported: true
```

Main class
```java
public final class <Name>Plugin extends JavaPlugin {
    @Override public void onEnable() {
        saveDefaultConfig();
        getServer().getPluginManager().registerEvents(new JoinListener(this), this);
    }
    @Override public void onDisable() { }
}
```

## Paper plugin (paper-plugin.yml): commands via Lifecycle API

```yaml
name: <Name>
version: '${version}'
main: <group>.<Name>Plugin
api-version: '<major.minor>'
bootstrapper: <group>.<Name>Bootstrap   # optional
loader: <group>.<Name>Loader            # optional, runtime libraries
dependencies:
  server: {}
```
```java
getLifecycleManager().registerEventHandler(LifecycleEvents.COMMANDS, event ->
    event.registrar().register(Commands.literal("hello")
        .executes(ctx -> { ctx.getSource().getSender().sendRichMessage("<green>Hello!"); return Command.SINGLE_SUCCESS; })
        .build(), "Says hello"));
```

## Spigot (Maven)

Use `org.spigotmc:spigot-api` with `<scope>provided</scope>`, repo `https://hub.spigotmc.org/nexus/content/repositories/snapshots/`, `maven-shade-plugin` with relocations, resource filtering for `${project.version}` in plugin.yml.

## Velocity (4.x, Java 25)

```kotlin
plugins { java; id("com.gradleup.shadow") version "VERSION"; id("xyz.jpenilla.run-velocity") version "VERSION" }
repositories { mavenCentral(); maven("https://repo.papermc.io/repository/maven-public/") }
dependencies {
    compileOnly("com.velocitypowered:velocity-api:VERSION")
    annotationProcessor("com.velocitypowered:velocity-api:VERSION")
}
```
```java
@Plugin(id = "<id>", name = "<Name>", version = BuildConstants.VERSION, authors = {"<author>"})
public final class <Name>Plugin {
    private final ProxyServer server; private final Logger logger; private final Path dataDir;
    @Inject // com.google.inject.Inject (Guice 7), NOT javax.inject
    public <Name>Plugin(ProxyServer server, Logger logger, @DataDirectory Path dataDir) {
        this.server = server; this.logger = logger; this.dataDir = dataDir;
    }
    @Subscribe public void onInit(ProxyInitializeEvent e) { /* register commands & listeners */ }
}
```
Generate `BuildConstants` from a template source set (`blossom` plugin or a `generateTemplates` task) so the version is not duplicated.

## BungeeCord

`bungee.yml` with `name`, `main`, `version: ${version}`, `author`; main extends `Plugin`; dependency `net.md-5:bungeecord-api:VERSION` (repo `https://oss.sonatype.org/content/repositories/snapshots`). Suggest Velocity for new networks.

## Fabric

Start from the official template generator (`fabricmc.net/develop/template`) when possible.

**26.x (unobfuscated):**
```kotlin
plugins { id("net.fabricmc.fabric-loom") version "VERSION" }   // Gradle 9.4+, Java 25
dependencies {
    minecraft("com.mojang:minecraft:<mc>")
    // no mappings line: 26.x is unobfuscated
    implementation("net.fabricmc:fabric-loader:VERSION")
    implementation("net.fabricmc.fabric-api:fabric-api:VERSION")
}
loom { splitEnvironmentSourceSets(); mods { create("<modid>") { sourceSet(sourceSets["main"]); sourceSet(sourceSets["client"]) } } }
// distributable: the plain `jar` output (there is no remapJar)
```

**≤1.21.11 (legacy):** plugin `fabric-loom`, `mappings(loom.officialMojangMappings())`, `modImplementation(...)`, distribute `remapJar`.

`fabric.mod.json`: `schemaVersion: 1`, `id`, `version: "${version}"`, `entrypoints.main`, `entrypoints.client`, `mixins`, `depends` (`fabricloader`, `minecraft`, `java`, `fabric-api`; not `fabric`).

## NeoForge

Start from the NeoForge MDK (ModDevGradle) for the exact MC version. Since 26.1, NeoForge versions have four parts, e.g. `26.1.0.10-beta`. Key pieces: `plugins { id("net.neoforged.moddev") version "VERSION" }`, `neoForge { version = "VERSION"; runs { client(); server() } }`, `@Mod(MODID)` main class with `DeferredRegister`, `neoforge.mods.toml` template.

## Forge

Start from the Forge MDK for the target version (ForgeGradle). `@Mod`, `mods.toml`, `DeferredRegister`.

## Minestom

```kotlin
plugins { java; application; id("com.gradleup.shadow") version "VERSION" }
repositories { mavenCentral() }
dependencies { implementation("net.minestom:minestom:VERSION") }
java { toolchain.languageVersion.set(JavaLanguageVersion.of(25)) } // version format <date>-<mc>, e.g. 2026.10.07-26.2
application { mainClass.set("<group>.Main") }
```
```java
public final class Main {
    public static void main(String[] args) {
        MinecraftServer server = MinecraftServer.init();
        InstanceContainer world = MinecraftServer.getInstanceManager().createInstanceContainer();
        world.setGenerator(unit -> unit.modifier().fillHeight(0, 40, Block.GRASS_BLOCK));
        MinecraftServer.getGlobalEventHandler().addListener(AsyncPlayerConfigurationEvent.class, e -> {
            e.setSpawningInstance(world);
            e.getPlayer().setRespawnPoint(new Pos(0, 42, 0));
        });
        server.start("0.0.0.0", 25565);
    }
}
```
Verify `init` / auth signature against the current Minestom release.

## Sponge

SpongeGradle `org.spongepowered.gradle.plugin`, `sponge { apiVersion(...); plugin("<id>") { ... } }`, main class `@Plugin("<id>")` with `@Listener` on `ConstructPluginEvent`.

---

## GitHub Actions build (all Gradle projects)

```yaml
name: Build
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: '25' }   # 21 for 1.20.5–1.21.11
      - uses: gradle/actions/setup-gradle@v4
      - run: ./gradlew build
      - uses: actions/upload-artifact@v4
        with: { name: jar, path: build/libs/*.jar }
```
