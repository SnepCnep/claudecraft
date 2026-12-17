#!/usr/bin/env python3
"""ClaudeCraft gen-docs: commands and permissions tables from plugin.yml / paper-plugin.yml.

Usage:
  python3 gen-docs.py [path/to/plugin.yml]      print Markdown tables
  python3 gen-docs.py plugin.yml --update README.md
        replace the blocks between
        <!-- claudecraft:commands:start --> / <!-- claudecraft:commands:end -->
        <!-- claudecraft:permissions:start --> / <!-- claudecraft:permissions:end -->

Commands registered in code (Brigadier) are not in the descriptor and are not listed.
On Windows the interpreter is usually called `python` or `py -3` instead of `python3`.
Standard library only (uses PyYAML when installed), Python 3.8+.
"""
import os
import re
import sys


def parse_yaml(text):
    try:
        import yaml  # type: ignore
        data = yaml.safe_load(text)
        return data if isinstance(data, dict) else {}
    except ImportError:
        return mini_yaml(text)
    except Exception:
        return mini_yaml(text)


def scalar(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        return [scalar(x) for x in v[1:-1].split(",") if x.strip()]
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
        return v[1:-1]
    if v in ("true", "false"):
        return v == "true"
    if v in ("{}", ""):
        return {} if v == "{}" else ""
    return v


def mini_yaml(text):
    """Small indentation-based parser: nested maps, scalars, inline and block lists."""
    root = {}
    stack = [(-1, root)]
    pending = None  # (container, key, indent) of the last key written without an inline value
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        line = raw.rstrip()
        if "'" not in line and '"' not in line:
            line = re.sub(r"\s+#.*$", "", line)
        indent = len(line) - len(line.lstrip())
        body = line.strip()
        if body == "-" or body.startswith("- "):
            # A block list belongs to the key above it, indented or at the same level.
            if pending and indent >= pending[2]:
                container, key, _ = pending
                if not isinstance(container.get(key), list):
                    container[key] = []
                container[key].append(scalar(body[1:]))
            continue
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1] if stack else root
        m = re.match(r"^(['\"]?)([^'\":]+(?:\.[^'\":]+)*)\1\s*:\s*(.*)$", body)
        if not m:
            continue
        key, val = m.group(2).strip(), m.group(3)
        if not isinstance(parent, dict):
            continue
        if val == "":
            parent[key] = {}
            stack.append((indent, parent[key]))
            pending = (parent, key, indent)
        else:
            parent[key] = scalar(val)
            pending = None
    return root


def cell(v):
    if isinstance(v, list):
        v = ", ".join(str(x) for x in v)
    if isinstance(v, bool):
        v = "true" if v else "false"
    return str(v if v not in (None, {}, "") else "").replace("|", "\\|").replace("\n", " ")


def commands_table(data):
    cmds = data.get("commands") or {}
    if not isinstance(cmds, dict) or not cmds:
        return ""
    rows = ["| Command | Description | Usage | Permission | Aliases |", "|---|---|---|---|---|"]
    for name in sorted(cmds):
        c = cmds[name] if isinstance(cmds[name], dict) else {}
        usage = cell(c.get("usage", "")).replace("<command>", name)
        rows.append(f"| `/{name}` | {cell(c.get('description'))} | {('`' + usage + '`') if usage else ''} | "
                    f"{('`' + cell(c.get('permission')) + '`') if c.get('permission') else ''} | {cell(c.get('aliases'))} |")
    return "\n".join(rows)


def permissions_table(data):
    perms = data.get("permissions") or {}
    if not isinstance(perms, dict) or not perms:
        return ""
    rows = ["| Permission | Description | Default | Children |", "|---|---|---|---|"]
    for name in sorted(perms):
        p = perms[name] if isinstance(perms[name], dict) else {}
        default = p.get("default", "op")
        children = p.get("children")
        if isinstance(children, dict):
            children = ", ".join(f"`{k}`" for k in children)
        rows.append(f"| `{name}` | {cell(p.get('description'))} | {cell(default)} | {cell(children) if children else ''} |")
    return "\n".join(rows)


def replace_block(text, tag, body):
    start, end = f"<!-- claudecraft:{tag}:start -->", f"<!-- claudecraft:{tag}:end -->"
    if start not in text or end not in text:
        return text, False
    pre, rest = text.split(start, 1)
    _, post = rest.split(end, 1)
    return f"{pre}{start}\n{body}\n{end}{post}", True


def find_descriptor():
    for dirpath, dirnames, filenames in os.walk("."):
        dirnames[:] = [d for d in dirnames if d not in {".git", ".gradle", "build", "target", "out", "run", "node_modules"}]
        for fn in ("paper-plugin.yml", "plugin.yml", "bungee.yml"):
            if fn in filenames:
                return os.path.join(dirpath, fn)
    return None


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    args = sys.argv[1:]
    update = None
    if "--update" in args:
        i = args.index("--update")
        if i + 1 >= len(args):
            sys.stderr.write("gen-docs: --update needs a file to update\n")
            return 1
        update = args[i + 1]
        del args[i:i + 2]
    path = args[0] if args else find_descriptor()
    if not path or not os.path.isfile(path):
        sys.stderr.write("gen-docs: no plugin.yml / paper-plugin.yml found (pass the path)\n")
        return 1
    with open(path, encoding="utf-8", errors="replace") as f:
        data = parse_yaml(f.read())
    ct, pt = commands_table(data), permissions_table(data)
    if update:
        if not os.path.isfile(update):
            sys.stderr.write(f"gen-docs: {update} does not exist\n")
            return 1
        with open(update, encoding="utf-8", newline="") as f:
            text = f.read()
        text, a = replace_block(text, "commands", ct or "_No commands declared in the descriptor._")
        text, b = replace_block(text, "permissions", pt or "_No permissions declared in the descriptor._")
        if not (a or b):
            sys.stderr.write(f"gen-docs: no claudecraft markers in {update}; nothing changed\n")
            return 1
        with open(update, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        print(f"updated {update}: commands={'yes' if a else 'no marker'} permissions={'yes' if b else 'no marker'}")
        return 0
    name, version = data.get("name", "?"), data.get("version", "?")
    print(f"<!-- generated from {os.path.basename(path)}: {name} {version} -->")
    print("## Commands\n\n" + (ct or "_No commands declared in the descriptor (Brigadier commands live in code)._"))
    print("\n## Permissions\n\n" + (pt or "_No permissions declared in the descriptor._"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
