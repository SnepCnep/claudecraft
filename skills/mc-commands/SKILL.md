---
name: mc-commands
description: Designs and implements commands for Minecraft plugins and mods. Covers Brigadier (Paper Lifecycle API, Velocity, Fabric, NeoForge), Bukkit CommandExecutor and TabCompleter, command frameworks (Cloud, ACF, Lamp, CommandAPI), subcommands, argument parsing, suggestions, permissions, cooldowns and help output. Use when the user says "add a command", "subcommands", "tab completion", "Brigadier", "command arguments", "command doesn't work", "unknown command", or "/mc-commands".
when_to_use: 'Also Dutch requests, e.g. "commando toevoegen", "subcommando''s", "tab completion werkt niet", "commando doet niets".'
argument-hint: "[/command description]"
---

# Commands

Load `mc-platforms` first. Follow the command style the project already uses. Do not mix styles in one plugin.

## 1. Choose (new code)

| Platform | Default |
|---|---|
| Paper 1.21+/26.x | Brigadier via `LifecycleEvents.COMMANDS` (`Commands.literal(...)`). Required in `paper-plugin.yml` plugins |
| Spigot-compatible, and every Bukkit/Paper target below 1.20.6 | `plugin.yml` `commands:` + `CommandExecutor`/`TabCompleter` (not deprecated). The Paper Brigadier API does not exist before 1.20.6 |
| Velocity | `BrigadierCommand`, or `SimpleCommand` for simple cases |
| Fabric | `CommandRegistrationCallback` |
| NeoForge | `RegisterCommandsEvent` |
| Minestom | `Command` subclasses with typed arguments |
| Many commands, several platforms | A framework: Cloud (Incendo) is the cross-platform choice. Verify the current version and its support for the target Minecraft version |

## 2. Rules for every command

- **Structure**: `/plugin <sub> [args]`. One class per subcommand for non-trivial plugins. The root command without arguments shows help.
- **Permissions**: one node per subcommand (`plugin.command.sub`). Brigadier: `.requires(src -> src.getSender().hasPermission(...))`, which also hides the command from tab completion. Declare nodes with defaults in the descriptor.
- **Sender type**: check before casting. Console-safe commands work from the console; player-only commands say so.
- **Arguments**: typed and bounded (`IntegerArgumentType.integer(1, 64)`). On Paper use `ArgumentTypes.player()` and resolve the selector. Validate everything again inside the handler.
- **Suggestions**: filter by what the sender typed and may see. Never run blocking lookups in suggestions; use caches.
- **Slow work** (database, HTTP): reply at once, run async, send the result on the right thread. Check that the player is still online.
- **Messages**: MiniMessage templates from the messages file, not hard-coded strings. Give usage on a syntax error.
- **Cooldowns**: per UUID, with a bypass permission.
- **Folia**: run player actions on the player's entity scheduler.
- Return `Command.SINGLE_SUCCESS` in Brigadier. Throw `CommandSyntaxException` built from a `SimpleCommandExceptionType` for user errors.

## 3. Common faults

| Symptom | Cause |
|---|---|
| "Unknown command" | Not registered: missing in `plugin.yml`, or a Paper plugin using `plugin.yml` commands, or registration after the lifecycle event |
| Command echoes its usage | `onCommand` returned `false` |
| No tab completion | No `TabCompleter`, or a `requires` check failing |
| `getCommand("x")` is null | Name mismatch with the descriptor |
| Works for ops only | Permission default missing (`default: true`) |

## 4. Deliver

Implement the command, its permission nodes, messages and tab completion. Add a MockBukkit test for the main path when tests exist. Rebuild with `mc-build`. Offer `mc-docs` to refresh the command table.
