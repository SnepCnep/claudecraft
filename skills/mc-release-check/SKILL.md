---
name: mc-release-check
description: Runs a complete pre-release gate for a Minecraft plugin or mod. Checks the build, lint, tests, an independent code review, a security audit, the descriptor and version, the changelog, docs and the release pipeline, then gives a go or no-go with a list of blockers. Use when the user says "is this ready to release", "pre-release check", "check everything before I publish", "release checklist", or "/mc-release-check".
when_to_use: 'Also Dutch requests, e.g. "is dit klaar voor release", "controleer alles voor ik publiceer", "release checklist", "kan dit online".'
---

# Release gate

Run the steps in order. Stop early only when the build is broken. Keep the output short: the user wants a verdict, not a transcript.

## Steps

1. **Build**: `mc-build`. Inspect the final jar (descriptor version expanded, no platform API inside, shaded libraries relocated).
2. **Lint**: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mc-lint.py . --strict`. Triage every finding.
3. **Tests**: run them. No tests at all is a warning, not a blocker; say so.
4. **Review and security in parallel**, each in a fresh context so the code is not graded by its author:
   - `mc-reviewer` agent: full review.
   - `mc-security-auditor` agent: exploit audit.
   - `mc-perf-analyst` agent when the plugin has tick tasks, move or physics listeners, or database access.
5. **Version and changelog**: version bumped according to SemVer since the last tag; `CHANGELOG.md` has an entry for it; no `SNAPSHOT` or `TODO_VERSION` left in a release build.
6. **Descriptor**: `api-version`, dependencies marked hard or soft correctly, permissions with defaults, `folia-supported` only when true, supported Minecraft versions stated honestly.
7. **Docs**: README commands and permissions match the code (`mc-docs` generator); install steps are right for this version.
8. **Hygiene**: no secrets in the repo or default config (`git grep -n -i -E "password|token|secret|webhook" -- . ':!*.md'` and judge the hits); license present; debug logging off by default; update checker default sensible.
9. **Pipeline**: the release workflow exists and its Java version matches the build.

## Verdict

```
RELEASE CHECK: <name> <version>  →  GO | NO-GO
Blockers (must fix):   1. file:line, problem
Warnings (should fix): …
Passed: build, lint, tests (N), review, security, version, docs
```
A blocker is a crash, data loss, dupe, security hole, broken build, failing test, or a wrong version in the jar. Everything else is a warning. Offer to fix the blockers, then re-run only the failed steps. Do not tag, push or publish unless the user asks.
