# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the version numbers follow [SemVer](https://semver.org/).

## [0.4.0] - 2026-12-18

First public release. Versions 0.1 to 0.3 were never published.

### Added
- 20 skills:
  - Foundation: `mc-platforms`, `mc-init`.
  - Building: `mc-new-project`, `mc-build`, `mc-commands`, `mc-config`, `mc-database`, `mc-gui`, `mc-datapack`, `mc-integrations`.
  - Quality: `mc-code-review`, `mc-deslop`, `mc-security`, `mc-performance`, `mc-debug`, `mc-testing`.
  - Releasing: `mc-docs`, `mc-port`, `mc-versioning`, `mc-release-check`.
- 6 agents: `mc-reviewer`, `mc-security-auditor`, `mc-perf-analyst`, `mc-test-writer`, `mc-porter` and `mc-scout`.
- Legacy support from Minecraft 1.12: Java version per Minecraft version, a table of which API exists since when, the 1.13 Flattening, multi-version plugins, Forge 1.12.2, and lint rules that catch modern code in a legacy project.
- Support for both current Minecraft eras: 1.21.x (Java 21, mappings) and 26.x (Java 25, unobfuscated game, new Paper version strings, Adventure 5, Velocity 4 with Guice 7, the non-remapping Fabric Loom, four-part NeoForge versions). Includes a step-by-step 1.21.x to 26.x porting checklist per platform.
- `scripts/mc-lint.py`: 40 checks for code, build files and descriptors that know the platform, the Minecraft version and the Java target. Runs standalone, in CI with `--strict`, and as a hook after Claude edits a file.
- `scripts/trim-log.py`: cuts a server log or crash report down to the errors, with repeated errors merged and library stack frames removed.
- `scripts/gen-docs.py`: command and permission tables from `plugin.yml` or `paper-plugin.yml`, with in-place README updates between markers.
- Dev-server monitor that passes only the error lines from `run/logs/latest.log` to Claude.
- `mc-terse` output style for short answers.
- Dutch trigger phrases for every skill.
- Documentation in `docs/`, usable as a GitHub Pages site.
- Self-tests for the scripts and the hook (`tests/run.sh`, run in CI on Linux, macOS and Windows) and seven eval cases for `claude plugin eval`.
