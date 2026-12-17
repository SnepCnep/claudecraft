# Lint rules

`mc-lint` has 40 rules. This page is generated from `mc-lint.py --list-rules` with `python3 tests/gen-lint-docs.py`.

Many rules only apply to certain platforms or Minecraft versions. The script works that out from your build files: which platform, which Minecraft version you compile against, and which Java version the build targets. A 1.12.2 plugin is not told to stop using `ChatColor`, and a 26.x plugin is not told that records are too new.

## Code rules (Java and Kotlin)

| Rule | What it flags |
|---|---|
| `MC001` | empty catch block swallows the error; log it with the plugin logger |
| `MC002` | printStackTrace(): use getLogger()/SLF4J logger with the exception |
| `MC003` | legacy ChatColor/§ codes on an Adventure platform; use Component/MiniMessage |
| `MC004` | Bukkit scheduler in a folia-supported plugin; use Global/Region/Entity/Async schedulers |
| `MC005` | javax.inject on Velocity: Guice 7 (Velocity 3.5.1+/4) needs com.google.inject.Inject |
| `MC006` | Thread.sleep in plugin code can freeze the server thread; schedule a delayed task |
| `MC007` | raw new Thread(): use the platform scheduler or an executor shut down on disable |
| `MC008` | SQL built by string concatenation (injection risk); use PreparedStatement parameters |
| `MC009` | collection keyed by Player/Entity/World leaks memory; key by UUID and clean up on quit/unload |
| `MC010` | version parsing assumes a '1.' prefix; 26.x versions are '26.2' / '26.2.build.N-stable'. Prefer feature detection |
| `MC011` | Metadata API is deprecated/leaky; use PersistentDataContainer or your own UUID map |
| `MC012` | PlayerLoginEvent is deprecated on Paper; use PlayerConnectionValidateLoginEvent (or AsyncPlayerPreLoginEvent) |
| `MC013` | GUI identified by title (dupe/spoof risk); use a custom InventoryHolder |
| `MC014` | getOfflinePlayer(String) may block on a web lookup; resolve async or use cached UUIDs |
| `MC015` | Yarn name on 26.x (unobfuscated, Mojang names only): e.g. Player, ServerPlayer, Component, Minecraft |
| `MC016` | removed in Adventure 5 (Paper 26.2+/Velocity 4); see platforms.md Adventure 5 notes |
| `MC017` | Fabric API renamed/removed on 26.x: CreativeModeTabEvents / HudElementRegistry / BlockColorRegistry |
| `MC018` | integer CustomModelData is deprecated; use setCustomModelDataComponent |
| `MC019` | catch-all returning null hides failures; catch specific exceptions and log |
| `MC020` | Java 9+ feature in a project that compiles for Java 8 (Minecraft 1.12 to 1.16.5): no records, var, List.of/Map.of or text blocks |
| `MC021` | PersistentDataContainer exists from 1.14; this project compiles against an older API |
| `MC022` | Adventure is not built into Spigot or into Paper below 1.16.5; use ChatColor (adventure-platform-bukkit can be shaded but is unmaintained) |
| `MC023` | BlockData exists from 1.13 (the Flattening); this project compiles against an older API |

`MC020` is for Java sources only.

## Build file rules

| Rule | What it flags |
|---|---|
| `MB001` | 26.x Paper uses '26.x.build.N-stable' (or '26.x.build.+'); -R0.1-SNAPSHOT is gone |
| `MB002` | 26.x requires Java 25 (or add disableAutoTargetJvm() if deliberately targeting 21) |
| `MB003` | 26.x Fabric uses plugin id 'net.fabricmc.fabric-loom' (non-remapping); the remapping Loom is for 1.21.11 and older |
| `MB004` | 26.x is unobfuscated: remove the mappings line |
| `MB005` | non-remapping Loom: use implementation/compileOnly/runtimeOnly instead of mod* configurations |
| `MB006` | outdated Shadow plugin id; use com.gradleup.shadow |
| `MB007` | platform API must be compileOnly (provided), never implementation/shaded |
| `MB008` | reobf does not apply to 26.x; ship the plain jar |
| `MB009` | velocity-api without annotationProcessor: @Plugin won't generate velocity-plugin.json (JDK 23+ needs it explicit) |
| `MB010` | maven-shade-plugin < 3.6.1 cannot read Java 25 classes |
| `MB011` | paper-api up to 1.16.5 is published as 'com.destroystokyo.paper:paper-api'; 'io.papermc.paper' starts at 1.17 |
| `MB012` | Java target newer than the Java that servers for this Minecraft version run |

## Descriptor rules

| Rule | What it flags |
|---|---|
| `MD001` | top-level key is 'permissions:' (plural); 'permission:' is ignored |
| `MD002` | depend on mod id 'fabric-api' (Fabric API no longer provides 'fabric') |
| `MD004` | missing api-version (not for projects that compile against 1.12 or older) |
| `MD005` | version hard-coded in descriptor |
| `MD006` | paper-plugin.yml on a Paper version older than 1.19.3 |

## Suppressing a finding

Add a comment containing `mc-lint: ignore` on the same line:

```java
Thread.sleep(50); // mc-lint: ignore (runs on our own worker thread)
```

## Proposing a rule

Rules must be precise: a noisy rule costs every user tokens on every edit. See [CONTRIBUTING](https://github.com/SnepCnep/claudecraft/blob/main/CONTRIBUTING.md#adding-a-lint-rule).
