#!/usr/bin/env python3
"""ClaudeCraft log trimmer.

Reduces a Minecraft server/client log or crash report to what matters for
debugging: environment lines, errors, warnings about plugins/mods, and
deduplicated stack traces with only the useful frames.

Usage:
  python3 trim-log.py logs/latest.log
  python3 trim-log.py latest.log --package com.example.myplugin
  python3 trim-log.py crash-2026-12-17.txt --max-lines 150
  cat latest.log | python3 trim-log.py -

On Windows the interpreter is usually called `python` or `py -3` instead of `python3`.
Standard library only. Works with Python 3.8+.
"""
import argparse
import re
import sys
from collections import OrderedDict

ENV_PATTERNS = [
    r"This server is running", r"Starting minecraft server version", r"Loading Minecraft",
    r"Paper version", r"Folia version", r"Purpur version", r"Velocity \d", r"Booting up Velocity",
    r"Loading \d+ mods", r"Fabric Loader", r"NeoForge", r"MinecraftForge", r"Minestom",
    r"Java version", r"Running Java", r"java\.version", r"Operating System",
    r"Minecraft Version:", r"Java Version:",
]
PROBLEM_PATTERNS = [
    r"\bERROR\b", r"\bSEVERE\b", r"\bFATAL\b", r"Exception", r"Error:", r"Could not load",
    r"Could not pass event", r"failed to (load|enable)", r"Error occurred while enabling",
    r"has stopped responding", r"Can't keep up", r"Mixin apply", r"Incompatible mod",
    r"Unsupported API version", r"Ambiguous plugin name", r"Description:",
]
TRACE_LINE = re.compile(r"^\s*(at |Caused by:|Suppressed:|\.\.\. \d+ more|\w[\w.$]*(Exception|Error)\b)")
# Whole log prefix, e.g. "[10:00:00 ERROR]: [MyPlugin] " or "[10:00:00] [Server thread/WARN]: ". Used to find stack frames.
PREFIX = re.compile(r"^\[?(?:\d{1,2}\w{3}\d{4} |\d{4}-\d{2}-\d{2} )?\d{1,2}:\d{2}:\d{2}[^\]]*\]?:?\s*(\[[^\]]*\]:?\s*)*")
# Only the time, keeping the level and the plugin tag, which say how bad a line is and who logged it.
TIMESTAMP = re.compile(r"^\[(?:\d{1,2}\w{3}\d{4} |\d{4}-\d{2}-\d{2} )?\d{1,2}:\d{2}:\d{2}(?:[.,]\d+)?(?: (?P<level>[A-Z]+))?\]:?\s*")
NOISY_FRAME = re.compile(
    r"at (java\.|javax\.|jdk\.|sun\.|com\.sun\.|io\.netty\.|com\.google\.|org\.spongepowered\.asm\.|"
    r"net\.minecraft\.server\.MinecraftServer\.|cpw\.mods\.|org\.objectweb\.)"
)

env_re = re.compile("|".join(ENV_PATTERNS), re.IGNORECASE)
problem_re = re.compile("|".join(PROBLEM_PATTERNS))


def strip_ts(line):
    """'[10:00:00 ERROR]: [MyPlugin] boom' -> '[ERROR] [MyPlugin] boom'"""
    m = TIMESTAMP.match(line)
    if not m:
        return line.rstrip()
    rest = line[m.end():].rstrip()
    return f"[{m.group('level')}] {rest}" if m.group("level") else rest


def bare(line):
    """The line without any log prefix, so a logged stack frame still starts with 'at '."""
    return PREFIX.sub("", line).rstrip()


def collapse_frames(frames, package, keep_head):
    """Keep: first `keep_head` frames, all frames in `package`, all non-noisy frames
    adjacent to package frames, all Caused by lines. Replace gaps with '...'."""
    out, skipped = [], 0
    for i, f in enumerate(frames):
        s = f.strip()
        keep = (
            i < keep_head
            or not s.startswith("at ")
            or (package and package in s)
            or (not NOISY_FRAME.search(s) and i < keep_head * 3)
        )
        if keep:
            if skipped:
                out.append(f"    ... {skipped} frames trimmed")
                skipped = 0
            out.append("    " + s if s.startswith("at ") else s)
        else:
            skipped += 1
    if skipped:
        out.append(f"    ... {skipped} frames trimmed")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="log file path, or - for stdin")
    ap.add_argument("--package", "-p", default="", help="your plugin's base package; its frames are always kept")
    ap.add_argument("--head", type=int, default=6, help="frames kept from the top of each trace (default 6)")
    ap.add_argument("--max-lines", type=int, default=250, help="hard cap on output lines (default 250)")
    args = ap.parse_args()

    # Windows consoles and pipes default to a legacy code page; logs are UTF-8.
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.file == "-":
        lines = [l.rstrip("\r\n") for l in sys.stdin]
    else:
        try:
            with open(args.file, encoding="utf-8", errors="replace") as src:
                lines = [l.rstrip("\r\n") for l in src]
        except OSError as e:
            sys.stderr.write(f"trim-log: cannot read {args.file}: {e.strerror}\n")
            return 1
    total = len(lines)

    env = OrderedDict()
    problems = OrderedDict()  # key -> [count, first_line_no, block]
    i = 0
    while i < total:
        raw = lines[i]
        line = strip_ts(raw)
        if env_re.search(line) and not problem_re.search(line) and len(env) < 15:
            env.setdefault(re.sub(r"^\[INFO\] ", "", line), None)
        if problem_re.search(line) or (i + 1 < total and TRACE_LINE.match(bare(lines[i + 1])) and "at " in lines[i + 1]):
            block = [line]
            j = i + 1
            frames = []
            while j < total and TRACE_LINE.match(bare(lines[j])):
                frames.append(bare(lines[j]))
                j += 1
            block.extend(collapse_frames(frames, args.package, args.head))
            # Deduplicate by message without numbers + first frames
            key = re.sub(r"\d+", "#", line)[:200] + "|" + "|".join(frames[:3])
            if key in problems:
                problems[key][0] += 1
            else:
                problems[key] = [1, i + 1, block]
            i = j
            continue
        i += 1

    out = [f"# trimmed log: {total} lines in, {len(problems)} unique problems found"]
    if env:
        out.append("## Environment")
        out.extend(env.keys())
    out.append("## Problems (first occurrence line number, repeat count)")
    for count, line_no, block in problems.values():
        out.append(f"--- line {line_no}" + (f" (x{count})" if count > 1 else ""))
        out.extend(block)

    if len(out) > args.max_lines:
        cut = len(out) - args.max_lines
        out = out[: args.max_lines] + [f"# ... {cut} more lines cut; rerun with --max-lines or --package to focus"]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
