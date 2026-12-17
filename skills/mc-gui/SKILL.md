---
name: mc-gui
description: Builds and fixes in-game menus and UI for Minecraft plugins. Covers inventory GUIs (chest menus, paginated lists, confirm dialogs, shops), anvil/sign input, Paper Dialogs, boss bars, scoreboards, and Bedrock forms via Floodgate, all without dupe bugs. Use when the user says "make a GUI", "inventory menu", "shop menu", "paginated menu", "confirm screen", "dialog", "scoreboard", or "/mc-gui".
when_to_use: 'Also Dutch requests, e.g. "maak een menu", "inventory GUI", "winkelmenu", "bevestigingsscherm", "scorebord maken".'
argument-hint: "[menu type]"
---

# GUIs and menus

Load `mc-platforms` first. Exploit details are in `mc-security/references/exploits.md` (GUI duplication section). Read it before writing click handling.

## 1. Pick the right UI

| Need | Use |
|---|---|
| Pick from items, shops, settings | Inventory GUI (chest, 9–54 slots) |
| Yes/no, forms, text and number input | Paper **Dialog API** on 1.21.7+/26.x (`Dialog.create`, `Audience#showDialog`, `PlayerCustomClickEvent`). Fallback: anvil or sign input |
| Bedrock players (Geyser) | Floodgate forms. Inventory GUIs are awkward on Bedrock |
| Live status | Boss bar, action bar, sidebar scoreboard |
| Fabric/NeoForge server-side | `SimpleMenuProvider` + `ChestMenu`, or a server-side GUI library |
| Minestom | `Inventory` + `InventoryPreClickEvent` |

Before hand-rolling a large menu system, mention mature libraries (verify they support the target version): InventoryFramework, InvUI, Triumph GUI (check that the one you pick has a recent release for the target version). Small menus need no library.

## 2. Inventory GUI architecture (Bukkit/Paper)

1. One class per menu implementing `InventoryHolder`. The holder IS the menu identity. Never compare titles.
2. The menu holds its own state: viewer UUID, page, slot → action map (`Map<Integer, Consumer<InventoryClickEvent>>`).
3. ONE global listener:
   - `InventoryClickEvent`: if `event.getView().getTopInventory().getHolder() instanceof Menu menu`, cancel the event first, then dispatch by raw slot. Cancel for every click type, including clicks in the bottom inventory.
   - `InventoryDragEvent`: cancel if any raw slot is inside the top inventory.
   - `InventoryCloseEvent`: clean up; return input items exactly once.
4. Item-input slots (sell or upgrade menus) are the dupe hotspot. Whitelist those slots explicitly, re-validate items server-side on confirm, and return them on close, quit and plugin disable.
5. Build items once and cache templates. Mark buttons with PDC, not display names. Titles and lore are Adventure components. On legacy targets (PDC arrived in 1.14, Adventure in Paper 1.16.5) identify buttons by slot through the menu's own action map and use `ChatColor` strings.
6. Pagination: content slots + previous/next buttons; clamp the page; refill the same inventory instead of opening a new one (avoids cursor resets and close events).
7. Slow data: open the menu with a loading item, load async, fill on the main thread, and check that the menu is still open.
8. Folia: open and modify the inventory on the player's entity scheduler.

## 3. Deliver

Write the menu base class, the listener and the requested menu. Guard value actions with a per-player processing flag against double clicks. Then run the GUI checklist from `mc-security` on your own code and state the result. Rebuild with `mc-build`.
