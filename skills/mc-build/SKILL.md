---
name: mc-build
description: Builds, packages and fixes the build of a Minecraft plugin or mod (Gradle or Maven): compiles the jar, configures shading/relocation, resolves dependency and compile errors, sets up dev servers and CI. Use when the user says "build my plugin", "compile", "make the jar", "the build fails", "gradle error", "maven error", "shade dependency", "NoClassDefFoundError after build", "run a test server", or "/mc-build".
when_to_use: 'Also Dutch requests, e.g. "bouw mijn plugin", "maak de jar", "de build faalt", "gradle fout", "start een testserver".'
paths: ["**/build.gradle.kts", "**/build.gradle", "**/pom.xml", "**/gradle.properties"]
---

# Build & package

Load `mc-platforms` to detect the platform and build tool first.

## 1. Run the build

- Gradle: `./gradlew build` (use the wrapper; generate it with `gradle wrapper` if missing). For Paper with shadow, the final jar is the `shadowJar` output.
- Maven: `mvn -B package`.
- Fabric/NeoForge/Forge: `./gradlew build`; the distributable is the remapped jar in `build/libs/` (not `-dev`/`-sources`).
- Check the JDK first (`java -version`) and match it to the project toolchain. If no JDK is available, say so and review the build files statically instead.

## 2. Diagnose failures

Read the first real error, not the last line. Common causes and fixes are in `references/build-errors.md`. Typical order of checks:
1. Wrong Java version / toolchain.
2. Missing repository for a dependency.
3. Platform API scope wrong (`implementation` instead of `compileOnly` → huge jar or conflicts).
4. Version mismatch between Minecraft, loader, mappings and API.
5. Resource expansion failing (`${version}` in descriptor, unescaped `$` in other files).
6. Annotation processor missing (Velocity, Lombok).

Fix the root cause, re-run, repeat until green.

## 3. Verify the jar

After a successful build, inspect the output jar:
```bash
unzip -l build/libs/<name>.jar | head -50
unzip -p build/libs/<name>.jar plugin.yml   # or paper-plugin.yml / fabric.mod.json / velocity-plugin.json
```
Confirm: descriptor present with the real version (no literal `${version}`), main class path correct, shaded libraries relocated (no `org/bstats/` at root, etc.), platform API classes NOT included, jar size plausible.

## 4. Shading rules

- Shade only libraries the server does not provide. Never shade the platform API, Adventure on Paper/Velocity, Gson/Guava on Bukkit, or Fabric API.
- Always relocate shaded libraries to `<group>.libs.<name>` to prevent conflicts with other plugins.
- On Paper, consider `paper-plugin.yml` `loader` or `plugin.yml` `libraries:` (Maven Central only) to download libraries at runtime instead of shading.
- Fabric/NeoForge: use `include(...)` / jar-in-jar instead of shading.

## 5. Dev server & CI

- Paper/Folia: `xyz.jpenilla.run-paper` → `./gradlew runServer` (`runFolia` for Folia). Velocity: `run-velocity`. Fabric/NeoForge: `runServer`/`runClient` tasks.
- Ensure `.github/workflows/build.yml` exists (template in `mc-new-project/references/templates.md`).

## 6. Live dev-server errors

While a dev server runs (`runServer`), ClaudeCraft's `dev-server-errors` monitor streams only error lines from `run/logs/latest.log` into the session. React to those instead of reading the whole log.

## 7. Report

Give the path and size of the final jar, what was fixed, and any warnings worth acting on (deprecations, unchecked operations). Suggest `mc-versioning` if a release is next.
