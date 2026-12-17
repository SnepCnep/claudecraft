#!/usr/bin/env python3
"""ClaudeCraft mc-lint: fast, deterministic checks for common Minecraft plugin/mod pitfalls.

It is era-aware (legacy 1.12-1.20.4, 1.20.5-1.21.x, 26.x) and platform-aware (Paper/Folia/Velocity/Fabric...).
It detects these from the nearest build files.

Usage:
  python3 mc-lint.py [paths...]          lint files/directories (default: .)
  python3 mc-lint.py --hook              Claude Code PostToolUse hook mode (reads JSON on stdin)
  python3 mc-lint.py --list-rules        show all rules
On Windows the interpreter is usually called `python` or `py -3` instead of `python3`.
Options:
  --max N        max findings printed (default 40; hook mode 12)
  --strict       exit 1 when findings exist (for CI)

Suppress a finding on one line with a comment containing:  mc-lint: ignore
Disable the automatic hook with env CLAUDECRAFT_LINT=off (or the plugin's auto_lint option).
Standard library only, Python 3.8+.
"""
import json
import os
import re
import sys

BUILD_FILES = ("build.gradle.kts", "build.gradle", "pom.xml", "gradle.properties", "libs.versions.toml")
DESCRIPTORS = ("plugin.yml", "paper-plugin.yml", "bungee.yml", "fabric.mod.json", "velocity-plugin.json",
               "mods.toml", "neoforge.mods.toml", "mcmod.info")
CODE_EXT = (".java", ".kt")
SKIP_DIRS = {".git", ".gradle", "build", "out", "target", "run", "node_modules", ".idea", "bin"}

# ---------------------------------------------------------------- project context

def find_root(start):
    d = os.path.abspath(start if os.path.isdir(start) else os.path.dirname(start))
    best = None
    while True:
        if any(os.path.exists(os.path.join(d, f)) for f in ("settings.gradle.kts", "settings.gradle", "pom.xml", "build.gradle.kts", "build.gradle")):
            best = d
            if any(os.path.exists(os.path.join(d, f)) for f in ("settings.gradle.kts", "settings.gradle")):
                return d
        parent = os.path.dirname(d)
        if parent == d:
            return best or os.path.abspath(start if os.path.isdir(start) else os.path.dirname(start))
        d = parent


