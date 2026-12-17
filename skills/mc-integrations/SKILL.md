---
name: mc-integrations
description: Integrates a Minecraft plugin with popular third-party plugins and services: Vault (economy/permissions/chat), PlaceholderAPI (provide and use placeholders), LuckPerms, WorldGuard/WorldEdit, ProtocolLib/PacketEvents, MiniPlaceholders, Citizens, Geyser/Floodgate, bStats and Discord (DiscordSRV, webhooks). Use when the user says "add Vault support", "hook into PlaceholderAPI", "use LuckPerms", "WorldGuard region check", "bStats", "Bedrock support", "Discord webhook", or "/mc-integrations".
when_to_use: 'Also Dutch requests, e.g. "koppel met Vault", "PlaceholderAPI toevoegen", "LuckPerms gebruiken", "Bedrock-spelers ondersteunen", "Discord webhook".'
argument-hint: "[plugin]"
---

# Third-party integrations

Load `mc-platforms` first. Detailed snippets per integration: `references/integrations.md`.

## Golden rules

1. **Soft dependency by default.** Add to `softdepend:` (plugin.yml) or `dependencies.server.<Name>: { load: BEFORE, required: false }` (paper-plugin.yml). Use `depend:` / `required: true` only when the plugin is useless without it.
2. **Isolate the hook.** Put all code that references the other plugin's classes in its own class (e.g. `hook/VaultHook`). Only load that class after checking the plugin is present and enabled. Otherwise `NoClassDefFoundError` crashes your plugin when it is missing.
   ```java
   if (getServer().getPluginManager().isPluginEnabled("PlaceholderAPI")) {
       new PapiExpansion(this).register();
   }
   ```
3. **`compileOnly` / `provided`**, never shade another plugin's API.
4. **Graceful degradation.** Log one clear info line when a hook is active or missing; disable only the feature that needs it.
5. **Main thread.** Most of these APIs are main-thread only (Vault economy implementations, WorldGuard queries). LuckPerms is thread-safe and async-friendly. PlaceholderAPI `onRequest` can be called from async contexts (e.g. async chat): avoid world access there.
6. **Prefer the modern option** on the platform: LuckPerms API or Bukkit permissions over Vault permissions; MiniPlaceholders for Velocity/Paper Adventure-native placeholders alongside PlaceholderAPI.

## Workflow

1. Look up the current repository and artifact coordinates for each API (they move, e.g. JitPack vs. own repos). Use the version cache from `mc-platforms`.
2. Add repository + `compileOnly` dependency + softdepend entry.
3. Create the hook class and wire it in `onEnable` with the presence check.
4. Add config toggles if the user may want to disable it.
5. Document the integration in README (required/optional, placeholders provided).
6. Build with `mc-build`.
