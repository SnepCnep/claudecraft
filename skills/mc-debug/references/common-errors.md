# Common errors

| Error | Cause | Fix |
|---|---|---|
| `InvalidPluginException: Cannot find main class` | `main:` in plugin.yml doesn't match package/class, or class not in jar | Fix path; check jar contents |
| `InvalidDescriptionException` / `plugin.yml` not found | Resources not packaged, wrong folder | `src/main/resources/plugin.yml` |
| `Unsupported API version` | `api-version` higher than server | Lower api-version or update server |
| `UnsupportedClassVersionError ... class file version 65.0` | Plugin compiled for newer Java than server runs | Run server on matching Java or lower toolchain target |
| `UnsupportedClassVersionError` on a 1.12 to 1.16 server (it reads up to class file version 52.0 on Java 8) | Jar compiled for Java 11, 16, 17 or 21 | Compile for Java 8; see `mc-platforms/references/legacy.md` |
| `NoClassDefFoundError: org/bukkit/persistence/PersistentDataContainer`, `net/kyori/adventure/text/Component`, `org/bukkit/block/data/BlockData` | API used that is newer than the server (PDC 1.14, Adventure on Paper 1.16.5, BlockData 1.13) | Use the legacy equivalent, or load that code only after a feature check |
| `NoSuchFieldError: WOOL` / `SKULL_ITEM` / other material, or the warning `Legacy plugin X does not specify an api-version` | Plugin written for 1.12 materials running on 1.13+ (or the reverse) | Pick a side of the Flattening, or resolve materials by name / XSeries |
| `NoSuchMethodError: Inventory.getTitle()` | Removed in 1.14; the title is on `InventoryView` | Identify menus by `InventoryHolder` |
| `ClassNotFoundException: net.minecraft.server.v1_12_R1...` or `org.bukkit.craftbukkit.v1_..` | Versioned NMS used on another server version | Per-version adapter, or replace with API |
| `IllegalStateException: Asynchronous <action>!` / `...called async` | Bukkit API from async thread | Schedule back to main thread |
| `UnsupportedOperationException` from `getScheduler()` on Folia | Bukkit scheduler not supported | Use Folia schedulers |
| `IllegalStateException: Thread failed main thread check` (Folia) | Touching entity/block from wrong region thread | Use entity/region scheduler |
| `NoClassDefFoundError` / `ClassNotFoundException` for a library | Not shaded / soft-depend not installed | Shade+relocate or add `depend:` |
| `NoSuchMethodError` / `NoSuchFieldError` | Compiled against different API/MC version, or two copies of a library | Match versions; relocate shaded libs |
| `Ambiguous plugin name` / `Could not load ... duplicate` | Two jars of same plugin | Remove old jar |
| `Circular dependency detected` | depend/loadbefore loop | Fix descriptor |
| `ConcurrentModificationException` | Modifying collection while iterating, or across threads | Iterator.remove, copy, concurrent collections |
| `NullPointerException` in `getConfig().getString(...)` | Missing key | Defaults, `saveDefaultConfig`, validate |
| `NullPointerException` on `getCommand("x")` | Command missing in plugin.yml (or Paper plugin using plugin.yml commands) | Declare it / use Lifecycle API |
| `ClassCastException: CraftX cannot be cast to Player` | Unchecked cast of sender/entity | `instanceof` pattern |
| `Server thread dump` / `The server has stopped responding!` (watchdog) | Main thread blocked (I/O, infinite loop, deadlock) | Read the stack of `Server thread` in the dump; move work async |
| `java.sql.SQLException: Connection is closed` | Single shared connection / closed pool | HikariCP; close only on disable |
| `Mixin apply failed` / `InvalidInjectionException` | Target changed or conflict with another mod | Update target; check other mods' mixins (`-Dmixin.debug.export=true`) |
| `Attempted to load class net/minecraft/client/... for invalid dist DEDICATED_SERVER` | Client class referenced from common code | Move to client-only source set / `Dist.CLIENT` |
| Fabric `Incompatible mod set!` | Dependency versions in `fabric.mod.json` unmet | Align `depends` |
| NeoForge `Mod ... requires ... or above` | Missing/old dependency | Install or update |
| Velocity `Unable to find a plugin for this event listener` / injection errors | Wrong Guice injection or missing `@Inject` | Use constructor injection with `@Inject` |
| `java.lang.OutOfMemoryError: Java heap space` | Leak or too little `-Xmx` | Heap dump; spark heapsummary |
| `Plugin X has failed to register events ... because Y does not exist` | Listener references class of missing soft-dependency | Register those listeners only if plugin present |
| `Guice/MissingConstructor` on Velocity 3.5.1+/4 | Plugin uses `javax.inject.Inject` (Guice 7 dropped javax) | Switch to `com.google.inject.Inject` and rebuild |
| `NoSuchMethodError` in `net.kyori.adventure...` on Paper 26.2+/Velocity 4 | Plugin compiled against Adventure 4 API removed in Adventure 5 (`MessageType`, `ClickEvent#value`, `Style.of`, …) | Rebuild against the new API; replace removed calls |
| `NoClassDefFoundError: net/minecraft/...` with obfuscated/Spigot names (e.g. `EntityHuman`) on 26.x | Old NMS/reobf jar on an unobfuscated server; Paper's remapper is gone | Rebuild against 26.x with Mojang names (paperweight-userdev), ship the plain jar |
| `NumberFormatException` / `StringIndexOutOfBounds` in version checks on 26.x | Code assumes versions start with `1.` (`getBukkitVersion().split("\\.")[1]`) | Parse `YY.drop[.hotfix]` and `1.x.y` both; prefer feature checks (class/method presence) over version math |
| Plugin world not found / data written to wrong folder on 26.x | World folders moved to `world/dimensions/minecraft/<name>` | Use `World#getWorldFolder()` |
| `IllegalStateException` from `setFullTime` in the Nether (26.x) | Worlds without a clock | Only set time in worlds that have a clock; handle 0 from `getTime()` |
| Fabric 26.x: `Mod ... requires fabric` missing | Fabric API no longer provides mod id `fabric` | Depend on `fabric-api` |
| `UnsupportedClassVersionError ... class file version 69.0` | Plugin built for Java 25 on a server running older Java | Run the server on Java 25 (required for 26.x anyway) or build for the server's Java |
