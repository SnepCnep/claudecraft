# Legacy versions (1.12 to 1.20.4)

ClaudeCraft also works on older Minecraft versions, from 1.12 on. That covers plugins for servers that never updated, plugins that support a whole range ("1.12 to 1.21"), and Forge 1.12.2 mods.

AI models tend to write current Paper code for every project. On an old server that either does not compile or crashes when the plugin loads. ClaudeCraft tells Claude to write for the oldest version you support, and `mc-lint` catches the slips.

## Tell Claude what you support

Say it once, or run `/mc-init` so it is saved in the project memory:

> This plugin supports 1.12.2 up to 1.20.4, Spigot and Paper.

Claude then compiles against the oldest API, keeps to that version's Java level, and only uses newer features behind a check.

## Java per Minecraft version

| Minecraft | Java |
|---|---|
| 1.12 to 1.16.5 | 8 |
| 1.17 | 16 |
| 1.18 to 1.20.4 | 17 |
| 1.20.5 to 1.21.11 | 21 |
| 26.x | 25 |

A plugin for several versions compiles for the lowest Java in its range. Java 8 means no records, no `var`, no `List.of`, no switch expressions and no text blocks.

## What exists since when

| Feature | Since |
|---|---|
| `api-version` in `plugin.yml`, new material names, `BlockData` | 1.13 |
| `PersistentDataContainer`, custom model data | 1.14 |
| Hex colours | 1.16 |
| Adventure components built into Paper | Paper 1.16.5 |
| MiniMessage built into Paper | Paper 1.18.2 |
| `io.papermc.paper` as the group id of `paper-api` (before: `com.destroystokyo.paper`) | 1.17 |
| `paper-plugin.yml` | Paper 1.19.3 |
| Folia | 1.19.4 |
| Item data components | 1.20.5 |
| Paper's Brigadier command API | Paper 1.20.6 |
| Paper Dialogs | Paper 1.21.7 |

Below the version where the replacement exists, the "old" way is the right way: `ChatColor`, commands in `plugin.yml`, the Metadata API. ClaudeCraft does not flag those there.

The full table, with what to use instead, is in [`legacy.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-platforms/references/legacy.md).

## What mc-lint catches on legacy projects

- Records, `var`, `List.of` or text blocks in a project that compiles for Java 8 (`MC020`).
- `PersistentDataContainer` below 1.14 (`MC021`), Adventure where it is not built in (`MC022`), `BlockData` below 1.13 (`MC023`).
- `io.papermc.paper:paper-api` for 1.16.5 or older (`MB011`).
- A Java target that is newer than what servers for that Minecraft version run (`MB012`).
- `paper-plugin.yml` on a Paper version older than 1.19.3 (`MD006`).

The linter reads the version from the API you compile against. For a plugin that supports a range, that should be the oldest version.

## The 1.13 Flattening

1.13 renamed nearly every material and removed numeric ids. A plugin sits on one side of that line or handles both on purpose:

- compiled against 1.12 without `api-version`: old names, and the server translates them on newer versions;
- compiled against 1.13 or newer with `api-version`: new names only;
- both in one jar: look materials up by name at runtime, or use a library such as XSeries.

Ask "Update my plugin from 1.12 to 1.13+" and Claude goes through the materials, block data and item comparisons with you.

## Forge 1.12.2

Forge 1.12.2 is still used for modpacks. It has little in common with modern Forge: other names, another loader, another build setup. Claude knows the 1.12.2 structure, but looks up the current build tooling before it generates a project: the original ForgeGradle is unsupported, and today's projects use community tooling such as RetroFuturaGradle, or the Cleanroom loader. Moving a 1.12.2 mod to 1.16+ or to NeoForge is a rewrite, and Claude will say so.

## Limits

- The newest versions (1.21.x and 26.x) are covered in the most depth. For versions in between, Claude relies more on looking things up.
- 1.8 to 1.11 are not covered.
- Old server versions no longer get fixes. If you run one, keep it on the last build of that version.
