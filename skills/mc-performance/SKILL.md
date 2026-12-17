---
name: mc-performance
description: Finds and fixes performance problems in Minecraft plugins, mods and servers: main-thread blocking, TPS/MSPT drops, lag spikes, memory leaks, heavy event listeners, chunk loading, inefficient loops and database calls. Analyzes Spark profiler reports, timings and heap dumps. Use when the user says "optimize my plugin", "my plugin causes lag", "TPS drops", "spark report", "memory leak", "make this faster", or "/mc-performance".
when_to_use: 'Also Dutch requests, e.g. "mijn plugin laggt", "TPS daalt", "spark rapport", "geheugenlek", "maak dit sneller".'
argument-hint: "[spark-link]"
---

# Performance optimization

Load `mc-platforms` to know the threading model.

## 1. Measure before changing

- If the user has a Spark report (`spark.lucko.me/...` link or exported file), read it: look at the tick thread, sort by self-time, find plugin packages in the hot paths. Ask for one if the problem is runtime lag and no profile exists: `/spark profiler start --timeout 120` (or `--only-ticks-over 50` for spikes), and `/spark heapsummary` for memory.
- Paper timings are deprecated/removed on modern versions; recommend Spark.
- Without a profile, do a static analysis of hot paths (below) and say the findings are static.

## 2. Hot-path patterns to hunt

| Pattern | Why it hurts | Fix |
|---|---|---|
| Work in `PlayerMoveEvent`, `EntityMoveEvent`, `BlockPhysicsEvent`, `InventoryMoveItemEvent`, `ChunkLoadEvent`, `ServerTickEvents` | Fires thousands of times per second | Early return (compare block coords `getBlockX()` etc.), cache, debounce |
| DB/HTTP/file I/O on main thread | Freezes the tick | Async + cache; write-behind batches |
| `Bukkit.getOnlinePlayers()` loops inside per-player events | O(n²) | Index by UUID/region, precompute |
| Repeating task every tick doing full scans | Constant MSPT cost | Increase period, spread work across ticks (budgeted queue), event-driven instead |
| Loading chunks synchronously (`getBlockAt` far away, `getChunkAt`) | Chunk loads are expensive | `isChunkLoaded` check, `getChunkAtAsync`, ChunkSnapshot for read-only scans |
| `world.getEntities()` / `getNearbyEntities` with large radius each tick | Heavy | Use smaller bounds, cache, entity-type specific queries |
| Creating `ItemStack`/`ItemMeta`/`Component` repeatedly | GC pressure | Cache immutable templates, clone when needed |
| Regex / `String.format` / MiniMessage parse in hot path | CPU | Precompile `Pattern`, pre-parse templates, use placeholders |
| Reflection each call | Slow | Cache `MethodHandle`s |
| Many scoreboard/team updates per tick | Packets & CPU | Diff-based updates, packet-level libraries |
| Unbounded caches / maps keyed by Player | Memory leak | Caffeine with expiry/max size, UUID keys, cleanup on quit |
| `synchronized` on hot shared objects in async code | Contention | Concurrent collections, immutable snapshots |
| Folia: hopping schedulers per entity per tick | Overhead | Batch per region |
| Fabric/NeoForge: heavy `@Inject` in `tick()` of every entity/block entity | Multiplies by entity count | Narrow target, check type first, move to dedicated ticker |

## 3. Memory

Check for leaks: listeners registered per object, tasks never cancelled, static collections, `ClassLoader` leaks on reload (threads/executors not shut down, ThreadLocals). For heap dumps, look for plugin classes retaining `CraftPlayer`/`World` instances.

For big profiles or a whole-project hot-path scan, delegate to the `mc-perf-analyst` agent and keep only its findings.

## 4. Deliver

For each finding give: location, estimated impact (high/medium/low and why), before/after code. Apply changes if asked, then rebuild with `mc-build`. Recommend a follow-up Spark profile to confirm the improvement. Never claim a measured speed-up that was not measured.

Server-config tuning (view-distance, simulation-distance, entity activation range, Paper `paper-world-defaults.yml`, Pufferfish DAB) may be mentioned when the problem is server-wide rather than plugin-caused, but label it as server tuning.
