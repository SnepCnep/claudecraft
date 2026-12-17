# Common build errors

| Symptom | Likely cause | Fix |
|---|---|---|
| `Unsupported class file major version 65` / `release version 21 not supported` | Gradle/Maven running on older JDK than toolchain | Install matching JDK or configure toolchain + `foojay-resolver-convention` plugin in settings.gradle.kts |
| `Could not find io.papermc.paper:paper-api` | Missing Paper repo, or the version format belongs to the wrong era | Add `https://repo.papermc.io/repository/maven-public/`. Use `26.x.build.<N>-stable` / `26.x.build.+` for 26.x and `<mc>-R0.1-SNAPSHOT` for ≤1.21.11 |
| `Could not find io.papermc.paper:paper-api:1.16.5-R0.1-SNAPSHOT` (or any version up to 1.16.5) | The group id changed at 1.17 | `com.destroystokyo.paper:paper-api:<mc>-R0.1-SNAPSHOT` |
| `Could not find net.md-5:bungeecord-chat` with an old `spigot-api`, or a 404 from `oss.sonatype.org` | The old Sonatype snapshot repo was shut down in 2025 | Remove it and add `https://repo.papermc.io/repository/maven-public/`, which serves the old `bungeecord-chat` snapshots |
| `warning: [options] source value 8 is obsolete` | A modern JDK compiling for Java 8 | A warning only; the build is fine |
| `records are not supported in -source 8`, `cannot find symbol ... List.of`, `var` not recognised | Modern Java in a project that targets Java 8 (Minecraft 1.12 to 1.16.5) | Rewrite in Java 8; do not raise the target unless every supported server runs newer Java |
| `No matching toolchains found for ... languageVersion=8` | No JDK 8 installed | Add `foojay-resolver-convention` in settings, or install JDK 8 |
| ForgeGradle 2.3 (Forge 1.12.2) fails on a current Gradle | It only runs on very old Gradle | Use current community tooling for 1.12.2 (look up RetroFuturaGradle) |
| `Could not find org.spigotmc:spigot` (not `-api`) | NMS jar is not on any public repo | Run BuildTools with `--remapped` and use `mavenLocal()`, or switch to paperweight-userdev |
| `cannot find symbol` on Paper-only class while depending on spigot-api | Wrong API artifact | Depend on paper-api |
| Plugin jar is 10+ MB | Platform API or Kotlin stdlib shaded | Use `compileOnly`; for Kotlin use `libraries:` or a Kotlin loader plugin |
| `plugin.yml` contains literal `${version}` | `processResources` expansion missing | Add `filesMatching("plugin.yml") { expand(props) }` |
| `Missing property` in processResources | Other `$` tokens in expanded file | Escape as `\$` or restrict `filesMatching` |
| `NoClassDefFoundError` at runtime for a library | Library not shaded and not provided by server | Shade + relocate, or use `libraries:` / PluginLoader |
| `ClassCastException` / `LinkageError` between two plugins | Same library shaded without relocation | Relocate |
| Velocity `@Plugin` not detected / no `velocity-plugin.json` | Missing `annotationProcessor` | Add velocity-api as `annotationProcessor` |
| Loom: `Failed to setup Minecraft` | Version mismatch MC/loader/mappings or stale cache | Align versions; `./gradlew --refresh-dependencies`; clear `.gradle/loom-cache` |
| Mixin `InvalidInjectionException` at launch | Target method signature changed for this MC version | Update descriptor/target; use MixinExtras; check mappings |
| NeoForge `Mod file ... is missing mods.toml` | Template expansion not run / wrong file name for version | Use `neoforge.mods.toml` (new) vs `mods.toml` (old) and the MDK's `generateModMetadata` task |
| `Execution failed for task ':shadowJar'` with Gradle 9 | Outdated shadow plugin id `com.github.johnrengelman.shadow` | Switch to `com.gradleup.shadow` latest |
| Maven `maven-shade-plugin` overlapping classes warnings | Duplicate transitive deps | Exclude transitive deps or set `minimizeJar` carefully |
| `class file has wrong version 69.0, should be 65.0` / `release version 25 not supported` | 26.x APIs need JDK 25 | Install JDK 25 and set the toolchain to 25, or `disableAutoTargetJvm()` when deliberately targeting 21 |
| Gradle: `No matching variant ... compatible with Java 21 ... declares Java 25` | paper-api/velocity-api 26.x module metadata says JVM 25 | Toolchain 25, or `java { disableAutoTargetJvm() }` if you must target 21 |
| Velocity `@Plugin` processor or Lombok silently does nothing (no `velocity-plugin.json`) on JDK 23+ | javac no longer auto-runs annotation processors | Declare `annotationProcessor(...)` (Gradle) / `annotationProcessorPaths` (Maven) or pass `-proc:full` |
| `maven-shade-plugin`: `Unsupported class file major version 69` | shade plugin older than 3.6.1 | Upgrade maven-shade-plugin to 3.6.1+ |
| Jar from `reobfJar` fails to load on Paper 26.x | Reobfuscation only applies to ≤1.21.11 | Ship the plain `jar`/`shadowJar` output |
| Fabric 26.x: `Could not find method modImplementation()` / `mappings` errors | New non-remapping Loom | Plugin `net.fabricmc.fabric-loom`; remove `mappings`; `implementation`/`compileOnly`; `jar` instead of `remapJar` |
| Fabric 26.x: new Loom needs a newer Gradle | Unobfuscated Loom requires Gradle 9.x | Update the wrapper: `./gradlew wrapper --gradle-version <current 9.x>` |
| `package org.json.simple does not exist` on Paper 1.21.5+ | paper-api no longer exposes json-simple | Use Gson (provided) or declare json-simple yourself |
| Brigadier conflicts / duplicate `com.mojang.brigadier` classes | Brigadier shaded or pulled transitively | Exclude `com.mojang:brigadier`; never shade it (server provides it) |
