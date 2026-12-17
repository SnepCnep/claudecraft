# Lint rules

`mc-lint` has 33 rules. This page is generated from `python3 scripts/mc-lint.py --list-rules`.

Some rules apply only to certain platforms or to the 26.x era. The script decides that from your build files.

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

## Build file rules

| Rule | What it flags |
|---|---|
| `MB001` | 26.x Paper uses '26.x.build.N-stable' (or '26.x.build.+'); -R0.1-SNAPSHOT is gone |
| `MB002` | 26.x requires Java 25 (or add disableAutoTargetJvm() if deliberately targeting 21) |
| `MB003` | 26.x Fabric uses plugin id 'net.fabricmc.fabric-loom' (non-remapping) |
| `MB004` | 26.x is unobfuscated: remove the mappings line |
| `MB005` | non-remapping Loom: use implementation/compileOnly/runtimeOnly instead of mod* configurations |
| `MB006` | outdated Shadow plugin id; use com.gradleup.shadow |
| `MB007` | platform API must be compileOnly (provided), never implementation/shaded |
| `MB008` | reobf does not apply to 26.x; ship the plain jar |
| `MB009` | velocity-api without annotationProcessor: @Plugin won't generate velocity-plugin.json (JDK 23+ needs it explicit) |
| `MB010` | maven-shade-plugin < 3.6.1 cannot read Java 25 classes |

## Descriptor rules

| Rule | What it flags |
|---|---|
| `MD001` | top-level key is 'permissions:' (plural); 'permission:' is ignored |
| `MD002` | depend on mod id 'fabric-api' (Fabric API no longer provides 'fabric') |
| `MD004` | missing api-version |
| `MD005` | version hard-coded in descriptor |

## Suppressing a finding

Add a comment containing `mc-lint: ignore` on the same line:

```java
Thread.sleep(50); // mc-lint: ignore (runs on our own worker thread)
```

## Proposing a rule

Rules must be precise: a noisy rule costs every user tokens on every edit. See [CONTRIBUTING](https://github.com/SnepCnep/claudecraft/blob/main/CONTRIBUTING.md#adding-a-lint-rule).