def utf8_stdio():
    """Windows consoles and pipes default to a legacy code page; force UTF-8 so paths and § never crash a print."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def relpath(path, cwd):
    """Path relative to cwd when it is inside cwd, else unchanged (also when on another Windows drive)."""
    try:
        rel = os.path.relpath(path, cwd)
    except ValueError:
        return path
    return path if rel.startswith("..") else rel


def read(path, limit=400_000):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read(limit)
    except OSError:
        return ""


def gather_context(root):
    text = ""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        depth = dirpath[len(root):].count(os.sep)
        if depth > 3:
            dirnames[:] = []
        for fn in filenames:
            if fn in BUILD_FILES or fn in DESCRIPTORS:
                text += "\n" + read(os.path.join(dirpath, fn), 100_000)
    ctx = {"paper": False, "spigot": False, "folia": False, "velocity": False, "bungee": False,
           "fabric": False, "neoforge": False, "forge": False, "sponge": False, "minestom": False,
           "era26": False, "mc": None, "mcv": None, "java": None, "unobf_loom": False}
    t = text
    ctx["paper"] = "paper-api" in t or "paperDevBundle" in t or "paper-plugin" in t
    ctx["spigot"] = "spigot-api" in t
    ctx["folia"] = bool(re.search(r"folia-supported\s*:\s*true", t))
    ctx["velocity"] = "velocity-api" in t or "velocitypowered" in t
    ctx["bungee"] = "bungeecord-api" in t
    ctx["fabric"] = "fabric-loom" in t or "fabric.mod.json" in t or '"fabricloader"' in t
    ctx["unobf_loom"] = bool(re.search(r"""net\.fabricmc\.fabric-loom['"]""", t))
    ctx["neoforge"] = "net.neoforged" in t
    ctx["forge"] = "net.minecraftforge" in t or "retrofuturagradle" in t.lower()
    ctx["sponge"] = "spongeapi" in t
    ctx["minestom"] = "net.minestom" in t
    versions = []
    for pat in (r"paper-api:(\d+\.\d+(?:\.\d+)?)", r"paperDevBundle\(\s*['\"](\d+\.\d+(?:\.\d+)?)",
                r"com\.mojang:minecraft:(\d+\.\d+(?:\.\d+)?)", r"minecraft_version\s*=\s*['\"]?(\d+\.\d+(?:\.\d+)?)",
                r"spigot-api:(\d+\.\d+(?:\.\d+)?)", r"minecraft\s*=\s*['\"](\d+\.\d+(?:\.\d+)?)",
                r"minestom:\d{4}\.\d\d\.\d\d\w*-(\d+\.\d+(?:\.\d+)?)",
                r"net\.minecraftforge:forge:(\d+\.\d+(?:\.\d+)?)-", r"mc_?[vV]ersion\s*(?:=|\.set\()\s*['\"](\d+\.\d+(?:\.\d+)?)",
                r"version\s*=\s*['\"](1\.\d+(?:\.\d+)?)-\d+\.\d+\.\d+"):
        versions += re.findall(pat, t)
    # NeoForge versions carry the Minecraft version without the leading "1.": 21.1.x is MC 1.21.1, 26.1.0.x is MC 26.1.
    for major, minor in re.findall(r"neo_?forge_?version\s*=\s*['\"]?(\d+)\.(\d+)", t):
        versions.append(f"{major}.{minor}" if int(major) >= 26 else f"1.{major}.{minor}")
    for v in versions:
        major = v.split(".")[0]
        if major.isdigit() and int(major) >= 26:
            ctx["era26"], ctx["mc"] = True, v
            break
        ctx["mc"] = ctx["mc"] or v
    if re.search(r"velocity-api:4\.", t):
        ctx["velocity4"] = True
    if ctx["mc"]:
        ctx["mcv"] = tuple(int(x) for x in ctx["mc"].split("."))
    ctx["java"] = java_target(t)
    return ctx, t


JAVA_DECL = re.compile(
    r"JavaLanguageVersion\.of\(\s*(\d+)\s*\)"
    r"|\brelease(?:\.set\(|\s*=)\s*(\d+)"
    r"|(?:source|target)Compatibility\s*=\s*(?:JavaVersion\.VERSION_)?['\"]?(?:1[._])?(\d+)"
    r"|<(?:maven\.compiler\.)?(?:source|target|release)>(?:1\.)?(\d+)<"
    r"|<java\.version>(?:1\.)?(\d+)<")


def java_target(text):
    """Lowest Java version the build declares: that is the bytecode level the jar ends up with. None if unknown."""
    found = [int(n) for m in JAVA_DECL.finditer(text) for n in m.groups() if n]
    return min(found) if found else None


def below(c, *version):
    """True when the Minecraft version is known and older than `version`."""
    return c["mcv"] is not None and c["mcv"] < version


def at_least(c, *version):
    return c["era26"] or (c["mcv"] is not None and c["mcv"] >= version)


def java_limit(c):
    """Java version that servers for this Minecraft version run, or None when unknown or 26.x."""
    if c["mcv"] is None or c["era26"]:
        return None
    for limit, java in (((1, 17), 8), ((1, 18), 16), ((1, 20, 5), 17), ((26,), 21)):
        if c["mcv"] < limit:
            return java
    return None

# ---------------------------------------------------------------- rules
# (id, applies_to, regex, condition(ctx, text), message)
JAVA_RULES = [
    ("MC001", r"catch\s*\([^)]*\)\s*\{\s*\}", None, "empty catch block swallows the error; log it with the plugin logger"),
    ("MC002", r"\.printStackTrace\(\)", None, "printStackTrace(): use getLogger()/SLF4J logger with the exception"),
    ("MC003", r"\bChatColor\.|\u00a7[0-9a-fk-or]", lambda c, t: (c["paper"] and not below(c, 1, 16, 5)) or c["velocity"] or c["minestom"],
     "legacy ChatColor/§ codes on an Adventure platform; use Component/MiniMessage"),
    ("MC004", r"Bukkit\.getScheduler\(\)|getServer\(\)\.getScheduler\(\)|new BukkitRunnable\b|\.runTaskTimer\(",
     lambda c, t: c["folia"], "Bukkit scheduler in a folia-supported plugin; use Global/Region/Entity/Async schedulers"),
    ("MC005", r"import\s+javax\.inject\.Inject", lambda c, t: c["velocity"],
     "javax.inject on Velocity: Guice 7 (Velocity 3.5.1+/4) needs com.google.inject.Inject"),
    ("MC006", r"\bThread\.sleep\(", None, "Thread.sleep in plugin code can freeze the server thread; schedule a delayed task"),
    ("MC007", r"\bnew Thread\(", None, "raw new Thread(): use the platform scheduler or an executor shut down on disable"),
    ("MC008", r"(executeQuery|executeUpdate|prepareStatement|execute|addBatch)\(\s*\"[^\"]*\"\s*\+", None,
     "SQL built by string concatenation (injection risk); use PreparedStatement parameters"),
    ("MC009", r"\b(Map|HashMap|ConcurrentHashMap|Set|HashSet)<\s*(Player|Entity|LivingEntity|World|ServerPlayer|ProxiedPlayer)\b", None,
     "collection keyed by Player/Entity/World leaks memory; key by UUID and clean up on quit/unload"),
    ("MC010", r"getBukkitVersion\(\)\.(split|substring|startsWith)|startsWith\(\s*\"1\.", None,
     "version parsing assumes a '1.' prefix; 26.x versions are '26.2' / '26.2.build.N-stable'. Prefer feature detection"),
    ("MC011", r"\.setMetadata\(|\.getMetadata\(\s*\"", lambda c, t: (c["paper"] or c["spigot"]) and not below(c, 1, 14),
     "Metadata API is deprecated/leaky; use PersistentDataContainer or your own UUID map"),
    ("MC012", r"\bPlayerLoginEvent\b", lambda c, t: c["paper"] and at_least(c, 1, 21, 7),
     "PlayerLoginEvent is deprecated on Paper; use PlayerConnectionValidateLoginEvent (or AsyncPlayerPreLoginEvent)"),
    ("MC013", r"getView\(\)\.getTitle\(\)|\.getTitle\(\)\.equals|title\(\)\.equals\(", lambda c, t: c["paper"] or c["spigot"],
     "GUI identified by title (dupe/spoof risk); use a custom InventoryHolder"),
    ("MC014", r"getOfflinePlayer\(\s*(name|playerName|username|args\[\d\])\s*\)", None,
     "getOfflinePlayer(String) may block on a web lookup; resolve async or use cached UUIDs"),
    ("MC015", r"\b(PlayerEntity|ServerPlayerEntity|ClientPlayerEntity|net\.minecraft\.text\.Text|MinecraftClient)\b",
     lambda c, t: c["fabric"] and c["era26"], "Yarn name on 26.x (unobfuscated, Mojang names only): e.g. Player, ServerPlayer, Component, Minecraft"),
    ("MC016", r"\bMessageType\.|\bStyle\.of\(|PlainComponentSerializer\b|TranslationRegistry\b",
     lambda c, t: c["era26"] or c.get("velocity4"), "removed in Adventure 5 (Paper 26.2+/Velocity 4); see platforms.md Adventure 5 notes"),
    ("MC017", r"\bItemGroupEvents\b|\bHudRenderCallback\b|\bColorProviderRegistry\b",
     lambda c, t: c["fabric"] and c["era26"], "Fabric API renamed/removed on 26.x: CreativeModeTabEvents / HudElementRegistry / BlockColorRegistry"),
    ("MC018", r"setCustomModelData\(\s*\d", lambda c, t: c["paper"] and at_least(c, 1, 21, 5),
     "integer CustomModelData is deprecated; use setCustomModelDataComponent"),
    ("MC019", r"catch\s*\(\s*(Exception|Throwable)\s+\w+\s*\)\s*\{\s*return\s+null\s*;\s*\}", None,
     "catch-all returning null hides failures; catch specific exceptions and log"),
    ("MC020", r"\brecord\s+[A-Z]\w*\s*(?:<[^>]*>)?\s*\(|\bvar\s+\w+\s*=|\b(?:List|Set|Map)\.of\(|\"\"\"",
     lambda c, t: c["java"] == 8 and "lombok" not in t,
     "Java 9+ feature in a project that compiles for Java 8 (Minecraft 1.12 to 1.16.5): no records, var, List.of/Map.of or text blocks"),
    ("MC021", r"\bPersistentDataContainer\b|getPersistentDataContainer\(", lambda c, t: (c["paper"] or c["spigot"]) and below(c, 1, 14),
     "PersistentDataContainer exists from 1.14; this project compiles against an older API"),
    ("MC022", r"import\s+net\.kyori\.adventure|MiniMessage\.miniMessage\(",
     lambda c, t: ((c["spigot"] and not c["paper"]) or (c["paper"] and below(c, 1, 16, 5))) and "net.kyori" not in t,
     "Adventure is not built into Spigot or into Paper below 1.16.5; use ChatColor (adventure-platform-bukkit can be shaded but is unmaintained)"),
    ("MC023", r"import\s+org\.bukkit\.block\.data\.|createBlockData\(", lambda c, t: (c["paper"] or c["spigot"]) and below(c, 1, 13),
     "BlockData exists from 1.13 (the Flattening); this project compiles against an older API"),
]
JAVA_ONLY = {"MC020"}  # not for Kotlin sources, where `var` and raw strings are normal

BUILD_RULES = [
    ("MB001", r"paper-api:26\.[\d.]*-R0\.1-SNAPSHOT", None, "26.x Paper uses '26.x.build.N-stable' (or '26.x.build.+'); -R0.1-SNAPSHOT is gone"),
    ("MB002", r"JavaLanguageVersion\.of\(\s*(1[0-9]|2[0-4])\s*\)|<maven\.compiler\.release>(1[0-9]|2[0-4])<|release\.set\(\s*(1[0-9]|2[0-4])\s*\)",
     lambda c, t: c["era26"] and "disableAutoTargetJvm" not in t, "26.x requires Java 25 (or add disableAutoTargetJvm() if deliberately targeting 21)"),
    ("MB003", r"""id\s*\(?\s*['"](?:fabric-loom|net\.fabricmc\.fabric-loom-remap)['"]""", lambda c, t: c["era26"],
     "26.x Fabric uses plugin id 'net.fabricmc.fabric-loom' (non-remapping); the remapping Loom is for 1.21.11 and older"),
    ("MB004", r"^\s*mappings[\s(]", lambda c, t: c["era26"] and c["fabric"], "26.x is unobfuscated: remove the mappings line"),
    ("MB005", r"\bmod(Implementation|CompileOnly|RuntimeOnly|Api)\b", lambda c, t: c["unobf_loom"] or (c["fabric"] and c["era26"]),
     "non-remapping Loom: use implementation/compileOnly/runtimeOnly instead of mod* configurations"),
    ("MB006", r"com\.github\.johnrengelman\.shadow", None, "outdated Shadow plugin id; use com.gradleup.shadow"),
    ("MB007", r"(implementation|api)\s*\(?\s*['\"](io\.papermc\.paper:paper-api|org\.spigotmc:spigot-api|com\.velocitypowered:velocity-api|net\.md-5:bungeecord-api)",
     None, "platform API must be compileOnly (provided), never implementation/shaded"),
    ("MB008", r"\breobfJar\b|reobfArtifactConfiguration", lambda c, t: c["era26"], "reobf does not apply to 26.x; ship the plain jar"),
    ("MB009", r"velocity-api", lambda c, t: "annotationProcessor" not in t and "annotationProcessorPaths" not in t and "kapt" not in t,
     "velocity-api without annotationProcessor: @Plugin won't generate velocity-plugin.json (JDK 23+ needs it explicit)"),
    ("MB010", r"<artifactId>maven-shade-plugin</artifactId>\s*<version>3\.([0-5]\.\d+|6\.0)</version>", lambda c, t: c["era26"],
     "maven-shade-plugin < 3.6.1 cannot read Java 25 classes"),
    ("MB011", r"io\.papermc\.paper:paper-api:1\.(?:[0-9]|1[0-6])(?:\.\d+)?-", None,
     "paper-api up to 1.16.5 is published as 'com.destroystokyo.paper:paper-api'; 'io.papermc.paper' starts at 1.17"),
]

DESCRIPTOR_RULES = [
    ("MD001", r"^permission:\s*$", None, "top-level key is 'permissions:' (plural); 'permission:' is ignored"),
    ("MD002", r"\"fabric\"\s*:", lambda c, t: c["fabric"], "depend on mod id 'fabric-api' (Fabric API no longer provides 'fabric')"),
]

IGNORE = re.compile(r"mc-lint:\s*ignore", re.I)


def check_lines(path, text, rules, ctx, alltext):
    out = []
    lines = text.splitlines()
    joined = "\n".join(lines)
    for rid, pat, cond, msg in rules:
        if not msg or (cond and not cond(ctx, alltext)):
            continue
        rx = re.compile(pat, re.M)
        for m in rx.finditer(joined):
            ln = joined.count("\n", 0, m.start()) + 1
            if IGNORE.search(lines[ln - 1] if ln - 1 < len(lines) else ""):
                continue
            out.append((path, ln, rid, msg))
            if rid in ("MB009",):
                break
    return out


def check_java_level(path, text, ctx):
    """MB012: the jar's bytecode is newer than the Java that servers for this Minecraft version run."""
    limit = java_limit(ctx)
    if limit is None or ctx["java"] is None or ctx["java"] <= limit:
        return []
    for m in JAVA_DECL.finditer(text):
        if any(n and int(n) > limit for n in m.groups()):
            ln = text.count("\n", 0, m.start()) + 1
            if IGNORE.search(text.splitlines()[ln - 1]):
                return []
            return [(path, ln, "MB012", f"Java {ctx['java']} bytecode will not load on the Java {limit} that Minecraft {ctx['mc']} "
                                          f"servers usually run; compile for Java {limit} (toolchain or options.release)")]
    return []


def check_descriptor(path, text, ctx, alltext):
    out = check_lines(path, text, DESCRIPTOR_RULES, ctx, alltext)
    name = os.path.basename(path)
    if name == "paper-plugin.yml" and below(ctx, 1, 19, 3):
        out.append((path, 1, "MD006", "paper-plugin.yml needs Paper 1.19.3+; older servers only read plugin.yml"))
    if name in ("plugin.yml", "paper-plugin.yml") and not below(ctx, 1, 13) and not re.search(r"^api-version\s*:", text, re.M):
        out.append((path, 1, "MD004", "missing api-version (old-API compatibility mode / load warnings)"))
    if name in ("plugin.yml", "paper-plugin.yml") and re.search(r"^version\s*:\s*['\"]?\d", text, re.M) and "${" not in text:
        out.append((path, 1, "MD005", "version hard-coded in descriptor; expand it from the build (processResources) to keep one source of truth"))
    return out


def lint_file(path, ctx, alltext):
    base = os.path.basename(path)
    text = read(path)
    if not text:
        return []
    if base.endswith(".kt"):
        return check_lines(path, text, [r for r in JAVA_RULES if r[0] not in JAVA_ONLY], ctx, alltext)
    if base.endswith(CODE_EXT):
        return check_lines(path, text, JAVA_RULES, ctx, alltext)
    if base in BUILD_FILES:
        return check_lines(path, text, BUILD_RULES, ctx, alltext) + check_java_level(path, text, ctx)
    if base in DESCRIPTORS:
        return check_descriptor(path, text, ctx, alltext)
    return []


def iter_files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
        elif os.path.isdir(p):
            for dirpath, dirnames, filenames in os.walk(p):
                dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
                for fn in filenames:
                    if fn.endswith(CODE_EXT) or fn in BUILD_FILES or fn in DESCRIPTORS:
                        yield os.path.join(dirpath, fn)


def fmt(findings, maxn, cwd):
    findings = sorted(findings, key=lambda f: (f[0], f[1]))
    lines = []
    for path, ln, rid, msg in findings[:maxn]:
        lines.append(f"{relpath(path, cwd)}:{ln} [{rid}] {msg}")
    if len(findings) > maxn:
        lines.append(f"... {len(findings) - maxn} more (run mc-lint.py on the path to see all)")
    return "\n".join(lines)


def main():
    utf8_stdio()
    args = sys.argv[1:]
    if "--list-rules" in args:
        rules = [(rid, msg) for rid, _, _, msg in JAVA_RULES + BUILD_RULES + DESCRIPTOR_RULES if msg]
        rules += [("MB012", "Java target newer than the Java that servers for this Minecraft version run"),
                  ("MD004", "missing api-version (not for projects that compile against 1.12 or older)"),
                  ("MD005", "version hard-coded in descriptor"),
                  ("MD006", "paper-plugin.yml on a Paper version older than 1.19.3")]
        order = {"MC": 0, "MB": 1, "MD": 2}
        for rid, msg in sorted(rules, key=lambda r: (order[r[0][:2]], r[0])):
            print(f"{rid}  {msg}")
        return 0
    hook = "--hook" in args
    strict = "--strict" in args
    maxn = 12 if hook else 40
    if "--max" in args:
        try:
            maxn = int(args[args.index("--max") + 1])
        except (IndexError, ValueError):
            sys.stderr.write("mc-lint: --max needs a number\n")
            return 2
    paths = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--max")]

    if hook:
        if os.environ.get("CLAUDECRAFT_LINT", "").lower() in ("off", "0", "false") or \
           os.environ.get("CLAUDE_PLUGIN_OPTION_AUTO_LINT", "").lower() in ("false", "0", "off"):
            return 0
        try:
            data = json.load(sys.stdin)
        except Exception:
            return 0
        ti = data.get("tool_input") or {}
        fp = ti.get("file_path") or ti.get("path") or ""
        if not fp or not os.path.isfile(fp):
            return 0
        base = os.path.basename(fp)
        if not (base.endswith(CODE_EXT) or base in BUILD_FILES or base in DESCRIPTORS):
            return 0
        ctx, alltext = gather_context(find_root(fp))
        if not any(ctx[k] for k in ("paper", "spigot", "velocity", "bungee", "fabric", "neoforge", "forge", "sponge", "minestom")):
            return 0  # not a Minecraft project: stay silent
        findings = lint_file(fp, ctx, alltext)
        if findings:
            sys.stderr.write("ClaudeCraft mc-lint found likely issues in the file just written "
                             "(fix them, or add 'mc-lint: ignore' on the line if intended):\n"
                             + fmt(findings, maxn, data.get("cwd") or os.getcwd()) + "\n")
            return 2
        return 0

    paths = paths or ["."]
    root = find_root(paths[0])
    ctx, alltext = gather_context(root)
    findings = []
    for f in iter_files(paths):
        findings += lint_file(f, ctx, alltext)
    era = f"26.x ({ctx['mc']})" if ctx["era26"] else (ctx["mc"] or "unknown")
    plats = ",".join(k for k in ("paper", "spigot", "folia", "velocity", "bungee", "fabric", "neoforge", "forge", "sponge", "minestom") if ctx[k]) or "unknown"
    print(f"# mc-lint: platform={plats} mc={era} findings={len(findings)}")
    if findings:
        print(fmt(findings, maxn, os.getcwd()))
    return 1 if (strict and findings) else 0


if __name__ == "__main__":
    sys.exit(main())
