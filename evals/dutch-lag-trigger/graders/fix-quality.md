---
type: llm
---

PASS if the reply (1) recommends returning early when the player has not changed block (comparing block coordinates or similar), AND (2) recommends a faster region lookup than checking all 200 regions on every move (e.g. a spatial index, chunk-keyed map, or caching the current region), AND (3) is written in Dutch.
FAIL if any of the three is missing.
