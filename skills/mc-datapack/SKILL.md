---
name: mc-datapack
description: Creates and debugs Minecraft datapacks and resource packs, alone or bundled with a plugin or mod. Covers pack.mcmeta and pack formats, functions, advancements, recipes, loot tables, tags, predicates, custom enchantments, worldgen, item models and custom model data, fonts and sounds, and Paper's datapack and registry support. Use when the user says "make a datapack", "custom recipe", "loot table", "custom enchantment", "resource pack", "custom item texture", "custom model data", "datapack doesn't load", or "/mc-datapack".
when_to_use: 'Also Dutch requests, e.g. "maak een datapack", "eigen recept", "custom enchantment", "resource pack maken", "eigen textuur voor item", "datapack laadt niet".'
paths: ["**/pack.mcmeta", "**/data/*/recipe/**", "**/data/*/function/**"]
---

# Datapacks and resource packs

Data formats change in almost every Minecraft release. **Look up the exact format for the target version before writing JSON** (Minecraft Wiki "Data pack" and "Pack format" pages, the release changelog, or the vanilla data generated from the server jar). Do not trust remembered formats.

## 1. Basics

- Layout: `pack.mcmeta` + `data/<namespace>/…` (datapack) or `assets/<namespace>/…` (resource pack). Use the plugin's own lowercase namespace, never `minecraft`, unless overriding vanilla on purpose.
- `pack.mcmeta`: the pack format number is version-specific, and its declaration changed over time (`pack_format`, later `supported_formats`; since 1.21.9 `min_format`/`max_format` with major.minor numbers). Data pack and resource pack numbers differ. Look up the current scheme and number on the Minecraft Wiki "Pack format" page.
- Folder names became singular in 1.21 (`function`, `recipe`, `loot_table`, `advancement`, `tags/item`). Older versions use plurals. Match the target version.
- Datapacks exist from 1.13. On 1.12 there are only advancements, functions, loot tables and recipes inside the world's `data` folder, in older formats.
- Reference vanilla files: extract them from the server jar or use the official generated-data reports to copy the exact current shape.

## 2. Datapack or code?

| Want | Prefer |
|---|---|
| Recipes, loot tables, advancements, tags, damage types, worldgen | Datapack (data-driven, survives without code) |
| Custom enchantments | Datapack registry entries; on Paper also the Registry API in a bootstrapper (`RegistryEvents`) |
| Logic reacting to players, storage, commands with permissions | Plugin code |
| Custom item looks | Resource pack item model definitions + item components (`item_model`, custom model data component) |

## 3. Shipping a datapack inside a plugin or mod

- **Paper**: a `paper-plugin.yml` plugin can register a bundled datapack in its bootstrapper (`LifecycleEvents.DATAPACK_DISCOVERY`, only inside `PluginBootstrap#bootstrap`, with `registrar().discoverPack(uri, "provided")`). Registry changes use `RegistryEvents.<REGISTRY>.compose()` style handlers in the bootstrapper too; the registry API is still experimental, so take the exact calls from the Paper docs. Registry-backed content (enchantments, and others the API exposes) can also be created in code at bootstrap. Check the current Paper docs for what is supported.
- **Fabric / NeoForge**: mods are datapacks and resource packs already. Put files under `src/main/resources/data/<modid>/` and `assets/<modid>/`. Prefer data generation (`fabric-data-generation-api`, NeoForge `GatherDataEvent`) over hand-written JSON for many files.
- **Bukkit recipes from code** (`Bukkit.addRecipe` with a `NamespacedKey`) are fine for a few dynamic recipes; remove them on disable.

## 4. Resource packs

- Server-sent packs: host the zip over HTTPS, send it with its SHA-1 hash, and handle the status event (declined, failed). Paper and Velocity can send several packs. Do not force a pack unless the server needs it.
- Custom item textures: an item model definition in `assets/<ns>/items/` selected through the item's model component or the custom model data component. The old integer `custom_model_data` overrides in model files are legacy.
- Keep textures small, and credit or license third-party assets.

## 5. Debugging

- A datapack that fails validation is skipped or drops single entries. Read the server log at startup and after `/reload` (trim it with `trim-log.py`): errors name the file and the JSON path.
- `/datapack list` shows whether it is enabled. Check the pack format, folder names (singular or plural), namespace spelling, JSON syntax, and tags that reference missing ids.
- Functions: `/function <ns>:<path>` to test, and `/data get` to inspect.

## 6. Deliver

Write the files for the exact target version, validate the JSON (`python3 -m json.tool`), state the version the pack targets, and give the in-game steps to verify.
