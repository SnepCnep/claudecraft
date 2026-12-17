#!/usr/bin/env python3
"""Writes docs/lint-rules.md from `mc-lint.py --list-rules`.

  python3 tests/gen-lint-docs.py           rewrite the page
  python3 tests/gen-lint-docs.py --check   exit 1 when the page is out of date
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "docs", "lint-rules.md")


def build():
    out = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts", "mc-lint.py"), "--list-rules"],
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    rules = [line.split("  ", 1) for line in out.strip().splitlines()]

    def table(prefix):
        rows = "\n".join(f"| `{rid}` | {msg.replace('|', chr(92) + '|')} |" for rid, msg in rules if rid.startswith(prefix))
        return "| Rule | What it flags |\n|---|---|\n" + rows

    return f"""# Lint rules

`mc-lint` has {len(rules)} rules. This page is generated from `mc-lint.py --list-rules` with `python3 tests/gen-lint-docs.py`.

Many rules only apply to certain platforms or Minecraft versions. The script works that out from your build files: which platform, which Minecraft version you compile against, and which Java version the build targets. A 1.12.2 plugin is not told to stop using `ChatColor`, and a 26.x plugin is not told that records are too new.

## Code rules (Java and Kotlin)

{table("MC")}

`MC020` is for Java sources only.

## Build file rules

{table("MB")}

## Descriptor rules

{table("MD")}

## Suppressing a finding

Add a comment containing `mc-lint: ignore` on the same line:

```java
Thread.sleep(50); // mc-lint: ignore (runs on our own worker thread)
```

## Proposing a rule

Rules must be precise: a noisy rule costs every user tokens on every edit. See [CONTRIBUTING](https://github.com/SnepCnep/claudecraft/blob/main/CONTRIBUTING.md#adding-a-lint-rule).
"""


def main():
    page = build()
    if "--check" in sys.argv:
        with open(PAGE, encoding="utf-8", newline="") as f:
            current = f.read().replace("\r\n", "\n")
        if current != page:
            sys.stderr.write("docs/lint-rules.md is out of date: run python3 tests/gen-lint-docs.py\n")
            return 1
        return 0
    with open(PAGE, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print("wrote docs/lint-rules.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
