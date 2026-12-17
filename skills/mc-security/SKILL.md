---
name: mc-security
description: Security and anti-exploit audit for Minecraft plugins and mods: item and money duplication, GUI exploits, crash exploits (books, NBT, packets, huge inputs), command abuse and missing permission checks, spoofed plugin messages and mod network payloads, SQL injection, race conditions in economies, unsafe file and config handling, leaked secrets. Use when the user says "security check", "find dupes", "is my plugin exploitable", "anti-exploit", "audit before release", or "/mc-security".
when_to_use: 'Also Dutch requests, e.g. "beveiligingscheck", "zoek dupes", "kan mijn plugin misbruikt worden", "anti-exploit", "veilig voor release?".'
---

# Security & exploit audit

This skill is for defending the user's own plugin/server. Describe exploits at the level needed to fix them; do not produce weaponized exploit clients or crash payloads.

## Scope

Load `mc-platforms`. Default scope is the whole plugin (security issues hide in old code), but use `mc-scout` to map attack surface first instead of reading everything:
- All input entry points: commands + tab complete, chat/sign/book/anvil text, inventory click/drag/close handlers, interact events, plugin messages / custom payloads, HTTP endpoints, config & data files, database queries.
- All value-creating paths: item giving, currency changes, rewards, shops, trades, auctions, kits, crates.

## Audit passes

Use `references/exploits.md` as the checklist. For each entry point ask: who can trigger it, how often, with what input, from which thread, and what happens if two triggers race or the player disconnects mid-way.

1. **Duplication** – GUI click types, inventory close timing, disconnect during transaction, async + main race, double-click / packet spam, drop-on-death interactions, hopper/dispenser interaction with custom items.
2. **Economy & rewards** – non-atomic check-then-act, negative/NaN/huge amounts, rounding, cooldown bypass via relog, reward claimed twice across servers (network).
3. **Authorization** – missing permission checks in commands, sub-commands, tab completion leaking data, GUI buttons, console-only actions, BungeeCord/Velocity forwarding trusting usernames.
4. **Input & crash** – unbounded string lengths, regex on player input (ReDoS), book/sign/item NBT sizes, huge numbers in arguments, recursive structures, chunk-loading triggered by player input (coordinates far away).
5. **Network** – plugin messages accepted from players (must only accept from backend/proxy), custom payload handlers that trust client-sent entity IDs, positions or item data without validation (distance, ownership, rate limit).
6. **Data** – SQL injection, path traversal in file names, deserialization of untrusted data, secrets (DB passwords, tokens, webhooks) committed or logged, data files writable by players' input.
7. **Supply chain** – shaded libraries with known CVEs (log4j-era versions, old Jackson/SnakeYAML), auto-updaters downloading over HTTP or without hash verification.

For an audit that is independent of the context that wrote the code, delegate to the `mc-security-auditor` agent.

## Output

Findings ordered by severity (Critical = dupe / crash / privilege escalation / data leak). Each: `file:line`, the exploit in one sentence, who can trigger it, the fix (code). Then a short hardening list (rate limits, input caps, audit logging for economy). Offer to apply fixes and to add regression tests via `mc-testing`.
