# Release automation

Confirm current action versions and Gradle plugin versions before use.

## GitHub release on tag (`.github/workflows/release.yml`)

```yaml
name: Release
on:
  push:
    tags: ['v*']
permissions:
  contents: write
jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-java@v6
        with: { distribution: temurin, java-version: '25' }   # 21 for ≤1.21.11
      - uses: gradle/actions/setup-gradle@v6
      - run: ./gradlew build
      - name: Extract changelog section
        run: |
          VERSION="${GITHUB_REF_NAME#v}"
          awk -v v="$VERSION" '/^## \[/{p = index($0, "[" v "]") > 0; next} p' CHANGELOG.md > RELEASE_NOTES.md
      - uses: softprops/action-gh-release@v3
        with:
          body_path: RELEASE_NOTES.md
          files: build/libs/*.jar
```

## Publishing to Modrinth / CurseForge / GitHub in one step

`Kira-NT/mc-publish` action (the repo was renamed from `Kir-Antipov/mc-publish`):
```yaml
      - uses: Kira-NT/mc-publish@v3
        with:
          modrinth-id: <project-id>
          modrinth-token: ${{ secrets.MODRINTH_TOKEN }}
          curseforge-id: <project-id>          # mods only
          curseforge-token: ${{ secrets.CURSEFORGE_TOKEN }}
          files: build/libs/!(*-@(dev|sources|javadoc)).jar
          loaders: paper purpur folia            # or fabric / neoforge / velocity
          game-versions: <mc>                    # the versions you tested, e.g. 26.3
          changelog-file: RELEASE_NOTES.md
```

Gradle alternatives:
- Modrinth: `com.modrinth.minotaur` (`./gradlew modrinth`).
- Hangar: `io.papermc.hangar-publish-plugin` (`./gradlew publishPluginPublicationToHangar`), token `HANGAR_API_TOKEN`.
- SpigotMC: no official upload API, so release notes and the jar are uploaded manually; the GitHub release link can be used as download.

## Dependabot (`.github/dependabot.yml`)

```yaml
version: 2
updates:
  - package-ecosystem: gradle   # or maven
    directory: /
    schedule: { interval: weekly }
    groups:
      all: { patterns: ['*'] }
  - package-ecosystem: github-actions
    directory: /
    schedule: { interval: monthly }
```
Note: bump the Minecraft/Paper API version manually (it is a porting decision, not a routine update). Since 26.x Paper uses `<mc>.build.N-stable` versions, which Dependabot can track within one MC version if you pin a build.

## Version from git tag (optional)

Gradle: derive `version` from `git describe --tags` (e.g. `com.palantir.git-version` plugin) so tags are the single source of truth; fall back to `0.0.0-SNAPSHOT` outside git.
