---
name: mc-port
description: Ports Minecraft plugin/mod code between platforms: Spigot→Paper, Paper→Folia, Bukkit→Fabric/NeoForge, Forge→NeoForge, BungeeCord→Velocity, Paper/Velocity→Minestom, Skript→Java: or makes one codebase support several platforms. Use when the user says "convert to Paper", "make it Folia compatible", "port to Velocity", "port my Forge mod to NeoForge", "convert my Skript to a plugin", "support Fabric and Paper", or "/mc-port". For updating to a newer Minecraft version on the same platform use mc-versioning instead.
when_to_use: 'Also Dutch requests, e.g. "zet om naar Paper", "maak Folia-compatibel", "port naar Velocity", "Skript naar Java", "ondersteun Fabric en Paper".'
argument-hint: "[from] [to]"
---

# Porting between platforms

Load `mc-platforms` and read the sections for BOTH the source and target platform. Mapping tables: `references/mappings.md`.

## 0. Era first

If the port crosses from 1.21.x to 26.x on the same platform, that is a version port: use `mc-versioning` → `references/port-to-26.md`. Platform ports on 26.x must use Java 25 and Mojang names throughout.

Legacy sources (1.12 to 1.20.4): read `mc-platforms/references/legacy.md` for both ends. A Forge 1.12.2 mod shares almost no code with Forge 1.16+, NeoForge or Fabric, so treat that as a rewrite and say so before starting. Keep a legacy target on its own Java level; do not raise it as part of a platform port unless the user asks.

## 1. Assess (cheap)

Have `mc-scout` inventory the source: entry point, commands, listeners/events, schedulers, storage, config, permissions, integrations, NMS/mixins. Classify each piece:
- **Direct** – 1:1 equivalent exists (rename/adapt).
- **Rework** – concept differs (threading, events, registration).
- **Gap** – no equivalent on target (e.g. Vault on Velocity, worlds on a proxy, vanilla mechanics on Minestom). Propose an alternative or flag it.

Show the user this table and the effort estimate before large ports. Small ports: proceed directly.

## 2. Strategy

- **Replace** (one-way port): new project for target (via `mc-new-project`), move code module by module.
- **Multi-platform**: `common` module with platform-free logic + thin `platform-x` modules implementing interfaces (`Scheduler`, `PlayerAdapter`, `MessageSender`, `Storage`). Recommend this when the user wants both.
- **Dual Paper/Folia**: keep one jar; wrap scheduling behind an interface that picks Folia schedulers at runtime when `io.papermc.paper.threadedregions.RegionizedServer` exists.

For a port across many files with an agreed plan, delegate the execution to the `mc-porter` agent (it works in its own git worktree) and review its report.

## 3. Port in this order

1. Build + descriptor + entry point → compiles empty.
2. Config & storage (platform-free first).
3. Commands.
4. Events/listeners.
5. Scheduling & threading: re-check every async boundary for the target's model.
6. Integrations.
7. Platform-specific extras (GUI, packets, mixins).

Build after each step (`mc-build`). Keep behavior identical unless the user approves changes; list any unavoidable differences.

## 4. Skript → Java

Translate each Skript event/command/function into a listener/command/method; variables `{var::%player%}` become a UUID-keyed storage service (persist if Skript variables were saved). Replace `wait` with scheduler tasks. Expect big performance gains; mention that behavior around Skript's implicit conversions must be re-tested.

## 5. Verify

Compile, run tests (`mc-testing`), start a dev server for the target, and give the user a checklist of in-game actions to compare old vs new behavior.
