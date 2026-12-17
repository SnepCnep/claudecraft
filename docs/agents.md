# Agents

An agent is a helper that works in its own context and reports back a short result. That keeps large output (logs, whole-project scans) out of your main conversation, and it lets code be judged by a context that did not write it.

Claude starts an agent when a task fits. You can also ask for one by name: "let mc-security-auditor check the shop code".

| Agent | Job | May edit files? |
|---|---|---|
| `mc-reviewer` | Independent second-opinion code review | No |
| `mc-security-auditor` | Exploit audit: dupes, crash vectors, missing permission checks, spoofed plugin messages, SQL injection | No |
| `mc-perf-analyst` | Reads Spark profiles and thread dumps, scans hot paths for lag causes | No |
| `mc-test-writer` | Writes and runs tests | Test files and the build file only |
| `mc-porter` | Carries out large ports (1.21 to 26.x, BungeeCord to Velocity, Forge to NeoForge) | Yes, in its own git worktree |
| `mc-scout` | Trims logs, finds where things are defined, lists commands and permissions. Runs on a fast, cheap model | No |

## Notes

- The reviewing agents report findings with `file:line` and a fix snippet. Claude applies fixes in the main conversation after you agree.
- `mc-test-writer` never weakens a test to make it pass. A failing test that shows a real bug is reported as a bug.
- `mc-porter` does not commit, tag or push. Where the target platform has no equivalent, it leaves a `// TODO(port):` comment and lists it in its report.
- `mc-release-check` runs the reviewer and the security auditor side by side as part of its gate.
