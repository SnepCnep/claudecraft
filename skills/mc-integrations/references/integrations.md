# Integration snippets

Coordinates change: verify repo URLs and versions before use.

## Vault (economy)
Repo `https://jitpack.io`, `compileOnly("com.github.MilkBowl:VaultAPI:<ver>")` (exclude transitive Bukkit). This is the classic Vault API (`net.milkbowl.vault.economy.Economy`), still what most servers have. VaultUnlocked is a separate, newer API (`net.milkbowl.vault:VaultUnlockedAPI`, package `net.milkbowl.vault2.economy`, repo `https://repo.codemc.io/repository/creatorfromhell/`): use it only when the user asks for it.
```java
public final class VaultHook {
    private final Economy economy;
    private VaultHook(Economy economy) { this.economy = economy; }
    public static Optional<VaultHook> create(Server server) {
        RegisteredServiceProvider<Economy> rsp = server.getServicesManager().getRegistration(Economy.class);
        return rsp == null ? Optional.empty() : Optional.of(new VaultHook(rsp.getProvider()));
    }
    public boolean withdraw(OfflinePlayer p, double amount) {
        return economy.has(p, amount) && economy.withdrawPlayer(p, amount).transactionSuccess();
    }
}
```
Note: `has` + `withdraw` is not atomic across plugins; always check `transactionSuccess()`.

## PlaceholderAPI: providing placeholders
Repo `https://repo.helpch.at/releases/` (the older `repo.extendedclip.com/releases/` serves the same artifacts), `compileOnly("me.clip:placeholderapi:<ver>")`.
```java
public final class MyExpansion extends PlaceholderExpansion {
    private final MyPlugin plugin;
    public MyExpansion(MyPlugin plugin) { this.plugin = plugin; }
    @Override public @NotNull String getIdentifier() { return "myplugin"; }
    @Override public @NotNull String getAuthor() { return String.join(", ", plugin.getPluginMeta().getAuthors()); }
    @Override public @NotNull String getVersion() { return plugin.getPluginMeta().getVersion(); }
    @Override public boolean persist() { return true; }   // survive /papi reload
    @Override public String onRequest(OfflinePlayer player, @NotNull String params) {
        if (player == null) return "";
        return switch (params) {
            case "homes" -> String.valueOf(plugin.homes().count(player.getUniqueId())); // must be a cached, non-blocking lookup
            default -> null;
        };
    }
}
```
Using placeholders: `PlaceholderAPI.setPlaceholders(player, text)`.

## LuckPerms
`compileOnly("net.luckperms:api:<ver>")` (Maven Central). Get via `LuckPermsProvider.get()` or ServicesManager.
```java
LuckPerms lp = LuckPermsProvider.get();
lp.getUserManager().modifyUser(uuid, user -> user.data().add(Node.builder("my.perm").build()));
String prefix = lp.getPlayerAdapter(Player.class).getMetaData(player).getPrefix();
```
Returns CompletableFutures; handle results async, hop to main thread for Bukkit calls.

## WorldGuard / WorldEdit
WorldEdit supports 26.2 from 7.4.4. Check FAWE's and WorldGuard's support for the target version before depending on them.

Repo `https://maven.enginehub.org/repo/`, `compileOnly("com.sk89q.worldguard:worldguard-bukkit:<ver>")`.
```java
RegionQuery query = WorldGuard.getInstance().getPlatform().getRegionContainer().createQuery();
boolean canBuild = query.testBuild(BukkitAdapter.adapt(location), WorldGuardPlugin.inst().wrapPlayer(player));
```
Custom flags must be registered in `onLoad`, not `onEnable`.

## ProtocolLib / PacketEvents
ProtocolLib: `net.dmulloy2:ProtocolLib` (since 5.4.0; previously `com.comphenix.protocol`), 26.x support may lag (dev builds only for a while), check before depending on it. Prefer Paper API first (many packet needs are covered). PacketEvents is cross-platform (Bukkit, Velocity, Bungee, Fabric): `com.github.retrooper:packetevents-spigot` or `-velocity` from `https://repo.codemc.io/repository/maven-releases/`. Packet listeners run on Netty threads: no Bukkit API inside; schedule to main thread.

## Geyser / Floodgate (Bedrock players)
`compileOnly("org.geysermc.floodgate:api:<ver>")` from `https://repo.opencollab.dev/main/`. The API is published as snapshots only (`2.2.x-SNAPSHOT`); look up the current one.
`FloodgateApi.getInstance().isFloodgatePlayer(uuid)`: use to show Bedrock forms instead of inventory GUIs, and to avoid features Bedrock clients cannot use.

## bStats
`implementation("org.bstats:bstats-bukkit:<ver>")` (or `-velocity`, `-bungeecord`, `-sponge`). MUST shade and relocate to `<group>.libs.bstats`.
```java
new Metrics(this, <serviceId>);   // service id from bstats.org
```
Document it in README and keep the server owner's global bStats opt-out respected (default behavior).

## Multiverse-Core 5
`org.mvplugins.multiverse.core:multiverse-core`, entry point `MultiverseCoreApi.get()`; the MV4 `com.onarandombox` API is gone; placeholders are `%multiverse-core_…%`.

## Citizens
Repo `https://maven.citizensnpcs.co/repo`. Take the artifact from the Citizens wiki: `net.citizensnpcs:citizensapi` for the API alone, `citizens-main` for the full plugin. Use `CitizensAPI.getNPCRegistry()`; check `entity.hasMetadata("NPC")` to ignore NPCs in listeners.

## Discord
- DiscordSRV API for servers already running it (soft hook).
- Otherwise a plain webhook: async `HttpClient` POST of JSON `{"content": "..."}` to a webhook URL stored in config (never in code / git); rate-limit and escape `@everyone`.

## MiniPlaceholders (Adventure-native, Paper & Velocity)
`compileOnly("io.github.miniplaceholders:miniplaceholders-api:<ver>")`. Build with `Expansion.builder("name")`, add `.audiencePlaceholder(...)` and `.globalPlaceholder(...)`, then `.build().register()`; usable in MiniMessage strings. Good companion to PlaceholderAPI on Velocity, where PAPI does not exist.
