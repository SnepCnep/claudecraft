#!/usr/bin/env bash
# Self-tests for the ClaudeCraft scripts and the lint hook. Usage: bash tests/run.sh
# Runs on Linux, macOS and Windows (Git Bash), also from a folder with spaces in its name.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
# Windows Python cannot open /tmp/... or /d/... paths that sit inside a JSON payload, so use native ones.
if command -v cygpath >/dev/null 2>&1; then ROOT="$(cygpath -m "$ROOT")"; T="$(cygpath -m "$T")"; fi

# `python3` is a Microsoft Store stub on many Windows machines: take the first interpreter that really runs.
PY=""
for p in python3 python py; do
  if "$p" -c 'import sys; sys.exit(sys.version_info < (3, 8))' >/dev/null 2>&1; then PY="$p"; break; fi
done
[ -n "$PY" ] || { echo "No working Python 3.8+ found (tried python3, python, py)"; exit 1; }
lint(){ "$PY" -I "$ROOT/scripts/mc-lint.py" "$@"; }
trim(){ "$PY" -I "$ROOT/scripts/trim-log.py" "$@"; }
gen(){  "$PY" -I "$ROOT/scripts/gen-docs.py" "$@"; }

fail=0; ok(){ echo "ok   $1"; }; bad(){ echo "FAIL $1"; fail=1; }
expect(){ if grep -q -- "$2" <<<"$3"; then ok "$1"; else bad "$1 (missing $2)"; fi; }
reject(){ if grep -q -- "$2" <<<"$3"; then bad "$1 (unexpected $2)"; else ok "$1"; fi; }
hook_json(){ printf '{"tool_input":{"file_path":"%s"}}' "$1"; }

# --- Paper 26.x + Folia fixture
mkdir -p "$T/paper/src/main/java/x" "$T/paper/src/main/resources"
echo 'rootProject.name = "x"' > "$T/paper/settings.gradle.kts"
cat > "$T/paper/build.gradle.kts" <<'G'
plugins { java }
dependencies { implementation("io.papermc.paper:paper-api:26.2-R0.1-SNAPSHOT") }
java { toolchain.languageVersion.set(JavaLanguageVersion.of(21)) }
G
printf 'name: X\nversion: 1.0\nmain: x.X\nfolia-supported: true\n' > "$T/paper/src/main/resources/plugin.yml"
cat > "$T/paper/src/main/java/x/X.java" <<'J'
class X { java.util.Map<Player,Integer> m; void a(){ Bukkit.getScheduler().runTask(this, () -> {}); try{}catch(Exception e){}
  Thread.sleep(5); // mc-lint: ignore
  java.util.List<Player> temp; } }
J
out="$(cd "$T/paper" && lint .)"
expect "paper: wrong 26.x artifact"   MB001 "$out"
expect "paper: java 25 required"      MB002 "$out"
expect "paper: api as implementation" MB007 "$out"
expect "paper: folia scheduler"       MC004 "$out"
expect "paper: empty catch"           MC001 "$out"
expect "paper: Player-keyed map"      MC009 "$out"
expect "paper: missing api-version"   MD004 "$out"
reject "paper: ignore comment works"  MC006 "$out"
reject "paper: temp List<Player> ok"  ":4 \[MC009\]" "$out"
set +e
(cd "$T/paper" && lint . --strict >/dev/null); rc=$?
[ $rc -eq 1 ] && ok "paper: --strict exits 1" || bad "paper: --strict exit $rc"
set -e

# --- Fabric legacy (1.21.11) must NOT get 26.x rules
mkdir -p "$T/legacy"
printf 'plugins { id("fabric-loom") version "1.13" }\ndependencies { minecraft("com.mojang:minecraft:1.21.11"); mappings(loom.officialMojangMappings()); modImplementation("a:b:1") }\n' > "$T/legacy/build.gradle.kts"
out="$(cd "$T/legacy" && lint .)"
expect "legacy: zero findings" "findings=0" "$out"

# --- Fabric 26.x
mkdir -p "$T/fab"
printf "plugins { id 'fabric-loom' version '1.15' }\ndependencies {\n  minecraft 'com.mojang:minecraft:26.2'\n  mappings loom.officialMojangMappings()\n  modImplementation 'a:b:1'\n}\n" > "$T/fab/build.gradle"
out="$(cd "$T/fab" && lint .)"
expect "fabric26: new loom id"  MB003 "$out"
expect "fabric26: no mappings"  MB004 "$out"
expect "fabric26: no mod* cfg"  MB005 "$out"

# --- Hook mode
set +e
hook_json "$T/paper/src/main/java/x/X.java" | lint --hook 2>/dev/null; rc=$?
[ $rc -eq 2 ] && ok "hook: exit 2 on findings" || bad "hook: expected exit 2, got $rc"
mkdir -p "$T/plain"; echo 'class B{void x(){try{}catch(Exception e){}}}' > "$T/plain/B.java"
hook_json "$T/plain/B.java" | lint --hook 2>/dev/null; rc=$?
[ $rc -eq 0 ] && ok "hook: silent outside MC projects" || bad "hook: non-MC exit $rc"
hook_json "$T/paper/src/main/java/x/X.java" | CLAUDECRAFT_LINT=off lint --hook 2>/dev/null; rc=$?
[ $rc -eq 0 ] && ok "hook: can be disabled" || bad "hook: disable exit $rc"
hook_json "$T/paper/src/main/java/x/X.java" | CLAUDE_PLUGIN_OPTION_AUTO_LINT=false lint --hook 2>/dev/null; rc=$?
[ $rc -eq 0 ] && ok "hook: auto_lint option off" || bad "hook: auto_lint exit $rc"
echo 'not json' | lint --hook 2>/dev/null; rc=$?
[ $rc -eq 0 ] && ok "hook: tolerates bad input" || bad "hook: bad input exit $rc"
mkdir -p "$T/with space/src"; cp "$T/paper/build.gradle.kts" "$T/with space/"; cp "$T/paper/src/main/java/x/X.java" "$T/with space/src/"
hook_json "$T/with space/src/X.java" | lint --hook 2>/dev/null; rc=$?
[ $rc -eq 2 ] && ok "hook: path with a space" || bad "hook: path with a space exit $rc"

