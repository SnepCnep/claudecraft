# Scripts

Three Python scripts come with the plugin. They need Python 3.8 or newer and no extra packages. Claude runs them for you, and you can also run them yourself or in CI.

The examples use `python3`. On Windows that is usually `python` or `py -3`.

## mc-lint.py

Fast checks for common Minecraft plugin and mod mistakes. It reads your build files to learn the platform, the Minecraft version and the Java target. That way 26.x-only rules do not fire on 1.21 projects, and a 1.12.2 plugin is not told to replace `ChatColor`.

```bash
python3 scripts/mc-lint.py                 # lint the current project
python3 scripts/mc-lint.py src build.gradle.kts
python3 scripts/mc-lint.py . --strict      # exit code 1 when there are findings (CI)
python3 scripts/mc-lint.py --list-rules
python3 scripts/mc-lint.py src --max 100   # show up to 100 findings instead of 40
```

Output looks like this:

```
# mc-lint: platform=paper,folia mc=26.x (26.2) findings=2
build.gradle.kts:3 [MB002] 26.x requires Java 25 (or add disableAutoTargetJvm() if deliberately targeting 21)
src/main/java/x/Join.java:14 [MC004] Bukkit scheduler in a folia-supported plugin; use Global/Region/Entity/Async schedulers
```

Silence one line with a comment that contains `mc-lint: ignore`. All rules are on the [lint rules](lint-rules.md) page. The rules are regular expressions, so treat a finding as a strong hint and check it in context.

**In GitHub Actions**

```yaml
- uses: actions/checkout@v4
  with: { repository: SnepCnep/claudecraft, path: .claudecraft }
- run: python3 .claudecraft/scripts/mc-lint.py . --strict
```

## trim-log.py

Shrinks a server log or crash report to the lines that matter: version lines, errors, and stack traces with repeated errors merged and library frames cut.

```bash
python3 scripts/trim-log.py logs/latest.log --package com.example.myplugin
cat crash.txt | python3 scripts/trim-log.py -
```

| Option | Meaning |
|---|---|
| `--package`, `-p` | Your base package. Its stack frames are always kept |
| `--head` | Frames kept from the top of each trace (default 6) |
| `--max-lines` | Cap on output lines (default 250) |

## gen-docs.py

Builds Markdown tables of commands and permissions from `plugin.yml` or `paper-plugin.yml`.

```bash
python3 scripts/gen-docs.py src/main/resources/plugin.yml
python3 scripts/gen-docs.py src/main/resources/plugin.yml --update README.md
```

With `--update`, it replaces the text between these markers and leaves the rest of the file alone:

```
<!-- claudecraft:commands:start -->
<!-- claudecraft:commands:end -->

<!-- claudecraft:permissions:start -->
<!-- claudecraft:permissions:end -->
```

Commands registered in code with Brigadier are not in the descriptor, so they are not listed. The `mc-docs` skill adds those by reading the code.
