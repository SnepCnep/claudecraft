# Review checklist

## Bukkit / Spigot / Paper

- [ ] Bukkit API (worlds, entities, inventories, blocks, scoreboards) only on the main thread. `AsyncPlayerPreLoginEvent` and `AsyncChatEvent` run async: no world access inside.
- [ ] Blocking I/O (JDBC, HTTP, `Files.*`, `YamlConfiguration.save`) never on main thread.
- [ ] After async work, return to main thread with `runTask` before touching the API; check `player.isOnline()` again.
- [ ] No `Map<Player, …>` / `Map<Entity, …>` without removal on quit/despawn → key by `UUID`, clean up in `PlayerQuitEvent`.
- [ ] `onDisable` cancels tasks, closes DB pool (HikariCP `close()`), saves data synchronously, unregisters channels.
- [ ] `/reload`-safety: no static state that survives reload.
- [ ] Event priorities sensible; `ignoreCancelled = true` where a cancelled event should be skipped; MONITOR never modifies the event.
- [ ] `InventoryClickEvent` GUIs: identify GUI by `InventoryHolder` (custom holder class), not by title; cancel clicks, also handle `InventoryDragEvent`, shift-click, number-key and `collect to cursor` to prevent item dupes.
- [ ] ItemStack comparisons via PDC (`PersistentDataContainer`) or `isSimilar`, not display name.
- [ ] Commands check permissions and `sender instanceof Player` before casting; tab completion returns filtered lists.
- [ ] `getConfig()` values validated; defaults present; no `getString(...)` NPEs.
- [ ] Use `NamespacedKey(plugin, key)` not deprecated constructors.
- [ ] No `Thread.sleep` / busy waits; no `new Thread()`: use scheduler or an executor shut down in `onDisable`.
- [ ] `Bukkit.getOfflinePlayer(String)` (blocking web lookup) avoided on main thread.
- [ ] Chunk loading: avoid `getChunkAt` loops; use `getChunkAtAsync` on Paper, check `isChunkLoaded`.
- [ ] Legacy `§` strings mixed with Adventure components → pick one (Adventure on Paper).

## Folia

- [ ] No `Bukkit.getScheduler()` calls.
- [ ] Entity mutations scheduled on `entity.getScheduler()`, block mutations on `RegionScheduler` for that location.
- [ ] No iteration over all players/entities mutating them from one thread.
- [ ] `teleportAsync` used; global state protected (concurrent collections / atomics).
- [ ] `folia-supported: true` only if all of the above hold.

## Legacy targets and version ranges (anything below 1.20.5)

- [ ] Compiled against the oldest supported version; nothing newer is used without a feature check, and the code that touches the newer class sits in its own class (PDC 1.14, `BlockData` 1.13, Adventure on Paper 1.16.5, Paper Brigadier API 1.20.6).
- [ ] Java level fits the oldest server: Java 8 for 1.12 to 1.16.5, so no records, `var`, `List.of`, switch expressions or text blocks.
- [ ] `api-version` only when compiled against 1.13+. Materials, sounds and particles that were renamed are looked up by name or through XSeries, not hard-coded for one side of the Flattening.
- [ ] Paper artifact group is `com.destroystokyo.paper` up to 1.16.5.
- [ ] Shaded libraries still support that Java version.
- [ ] Versioned NMS (`v1_12_R1`) is isolated per version and has a fallback or a clear error on other versions.

## Velocity / BungeeCord

- [ ] Shared state accessed from event handlers is thread-safe (`ConcurrentHashMap`, atomics).
- [ ] No blocking inside event handlers without `EventTask.async` / async scheduler.
- [ ] Plugin messages: validate sender is a backend `ServerConnection`, not a player; mark `handled()` so players cannot spoof channels.
- [ ] `player.getCurrentServer()` Optional handled.

## Fabric / Forge / NeoForge

- [ ] Client-only classes (`MinecraftClient`/`Minecraft`, rendering, screens) never referenced from common/server code paths.
- [ ] Mixins minimal, no `@Overwrite` unless unavoidable; `require`/`expect` sensible; target descriptors correct for the MC version.
- [ ] Registry objects registered via proper registration (DeferredRegister / `Registry.register` in init), not lazily at runtime.
- [ ] Networking payloads validated server-side (distance, permission, rate limit); handler work enqueued on main thread (`context.enqueueWork` / `server.execute`).
- [ ] Logical side checks (`level.isClientSide`) before server-only logic.
- [ ] Capabilities / attachments / data components serialized with codecs; no NBT format assumptions across versions.

## Minestom

- [ ] Entities/instances only mutated from their tick thread or via acquirable/scheduler.
- [ ] Every player gets a spawning instance in `AsyncPlayerConfigurationEvent`.
- [ ] Event nodes scoped and removed when features unload; no global listeners leaking.
- [ ] Chunk generation is deterministic and does not block.

## Storage & security

- [ ] SQL uses `PreparedStatement`, never string concatenation.
- [ ] Connection pool, not a single shared `Connection`.
- [ ] Credentials not committed (`config.yml` defaults use placeholders).
- [ ] File names from player input sanitized.
- [ ] No `ObjectInputStream` on untrusted data.
- [ ] Economy/transactions atomic (no check-then-act race → money dupes).

## General Java

- [ ] Exceptions logged with `getLogger()/getSLF4JLogger()`, not `printStackTrace`.
- [ ] `equals`/`hashCode` on map keys; `UUID` not `String` names for identity.
- [ ] Optional/nullable handling consistent; `@NotNull/@Nullable` annotations respected.
- [ ] No reflection on NMS without version guard and graceful fallback.
