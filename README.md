# ClaudeCraft

[![Validate plugin](https://github.com/SnepCnep/claudecraft/actions/workflows/validate.yml/badge.svg)](https://github.com/SnepCnep/claudecraft/actions/workflows/validate.yml)

A Claude plugin for people who write Minecraft plugins and mods. It gives Claude working knowledge of Paper, Spigot, Folia, Velocity, Fabric, NeoForge, Forge, Minestom and Sponge, from Minecraft 1.12 up to the new 26.x versions. It also comes with a linter that catches the mistakes AI models make most often in Minecraft code.

Full documentation is in [docs/](docs/index.md).

## Why it exists

Most AI models learned Minecraft from 1.x code. Ask one for a 26.x project and you get `R0.1-SNAPSHOT` versions, a Java 21 toolchain, Yarn names, `modImplementation` and `javax.inject`. None of that compiles on 26.x. The opposite happens on old servers: ask for a 1.12.2 plugin and you get records, Adventure components and `PersistentDataContainer`, which a Java 8 server from 2017 has never heard of. ClaudeCraft teaches Claude which rules belong to which Minecraft version and checks the code Claude writes.

It is also meant to be cheap to use. Wherever a small script can do the work, the script runs first and Claude only reads what the script points at.

## Supported platforms

| Platform | 1.12 to 1.20.4 | 1.20.5 to 1.21.x | 26.x |
|---|:-:|:-:|:-:|
| Paper, Spigot, Bukkit, Purpur | yes | yes | yes |
| Folia | from 1.19.4 | yes | yes |
| Velocity, BungeeCord (end of life) | yes | yes | yes |
| Fabric | from 1.14 | yes | yes, with the new non-remapping Loom |
| Quilt | from 1.18 | yes | yes |
| Forge | yes, including 1.12.2 | yes | yes |
| NeoForge | from 1.20.2 | yes | yes |
| Minestom | no | yes | yes |
| Sponge | yes | yes | check Sponge's downloads |
| Skript to Java | yes | yes | yes |

The newest versions get the most depth. For 1.12 to 1.20.4 Claude knows the Java version per Minecraft version, which API exists since when, the 1.13 Flattening, and how to support a range of versions in one plugin. See [docs/legacy-versions.md](docs/legacy-versions.md).

## Install

**Claude Code**

```
/plugin marketplace add SnepCnep/claudecraft
/plugin install claudecraft@claudecraft
```

**Claude desktop app or claude.ai**

Download `claudecraft.plugin` from [Releases](https://github.com/SnepCnep/claudecraft/releases), then go to Customize > Plugins > Add > Upload plugin. The skills and agents work there too. The lint hook, the dev-server monitor and the output style only exist in Claude Code.

**Requirements**

- Python 3.8 or newer for the scripts and the lint hook. No extra packages. Without Python the skills still work and the hook stays quiet.
- On Windows the lint hook runs through Git Bash, which comes with [Git for Windows](https://git-scm.com/download/win).
- A JDK that matches your Minecraft version when you want Claude to build: 25 for 26.x, 21 for 1.20.5 to 1.21.11, 17 for 1.18 to 1.20.4, 8 for 1.12 to 1.16.5.

## What you can ask

You don't need to remember skill names. Say what you want and Claude picks the skill. Dutch works too ("review mijn plugin", "mijn plugin laggt").

| Skill | What it does | Example |
|---|---|---|
| `mc-init` | Writes a short project memory into `CLAUDE.md`, so later sessions don't have to explore your project again | `/mc-init` |
| `mc-new-project` | Sets up a new project: build file, descriptor, main class, config, CI | "Create a Paper plugin for 26.2 called HomesPlus" |
| `mc-commands` | Commands with Brigadier, Bukkit or a framework, including subcommands, tab completion and permissions | "Add a /home command with tab completion" |
| `mc-config` | Typed config, validation, reload, config migrations, messages and translations | "Make the messages configurable, with Dutch" |
| `mc-database` | SQLite, MySQL or Redis storage, HikariCP, safe loading and saving of player data, migrations | "Save homes in a database" |
| `mc-gui` | Inventory menus that can't be used to dupe items, Paper Dialogs, Bedrock forms, scoreboards | "Make a paginated shop menu" |
| `mc-datapack` | Datapacks and resource packs: recipes, loot tables, enchantments, item models | "Add a custom recipe as a datapack" |
| `mc-integrations` | Vault, PlaceholderAPI, LuckPerms, WorldGuard, PacketEvents, Geyser, bStats, Discord and others | "Add PlaceholderAPI placeholders" |
| `mc-build` | Builds the jar, fixes Gradle and Maven errors, shading, dev server | "Build my plugin" |
| `mc-code-review` | Bugs, thread safety, leaks and compatibility. Reviews your changes unless you ask for everything | "Review my changes" |
| `mc-deslop` | Cleans up AI-written code: invented or wrong-era APIs, comments that repeat the code, hype in the README | "Deslop this before I commit" |
| `mc-security` | Looks for dupes, crash exploits, missing permission checks, spoofable messages and SQL injection | "Can players dupe items with my GUI?" |
| `mc-performance` | Lag and TPS problems, Spark reports, memory leaks | "My plugin causes lag" |
| `mc-debug` | Reads stack traces and crash logs, finds the cause and fixes it | "Plugin won't enable, see latest.log" |
| `mc-testing` | JUnit, MockBukkit, GameTests, Minestom tests, CI | "Write tests for my home command" |
| `mc-docs` | README, command and permission tables, config reference and store pages, taken from the real code | "Write my Modrinth description" |
| `mc-port` | Spigot to Paper, Paper to Folia, BungeeCord to Velocity, Forge to NeoForge, Bukkit to Fabric, Skript to Java | "Make my plugin Folia compatible" |
| `mc-versioning` | Version bumps, changelogs, Modrinth and Hangar releases, update checkers, updating to a newer Minecraft version (1.12 to 1.13+, 1.21 to 26.x) | "Port my plugin to 26.2" |
| `mc-release-check` | One check before you publish: build, lint, tests, an independent review and a security audit | "Is this ready to release?" |
| `mc-platforms` | The platform and version knowledge the other skills rely on | "Which Java version do I need?" |

## Agents

Agents work in their own context and report back a short result. That keeps big logs out of your conversation, and it means code gets reviewed by something that didn't write it.

| Agent | Job |
|---|---|
| `mc-reviewer` | Second-opinion code review before a release |
| `mc-security-auditor` | Exploit audit: dupes, crashes, permissions, spoofed messages |
| `mc-perf-analyst` | Reads Spark profiles and searches hot code paths for lag causes |
| `mc-test-writer` | Writes and runs tests. Only touches test files and the build file |
| `mc-porter` | Does large ports (1.21 to 26.x, BungeeCord to Velocity) in its own git worktree |
| `mc-scout` | Cheap, fast helper for log scanning and code searches |

The three agents that judge your code (reviewer, security auditor, performance analyst) are not allowed to edit files.

## What runs by itself

These work in Claude Code without you asking.

- **Lint hook.** After Claude writes or edits a Java or Kotlin file, a build file or a plugin descriptor in a Minecraft project, `mc-lint` checks that file against 40 rules. It catches things like a build setup or an API from the wrong Minecraft version, the Bukkit scheduler in a Folia plugin, swallowed exceptions, SQL built by string concatenation, maps keyed by `Player`, menus identified by their title and Yarn names on 26.x. When there is nothing to report you won't notice it. Turn it off with the plugin option `auto_lint` or with `CLAUDECRAFT_LINT=off`.
- **Dev-server monitor.** While a dev server runs, only the error lines from `run/logs/latest.log` reach Claude.
- **`mc-terse` output style.** Short answers, fix first. Pick it in `/config` if you want it.

## The scripts also work without Claude

```bash
python3 scripts/mc-lint.py src/ build.gradle.kts        # add --strict to fail CI on findings
python3 scripts/trim-log.py logs/latest.log --package com.example.myplugin
python3 scripts/gen-docs.py src/main/resources/plugin.yml --update README.md
```

On Windows use `python` or `py -3` instead of `python3`. See [docs/scripts.md](docs/scripts.md) for the options and [docs/lint-rules.md](docs/lint-rules.md) for every rule.

## Keeping token use low

- `/mc-init` saves a short project memory, so Claude doesn't re-read your project every session.
- `mc-lint` finds the common problems without using the model at all.
- `trim-log` turns a log of thousands of lines into the few that matter.
- Reviews look at your `git diff` unless you ask for a full review.
- Searches and log scans go to `mc-scout`, which runs on a cheaper model.
- Library versions Claude looked up are reused for 24 hours.

A tip that helps a lot: install the Java language server plugin as well, so Claude sees compiler errors right after an edit instead of after a full build. `/plugin install jdtls-lsp@claude-plugins-official` (you need `jdtls` installed).

## How far along is it

This is an early release. The scripts have tests that run on Linux, macOS and Windows on every push. The skills are harder to test. There are a handful of evals for them, but the newest skills (`mc-gui`, `mc-database`, `mc-commands`, `mc-config`, `mc-docs`, `mc-datapack` and `mc-release-check`) have seen little real use so far.

Minecraft tooling also changes quickly, and some of what is written here will go out of date. Claude is told to look up version numbers online instead of trusting what is in this repo. If you still get wrong or outdated advice, please open an issue with the "Outdated API info" template.

## Tests

```bash
bash tests/run.sh         # scripts and hook, no model needed
claude plugin eval .      # checks Claude's answers with the plugin loaded (uses your account)
```

## Repository layout

```
.claude-plugin/     plugin.json, marketplace.json, icon
skills/<skill>/     SKILL.md, plus references/ that are only read when needed
agents/             the six agents
hooks/hooks.json    the lint hook
output-styles/      mc-terse
scripts/            mc-lint.py, trim-log.py, gen-docs.py (Python 3, no dependencies)
docs/               documentation, also usable as a GitHub Pages site
evals/              cases for `claude plugin eval`
tests/              self-tests for the scripts and the hook
.github/            CI, release workflow, issue templates
```

## Contributing

Corrections are the most useful thing you can send, because Minecraft APIs keep moving. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT, see [LICENSE](LICENSE).

ClaudeCraft is a community project. It is not affiliated with Mojang, Microsoft, PaperMC, FabricMC, NeoForged or Anthropic.
