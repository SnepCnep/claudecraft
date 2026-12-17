# Slop patterns in Minecraft code

## 1. Narrator comments
```java
// Before
// Get the player from the event
Player player = event.getPlayer();
// Send a message to the player
player.sendMessage("Welcome!");

// After
Player player = event.getPlayer();
player.sendMessage(Component.text("Welcome!"));
```

## 2. Impossible nulls
```java
// Before
if (event.getPlayer() != null && Bukkit.getServer() != null) { ... }
// After
...
```
Bukkit/Paper guarantee non-null for: `getServer()`, `getLogger()`, `event.getPlayer()` on player events, `getDataFolder()`, `getPluginManager()`. Values that CAN be null and keep their check: `getConfig().getString(path)` without default, `Bukkit.getPlayer(name)`, `event.getClickedBlock()`, `event.getItem()`, `getCommand("x")`, `getServer().getPluginManager().getPlugin("Vault")`.

## 3. Swallowed exceptions
```java
// Before
try { storage.save(data); } catch (Exception e) { e.printStackTrace(); }
// After
try { storage.save(data); }
catch (SQLException e) { getLogger().log(Level.SEVERE, "Could not save data for " + uuid, e); }
```

## 4. Legacy text on Paper/Velocity
```java
// Before
player.sendMessage(ChatColor.GREEN + "Home set!");
// After
player.sendRichMessage("<green>Home set!");   // Paper
```

## 5. Runnable boilerplate
```java
// Before
new BukkitRunnable() { @Override public void run() { doThing(); } }.runTaskLater(plugin, 20L);
// After
Bukkit.getScheduler().runTaskLater(plugin, this::doThing, 20L);
```
Keep `BukkitRunnable` when the task cancels itself (`cancel()`) inside `run()`.

## 6. Dead generality
- `IHomeManager` + `HomeManagerImpl` + `HomeManagerFactory` for a single implementation → one `HomeManager` class.
- `ConfigManager.getInstance().getConfig().getConfig()` chains → pass the config object.
- `Utils.java` with 40 unrelated statics → move each to where it is used or delete unused ones.

## 7. Hallucinated APIs (examples seen in AI output)
- `player.sendTitle(String)` with one arg (needs title, subtitle, fadeIn, stay, fadeOut; or Adventure `showTitle`).
- `Bukkit.getScheduler()` used in code that declares `folia-supported: true`.
- `event.setJoinMessage(...)` on Paper written as if it takes a Component (Paper: `event.joinMessage(Component)`).
- `ItemStack#setDisplayName` (does not exist; use `ItemMeta` or Data Components).
- Velocity `server.getPlayer(name)` treated as non-Optional.
- Fabric `ServerPlayerEntity#sendMessage(Text)` signatures varying per version; verify against mappings in use.
- Invented `plugin.yml` keys (`permissions-default`, `commands.x.permissionMessage` instead of `permission-message`).

## 7b. Wrong-era code (very common in AI output in 2026)
AI models trained mostly on 1.x code produce these on 26.x projects:
- `paper-api:26.x-R0.1-SNAPSHOT` → `26.x.build.+` / `26.x.build.<N>-stable`.
- Java toolchain 21 in a 26.x project → 25.
- Fabric `mappings(...)`, `modImplementation`, `remapJar`, Yarn names (`PlayerEntity`, `ServerPlayerEntity`, `Text`) on 26.x → Mojang names (`Player`, `ServerPlayer`, `Component`); note `ResourceLocation` is `Identifier` since 1.21.11, `implementation`, `jar`.
- `ItemGroupEvents` → `CreativeModeTabEvents`; `HudRenderCallback` → `HudElementRegistry`.
- Velocity `import javax.inject.Inject` → `com.google.inject.Inject`.
- `reobfJar` / `paperweight.reobfArtifactConfiguration` for 26.x targets → remove.
- Version checks like `getBukkitVersion().startsWith("1.")` or `split("\\.")[1]` as minor version → era-aware parsing or feature detection.
- Deprecated-for-good APIs in new code: Metadata API (`setMetadata`) → PDC; `PlayerLoginEvent` → `PlayerConnectionValidateLoginEvent`; `setCustomModelData(int)` → `setCustomModelDataComponent`; `GameRule.X` constants → `GameRules`.
- Adventure 4-only calls on Adventure 5: `ClickEvent#value()` → `payload()`, `Style.of`, `MessageType`, `PlainComponentSerializer`.

## 7c. Modern code on a legacy target (1.12 to 1.20.4)
The reverse mistake: the project supports old versions and the AI wrote current Paper code.
- Records, `var`, `List.of`, `Map.of`, switch expressions, text blocks, `instanceof` patterns in a Java 8 project (1.12 to 1.16.5) → plain Java 8.
- `PersistentDataContainer` below 1.14, `BlockData`/`Tag` below 1.13, `Component`/MiniMessage on Spigot or on Paper below 1.16.5, `paper-plugin.yml` below 1.19.3, `LifecycleEvents.COMMANDS` below 1.20.6 → the legacy equivalent, or a feature check in a separate class.
- `io.papermc.paper:paper-api:1.16.5-R0.1-SNAPSHOT` → `com.destroystokyo.paper` (the group changed at 1.17).
- Java toolchain 17 or 21 for a 1.12 plugin → 8.
- `api-version` added to a plugin compiled against 1.12 → remove it, or move to the 1.13 API and fix the materials.
- "Modernising" `ChatColor` or `plugin.yml` commands on a target that does not have the replacement yet is a regression, not a cleanup.

## 8. Mock-only tests
```java
when(repo.find(id)).thenReturn(home);
assertEquals(home, repo.find(id));   // tests Mockito, not the plugin → delete or test real logic
```

## 9. Doc slop
- Hype words: seamless, robust, powerful, cutting-edge, elevate, unleash, delve, comprehensive, game-changer.
- Fake features: commands/permissions in README that are not in plugin.yml or code.
- "Features" lists of 12 emoji bullets → short plain list of what it really does, with commands and permissions table generated from the descriptor.
