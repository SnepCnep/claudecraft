# FAQ

**Do I need to know the skill names?**
No. Describe what you want. The names help when you want to be exact, for example `/mc-release-check`.

**Does it work in Dutch?**
Yes. The skills recognise Dutch requests and Claude answers in your language. Code, identifiers and the plugin's own instructions stay in English.

**Which Minecraft versions are covered?**
Everything from 1.12 up to 26.x. The newest versions (1.21.x and 26.x) get the most depth. For older versions, see [Legacy versions](legacy-versions.md). Claude looks up exact library versions online before writing them into a build file. If it cannot, it writes `TODO_VERSION` and tells you.

**Claude wrote a wrong or outdated API. What now?**
Tell Claude, and it will check against the current API. Then please open an issue with the "Outdated API info" template, so the reference files get fixed for everyone.

**The lint hook flags code that is correct.**
Add `// mc-lint: ignore` on that line. If the rule is wrong in general, open an issue with the rule id. To switch the hook off, see [Automation](automation.md).

**The lint hook does nothing.**
Check these in order. It only runs in Claude Code. It needs Python 3.8 or newer on your PATH, and on Windows also Git for Windows, because the hook runs through Git Bash. It only acts in projects whose build files mention a Minecraft platform. And it says nothing when a file has no findings, which is the normal case.

**The dev-server monitor shows nothing.**
It watches `run/logs/latest.log` relative to the project folder and starts with the `mc-build` skill. If your server logs elsewhere, give Claude the log path and it will use `trim-log.py` instead.

**Are the agents safe to run on my code?**
The reviewing agents cannot edit files. `mc-test-writer` is limited to tests and the build file. `mc-porter` edits code in a separate git worktree and never commits or pushes.

**Can ClaudeCraft write exploits or crash clients?**
No. The security skill and agent describe an exploit only as far as needed to fix it in your own project.

**Does it send my code anywhere?**
The plugin has no servers of its own and no telemetry. The scripts run locally. Claude itself processes what it reads, as in any Claude session, and looks up library versions on the public web.

**Is it official?**
No. ClaudeCraft is a community project, not affiliated with Mojang, Microsoft, PaperMC, FabricMC, NeoForged or Anthropic.

**How do I report a bug or ask for a platform?**
[Open an issue](https://github.com/SnepCnep/claudecraft/issues) and pick the matching template.