# The command from hooks/hooks.json itself, the way Claude Code runs it.
cmd="$("$PY" -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["hooks"]["PostToolUse"][0]["hooks"][0]["command"])' "$ROOT/hooks/hooks.json")"
err="$(hook_json "$T/paper/src/main/java/x/X.java" | CLAUDE_PLUGIN_ROOT="$ROOT" bash -c "$cmd" 2>&1 >/dev/null)"; rc=$?
[ $rc -eq 2 ] && ok "hooks.json: command reports findings" || bad "hooks.json: expected exit 2, got $rc"
expect "hooks.json: message names the rule" MC004 "$err"
hook_json "$T/plain/B.java" | CLAUDE_PLUGIN_ROOT="$ROOT" bash -c "$cmd" >/dev/null 2>&1; rc=$?
[ $rc -eq 0 ] && ok "hooks.json: command silent when clean" || bad "hooks.json: clean exit $rc"
set -e

# --- trim-log
{ echo "[10:00:00 INFO]: This server is running Paper version 26.2.build.126-stable"
  for i in $(seq 1 3000); do echo "[10:00:00 INFO]: noise $i"; done
  for k in 1 2 3; do echo "[10:01:00 ERROR]: Could not pass event PlayerJoinEvent to X v1 → ✖"
    echo "java.lang.NullPointerException: boom"; echo "	at com.example.x.Join.on(Join.java:42)"
    for i in $(seq 1 30); do echo "	at io.netty.X.y$i(X.java:1)"; done; done
  echo "[10:02:00 ERROR]: [HomesPlus] Database connection failed"
  echo "[10:02:01 WARN]: java.lang.IllegalStateException: pool closed"
  echo "[10:02:01 WARN]: 	at com.example.x.Db.get(Db.java:10)"; } > "$T/latest.log"
out="$(trim "$T/latest.log" -p com.example.x)"
expect "trim: keeps env line"      "Paper version 26.2" "$out"
expect "trim: dedupes repeats"     "(x3)" "$out"
expect "trim: keeps own frame"     "Join.java:42" "$out"
expect "trim: plain ERROR line kept" "\[ERROR\] \[HomesPlus\] Database connection failed" "$out"
expect "trim: logged stack frame kept" "Db.java:10" "$out"
expect "trim: non-ASCII survives"  "PlayerJoinEvent to X v1 →" "$out"
lines=$(wc -l <<<"$out"); [ "$lines" -lt 40 ] && ok "trim: small output ($lines lines)" || bad "trim: output too big ($lines)"
out="$(trim - -p com.example.x < "$T/latest.log")"
expect "trim: reads stdin"         "(x3)" "$out"
set +e
trim "$T/does-not-exist.log" >/dev/null 2>&1; rc=$?
[ $rc -eq 1 ] && ok "trim: missing file exits 1" || bad "trim: missing file exit $rc"
set -e

# --- gen-docs
mkdir -p "$T/docs"
printf "name: X\nversion: 1.0\ncommands:\n  home:\n    description: Go home\n    usage: /<command> [name]\n    permission: x.home\n    aliases: [h]\n  warp:\n    description: \"Warp #1\"\n    aliases:\n    - w\n    - go\npermissions:\n  x.home:\n    description: Use home\n    default: true\n" > "$T/docs/plugin.yml"
out="$(gen "$T/docs/plugin.yml")"
expect "docs: command row"     '`/home` | Go home | `/home \[name\]` | `x.home` | h' "$out"
expect "docs: block-list aliases" '`/warp` | Warp #1 |  |  | w, go' "$out"
reject "docs: list is not a command" '`/aliases`' "$out"
expect "docs: permission row"  '`x.home` | Use home | true' "$out"
printf '# R\n<!-- claudecraft:commands:start -->\nold\n<!-- claudecraft:commands:end -->\nkeep\n' > "$T/docs/README.md"
gen "$T/docs/plugin.yml" --update "$T/docs/README.md" >/dev/null
out="$(cat "$T/docs/README.md")"
expect "docs: update fills block" '`/home`' "$out"
expect "docs: update keeps text"  'keep' "$out"
reject "docs: update drops old"   '^old$' "$out"

# --- the docs stay in step with the code
rules="$(lint --list-rules)"; missing=""
for id in $(awk '{print $1}' <<<"$rules"); do grep -q "\`$id\`" "$ROOT/docs/lint-rules.md" || missing="$missing $id"; done
[ -z "$missing" ] && ok "docs: lint-rules.md lists every rule" || bad "docs: lint-rules.md misses$missing"
n=$(wc -l <<<"$rules" | tr -d ' ')
grep -q "has $n rules" "$ROOT/docs/lint-rules.md" && ok "docs: rule count ($n)" || bad "docs: lint-rules.md should say $n rules"
missing=""
for d in "$ROOT"/skills/*/; do s="$(basename "$d")"; grep -q "\`$s\`" "$ROOT/docs/skills.md" && grep -q "\`$s\`" "$ROOT/README.md" || missing="$missing $s"; done
[ -z "$missing" ] && ok "docs: every skill is in README and docs/skills.md" || bad "docs: skill missing from README or docs/skills.md:$missing"

[ $fail -eq 0 ] && echo "All tests passed." || echo "Some tests failed."
exit $fail
