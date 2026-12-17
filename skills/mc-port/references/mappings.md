# Concept mappings

## Spigot → Paper
| Spigot | Paper |
|---|---|
| `ChatColor` strings | Adventure `Component` / MiniMessage, `sendRichMessage` |
| `AsyncPlayerChatEvent` | `AsyncChatEvent` (renderer API) |
| `getDescription()` | `getPluginMeta()` |
| `plugin.yml` commands + `CommandExecutor` | Brigadier via `LifecycleEvents.COMMANDS` (or keep plugin.yml for Bukkit-style plugins) |
| `world.getChunkAt` sync | `getChunkAtAsync`, `teleportAsync` |
| `ItemMeta` everywhere | still valid; Data Components API for new code where available |
| NMS via Spigot mappings | paperweight-userdev, Mojang mappings |
Paper runs Spigot plugins, so this port is incremental.

## Paper → Folia
| Paper | Folia |
|---|---|
| `Bukkit.getScheduler().runTask` | `entity.getScheduler().run` / `getRegionScheduler().run(plugin, loc, ...)` / `getGlobalRegionScheduler()` |
| `runTaskAsynchronously` | `getAsyncScheduler().runNow` |
| `runTaskTimer` on all players | per-player `entity.getScheduler().runAtFixedRate` |
| `player.teleport` | `teleportAsync` |
| static shared HashMaps | `ConcurrentHashMap` / per-region state |
| `folia-supported` absent | `folia-supported: true` |

## BungeeCord → Velocity
| BungeeCord | Velocity |
|---|---|
| `extends Plugin`, `bungee.yml` | `@Plugin` annotation, Guice injection |
| `onEnable` | `@Subscribe ProxyInitializeEvent` |
| `@EventHandler` | `@Subscribe` |
| `PostLoginEvent`, `ServerConnectedEvent`, `ServerSwitchEvent` | `PostLoginEvent`, `ServerConnectedEvent`, `ServerPostConnectEvent` |
| `ProxiedPlayer` | `Player` |
| `extends Command` | `SimpleCommand` / `BrigadierCommand` |
| `TextComponent` (BungeeChat) | Adventure `Component` |
| `getProxy().getScheduler().schedule` | `server.getScheduler().buildTask(plugin, r).delay(...).schedule()` |
| `Configuration` YAML | Configurate or own YAML/TOML loader |
| plugin messaging `PluginMessageEvent` | `PluginMessageEvent` + `MinecraftChannelIdentifier` |

## Forge → NeoForge
| Forge | NeoForge |
|---|---|
| `net.minecraftforge.*` | `net.neoforged.*` |
| `mods.toml` | `neoforge.mods.toml` (newer versions) |
| `FMLJavaModLoadingContext.get().getModEventBus()` | constructor param `IEventBus modEventBus` |
| `MinecraftForge.EVENT_BUS` | `NeoForge.EVENT_BUS` |
| `RegistryObject<T>` | `DeferredHolder<R, T>` / `DeferredBlock`, `DeferredItem` |
| `SimpleChannel` networking | payload API (`RegisterPayloadHandlersEvent`, `CustomPacketPayload`, `StreamCodec`) |
| Capabilities (`LazyOptional`) | Data attachments / new capability API |
| ForgeGradle | ModDevGradle |
Read the NeoForge version primers for the exact target version.

## Bukkit/Paper → Fabric (server-side mod)
| Bukkit | Fabric |
|---|---|
| `JavaPlugin#onEnable` | `ModInitializer#onInitialize` + `ServerLifecycleEvents.SERVER_STARTED` |
| `@EventHandler PlayerJoinEvent` | `ServerPlayConnectionEvents.JOIN` |
| `BlockBreakEvent` | `PlayerBlockBreakEvents.BEFORE` |
| `PlayerInteractEvent` | `UseBlockCallback`, `UseItemCallback`, `AttackBlockCallback` |
| commands | `CommandRegistrationCallback` (Brigadier) |
| scheduler | `ServerTickEvents.END_SERVER_TICK` + own tick queue; `server.execute` to hop threads |
| permissions | fabric-permissions-api (`Permissions.check`) |
| PDC | data attachments (Fabric API) or components |
| config.yml | own config (e.g. JSON/TOML via a config library) |
| missing events | Mixins (last resort) |

## Paper → Minestom
Minestom has no vanilla gameplay: block breaking drops, mobs AI, redstone, physics, world saving format must be implemented or pulled from libraries. Map: listeners → `EventNode` listeners; commands → Minestom `Command` with argument types; scheduler → `SchedulerManager`; worlds → `InstanceContainer` (+ Anvil/Polar loaders); permissions → own system. Port only gameplay you actually need.

## Skript → Java (Paper)
| Skript | Java |
|---|---|
| `on join:` | `@EventHandler PlayerJoinEvent` |
| `command /x <text>:` | Brigadier/`CommandExecutor` with argument parsing |
| `{coins::%uuid of player%}` | storage service keyed by UUID (+ persistence) |
| `wait 1 second` | `runTaskLater(plugin, ..., 20L)` |
| `every 5 minutes:` | `runTaskTimer` |
| `send "&aHi" to player` | `player.sendRichMessage("<green>Hi")` |
| `function f(p: player):` | method |
