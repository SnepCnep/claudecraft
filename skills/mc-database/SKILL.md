---
name: mc-database
description: Designs and implements data storage for Minecraft plugins and mods. Covers choosing between YAML/JSON files, SQLite, MySQL/MariaDB, PostgreSQL, MongoDB and Redis, HikariCP pooling, async access with caching, schema migrations, player-data load/save lifecycle, cross-server sync, and migrating existing data. Use when the user says "save player data", "add a database", "MySQL support", "SQLite", "store homes/coins", "data is lost on restart", "sync data between servers", or "/mc-database".
when_to_use: 'Also Dutch requests, e.g. "spelerdata opslaan", "database toevoegen", "MySQL ondersteuning", "data kwijt na herstart", "data synchroniseren tussen servers".'
---

# Storage

Load `mc-platforms` first.

## 1. Choose

| Situation | Storage |
|---|---|
| Small settings, a few hundred entries | YAML/JSON file per player or one file, saved async |
| Single server, structured data | **SQLite** (default; zero setup) |
| Network (several servers), web panels | MySQL/MariaDB or PostgreSQL |
| Cross-server live sync, caches, pub/sub | Redis next to SQL |
| Document-shaped data, the user already runs it | MongoDB |
| Small data attached to a player, entity, item or chunk | PDC (Bukkit) / data attachments (Fabric, NeoForge). No database needed |

Offer SQLite + MySQL behind one interface when the plugin is public: `storage.type: sqlite|mysql` in config.

## 2. Architecture

- `Storage` interface returning `CompletableFuture`s, with one implementation per backend. Features never touch JDBC directly.
- **HikariCP** pool. Shade and relocate it, or use `libraries:` on Paper (1.17+). Java 8 targets need the 4.x line; 5 and newer require Java 11. SQLite: pool size 1 and WAL mode. MySQL: small pool (about 10), `maxLifetime` below the server's `wait_timeout`.
- A dedicated executor for database work, shut down in `onDisable` after flushing.
- `PreparedStatement` only, try-with-resources everywhere, batch writes.
- SQLite ships with Bukkit/Paper. The MySQL driver usually does too, but verify for the target version. Never assume it on Velocity, Fabric or Minestom: bundle it there.

## 3. Player data lifecycle (the part that goes wrong)

1. **Load** in `AsyncPlayerPreLoginEvent` (already async; blocking is allowed there). Put the result in a `ConcurrentHashMap<UUID, PlayerData>`. Deny the login with a clear message if loading fails, so a blank profile can never overwrite real data.
2. **Use** the cache only on the main thread. Never query in event handlers.
3. **Save** async on quit, then remove from the cache. Also autosave dirty entries every few minutes.
4. **Shutdown**: save everything synchronously in `onDisable` (async tasks no longer run there), then close the pool.
5. **Networks**: a quit on server A races the join on server B. Use a row lock or version column, or delay the load briefly and retry, or publish "saved" via Redis.
6. Money and other value: atomic SQL (`UPDATE … SET balance = balance - ? WHERE uuid = ? AND balance >= ?`). Check affected rows.

## 4. Schema and migrations

- UUIDs as `BINARY(16)` or `CHAR(36)`, consistently. Index lookup columns. Use `utf8mb4`.
- A `schema_version` table and ordered migration steps run at startup before features enable. Back up SQLite files before migrating.
- Moving between backends (YAML → SQL, SQLite → MySQL): provide an admin command that copies in batches, verifies counts, and leaves the old data untouched.

## 5. Deliver

Implement the storage layer and wire the lifecycle. Add tests with H2 or Testcontainers through `mc-testing`. Never commit real credentials; the default config holds placeholders. Rebuild with `mc-build`.
