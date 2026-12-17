---
name: mc-testing
description: Writes and runs automated tests for Minecraft plugins and mods: JUnit 5 unit tests, MockBukkit for Bukkit/Paper plugins, Fabric GameTests / NeoForge GameTests, Minestom test environments, and CI test runs. Use when the user says "write tests", "test my plugin", "MockBukkit", "unit test this command/listener", "add CI tests", or "/mc-testing".
when_to_use: 'Also Dutch requests, e.g. "schrijf tests", "test mijn plugin", "unit tests voor dit commando".'
---

# Testing

Load `mc-platforms` first.

## Strategy

1. **Pure logic first** – extract business logic (economy math, parsing, cooldowns, config validation, version comparison) into plain classes without platform dependencies and test them with JUnit 5 + AssertJ. This gives the most value for the least effort.
2. **Platform integration** – per platform:
   - **Bukkit/Paper**: MockBukkit (`testImplementation("org.mockbukkit.mockbukkit:mockbukkit-v<mc>:<version>")`, e.g. `mockbukkit-v26.3`; it trails Paper, so check that one exists for the target, plus the PaperMC repo; versions up to 1.21 used `com.github.seeseemelk:MockBukkit-v<mc>`). `MockBukkit.mock()` in `@BeforeEach`, `MockBukkit.load(MyPlugin.class)`, `server.addPlayer()`, `player.performCommand(...)`, `player.assertSaid(...)`, `MockBukkit.unmock()` in `@AfterEach`. Unsupported methods throw `UnimplementedOperationException` → isolate that code behind an interface. MockBukkit's maintained artifacts follow recent Minecraft versions. Branches for legacy targets (1.12 to 1.20) exist through JitPack but are unmaintained, so for those prefer testing plain classes.
   - **Velocity/BungeeCord**: mock `ProxyServer`/`Player` with Mockito; test handlers as plain methods.
   - **Fabric**: Fabric GameTest API. Set it up in the build with `fabricApi { configureTests { createSourceSet = true; modId = "..."; enableGameTests = true; eula = true } }` and the `fabric-gametest` entrypoint. Server game tests run as part of `./gradlew build`; client tests use `runClientGameTest`. Older versions used `fabric-gametest-api-v1` with a `runGametest` task: check the docs for the version in use.
   - **NeoForge**: on current versions game tests are data (`data/<ns>/test_instance/`) or registered in code through `RegisterGameTestsEvent`; run with `runGameTestServer`. `@GameTestHolder` is the older Forge-era style.
   - **Minestom**: `net.minestom:testing`, versioned like Minestom itself (`<date>-<mc>`). It provides an `Env` test environment (`@EnvTest`, `env.createFlatInstance()`, `env.createPlayer(...)`); check the names against the `testing` module of the version in use.
3. **Database code** – Testcontainers (MySQL/PostgreSQL) or H2 in compatibility mode.
4. **Async code** – make schedulers injectable; in tests run tasks synchronously, or use MockBukkit's `server.getScheduler().performTicks(n)`.

## Rules for good tests

- One behavior per test, descriptive names (`givesCooldownMessageWhenUsedTwiceWithinTenSeconds`).
- Cover the bugs found by `mc-code-review` / `mc-debug` with regression tests.
- No real network calls; stub the update checker.
- Tests must run in CI: ensure `./gradlew test` runs in `.github/workflows/build.yml` with the correct JDK.

For a larger batch of tests, delegate to the `mc-test-writer` agent. It may only touch test files and the build file.

## Deliver

Add the test dependencies to the build, write the tests, run them (`./gradlew test`), fix failures in tests or report real bugs found, and summarize coverage of the important paths.
