# Minecraft 26.x

Minecraft tooling changed a lot in 2026. Most AI models learned from 1.x code and still write it for 26.x projects, where it no longer compiles. ClaudeCraft knows both eras and works out which one your project is in, and `mc-lint` catches code from the wrong era.

The table below is a summary. For your exact version, check the official announcements.

## What changed

| Topic | 1.20.5 to 1.21.11 | 26.x |
|---|---|---|
| Version numbers | `1.21.4` | Year-based: `26.1`, `26.1.2`, `26.2` |
| Java | 21 | 25 |
| Game code | Obfuscated, needs mappings | Not obfuscated, Mojang names |
| Paper dependency | `paper-api:1.21.4-R0.1-SNAPSHOT` | `paper-api:26.3.build.<N>-stable` or the range `26.3.build.+`, with the full version including a patch (`26.1.2.build.+`) |
| Paper internals (NMS) | Reobfuscation for Spigot | No remapping; ship the plain jar |
| Text library | Adventure 4 | Adventure 5 on Paper 26.2+ and Velocity 4 |
| Velocity | 3.x, Java 17 | 4.x, Java 25, Guice 7 (`com.google.inject.Inject`) |
| Fabric Loom | `net.fabricmc.fabric-loom-remap` (or the older `fabric-loom`), `mappings`, `modImplementation`, `remapJar` | `net.fabricmc.fabric-loom`, no `mappings`, `implementation`, `jar` |
| Fabric names | Yarn or Mojang | Mojang only |
| NeoForge versions | `21.x.y` | Four parts, such as `26.1.0.10-beta` |
| Minestom versions | Date-based | `<date>-<mc>`, such as `2026.12.05a-26.2` |

A new Minecraft version starts on Paper with alpha builds only. A range such as `26.4.1.build.+` then gives you an alpha build, so for a release it is safer to pin a `-stable` build.

The examples on this page use 26.2 and 26.3. Newer 26.x versions exist; Claude looks up the current one.

## Typical mistakes ClaudeCraft catches

- A `-R0.1-SNAPSHOT` Paper version on a 26.x project (`MB001`).
- A Java 21 toolchain on a 26.x project (`MB002`).
- The old Loom plugin id, a `mappings` line or `mod*` configurations on 26.x (`MB003` to `MB005`).
- `reobfJar` on 26.x (`MB008`).
- `javax.inject.Inject` on Velocity (`MC005`).
- Yarn class names on Fabric 26.x (`MC015`).
- APIs removed in Adventure 5 (`MC016`).
- Version checks that assume a leading `1.` (`MC010`).

## Porting a project

Ask "Port my plugin to 26.2". Claude follows the checklist in [`port-to-26.md`](https://github.com/SnepCnep/claudecraft/blob/main/skills/mc-versioning/references/port-to-26.md), per platform, and builds after each step. For a large project it can hand the work to the `mc-porter` agent.

Fabric mods that use Yarn names should first move to Mojang names on 1.21.11, and only then to 26.x.

## Supporting both eras

One jar cannot serve both well: the Java version, the API artifacts and the Fabric build differ. Use a shared `common` module with one build per era, or publish separate jars and label them clearly.
