---
name: mc-config
description: Designs configuration and message files for Minecraft plugins and mods. Covers config.yml layout with comments, typed config classes, validation with clear errors, a reload command, versioned config migrations, messages.yml with MiniMessage and placeholders, and multi-language support (per-player locale). Use when the user says "add a config", "make this configurable", "reload command", "messages file", "translations", "multi-language", "config resets", "config comments disappear", or "/mc-config".
when_to_use: 'Also Dutch requests, e.g. "config toevoegen", "maak dit instelbaar", "berichten aanpasbaar maken", "vertalingen", "Nederlandse taal toevoegen", "config wordt gereset".'
---

# Configuration and messages

Load `mc-platforms` first. Keep the config library the project already uses.

## 1. Config

- **Library**: Bukkit `FileConfiguration` is fine for small plugins. For typed, commented, multi-platform config use Configurate (provided on Paper and Velocity) or BoostedYAML. Fabric/NeoForge: the loader's config system or a JSON/TOML library. Verify versions.
- **Shape**: group by feature, kebab-case keys, a comment above every option with its unit and range, durations as readable strings (`30s`, `5m`), materials and sounds by key.
- **Typed access**: load once into an immutable settings object (a record; a final class on Java 8 targets). Features read that object, never `getConfig().getString(...)` scattered around.
- **Validation at load**: check ranges, enum names, materials and regexes. On a bad value, log one clear line (`config.yml: shop.max-price must be ≥ 0, got -5; using 100`) and fall back to the default. Never crash on a typo.
- **Reload**: `/plugin reload` builds a new settings object and swaps it atomically. Re-register what depends on it (tasks, recipes). Say what needs a restart.
- **Migration**: a `config-version` key. On an older version, back up the file and apply ordered steps that add new keys while keeping user values and comments. Never call `saveConfig()` on a user's file just to add defaults: on Spigot that drops comments.
- **Secrets** (database password, webhook URL, tokens): placeholders in the default file, never logged.

## 2. Messages

- `messages.yml` (or `lang/en.yml`), every player-facing string in it. Code holds keys only.
- Spigot, and Paper below 1.16.5: `&` colour codes through `ChatColor.translateAlternateColorCodes('&', text)` and `String.replace` placeholders. Adventure is not built in there.
- **MiniMessage** on modern Paper, Velocity and Minestom: `<green>Home <name> set.`, with placeholders via `Placeholder.unparsed("name", value)`. Player-supplied values always go through `unparsed` or are escaped, or players inject tags.
- A prefix as a shared placeholder. An empty message means "send nothing".
- Parse templates once at load and cache them.
- PlaceholderAPI / MiniPlaceholders support through `mc-integrations`.

## 3. Multiple languages

- One file per locale (`lang/en.yml`, `lang/nl.yml`), with fallback to English for missing keys.
- Per player: `player.locale()` picks the file, with a configurable default and an optional `/lang` override stored per UUID.
- Or use Adventure's `TranslationStore` with `Component.translatable(key)`, so each client is rendered in its own language.
- Ship new keys in every bundled language. Log missing keys once at startup.
- When writing translations yourself, say they are machine-made and should be checked by a native speaker.

## 4. Deliver

Create the default files, the settings and messages classes, the reload path and the migration step. Move hard-coded strings into the messages file (grep for `sendMessage(` and `sendRichMessage(`). Rebuild with `mc-build`.
