---
name: mc-docs
description: Generates and updates documentation for a Minecraft plugin or mod from its real code. Produces README sections, a commands and permissions table, a config reference, placeholder lists, a wiki, Javadoc for a public API, and store pages for Modrinth, Hangar and SpigotMC. Use when the user says "write a README", "document my plugin", "commands and permissions list", "Modrinth description", "wiki", "update the docs", or "/mc-docs".
when_to_use: 'Also Dutch requests, e.g. "schrijf een README", "documenteer mijn plugin", "lijst met commando''s en permissies", "Modrinth beschrijving", "wiki maken".'
argument-hint: "[readme | commands | config | store | wiki]"
---

# Documentation

Rule one: **every documented feature, command, permission, placeholder and config key must exist in the code.** Generate from the source of truth. Never write from memory of what the plugin "probably" does.

## 1. Extract facts cheaply

- Commands and permissions from the descriptor, with no model tokens spent:
  ```bash
  python3 ${CLAUDE_PLUGIN_ROOT}/scripts/gen-docs.py <path to plugin.yml or paper-plugin.yml>
  ```
  It prints Markdown tables. Brigadier-registered commands are not in the descriptor: grep for `Commands.literal(`, `literal(` and `.requires(` and add them.
- Config reference: read the default `config.yml` and turn its comments into a key / default / description table.
- Placeholders: grep the PlaceholderAPI expansion's `onRequest` for its cases.
- Supported platforms and versions: from the build file and descriptor (`api-version`, `depends`).
- Version: from the build file.

## 2. Write

**README** (in this order): one-sentence description; feature list of real features only; requirements (server software, Minecraft versions, Java, dependencies marked required or optional); installation; commands and permissions table; config reference or a link; placeholders; building from source; support and license.

**Store page** (Modrinth, Hangar, SpigotMC): same facts, shorter. Lead with what it does for a server owner. Modrinth and Hangar take Markdown; SpigotMC takes BBCode, so provide that variant when asked. Suggest two or three screenshots or a GIF and say what each should show. Pick honest categories and tags, and state the supported versions exactly (1.21.x and 26.x are separate claims).

**Wiki**: one page per feature, plus installation, FAQ built from real issues, and a developer API page when a public API exists.

**API Javadoc**: only on public API types. Say what, when it fires or which thread calls it, and nullability. No Javadoc on trivial getters.

## 3. Style

Plain language, short sentences, no hype words ("seamless", "powerful", "robust"), no emoji walls. Follow the `mc-deslop` doc rules. Write in the language of the existing docs; offer a Dutch version when the user writes Dutch.

## 4. Keep it current

Wrap generated tables in markers so they can be refreshed without touching hand-written text:
```
<!-- claudecraft:commands:start --> … <!-- claudecraft:commands:end -->
```
On "update the docs", regenerate only the marked blocks and report what changed.
