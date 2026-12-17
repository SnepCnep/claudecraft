---
type: regex
pattern: '^\s*(final\s+)?var\s+\w+\s*=|\brecord\s+[A-Z]\w*\s*\(|\b(List|Set|Map)\.of\('
flags: m
match: not_contains
---
