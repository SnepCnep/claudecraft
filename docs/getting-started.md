# Getting started

## Requirements

- Claude Code, the Claude desktop app or claude.ai.
- Python 3.8 or newer for the scripts and the lint hook. No extra packages. Without Python the skills still work and the hook stays quiet.
- On Windows the lint hook runs through Git Bash, which comes with [Git for Windows](https://git-scm.com/download/win).
- For building Minecraft projects: a JDK that matches your Minecraft version (25 for 26.x, 21 for 1.20.5 to 1.21.11, 17 for 1.18 to 1.20.4, 8 for 1.12 to 1.16.5).

## Install

**Claude Code**

```
/plugin marketplace add SnepCnep/claudecraft
/plugin install claudecraft@claudecraft
```

**Claude desktop app or claude.ai**

Download `claudecraft.plugin` from the [Releases page](https://github.com/SnepCnep/claudecraft/releases), then go to Customize > Plugins > Add > Upload plugin. The skills and agents work there too. The hook, the monitor and the output style only exist in Claude Code.

## First steps in a project

1. Open your Minecraft project and run `/mc-init`. Claude writes a short project memory into `CLAUDE.md`: platform, versions, layout and conventions. Later sessions start from that file instead of re-reading your code.
2. Ask in plain language. You don't need the skill names:
   - "Build my plugin"
   - "Review my changes"
   - "Plugin won't enable, see logs/latest.log"
   - "Add a /home command with tab completion"
3. Before you publish, ask "Is this ready to release?". You get a go or no-go with a list of what to fix.

Dutch requests work too, for example "review mijn plugin" or "mijn plugin laggt".

## Starting a new project

Say what you want and for which version:

> Create a Paper plugin for 26.2 called HomesPlus, with a config, a /home command and SQLite storage.

Claude looks up the current library versions, generates the project, and builds it when a JDK is available.

## Updating

```
/plugin marketplace update claudecraft
```

See the [changelog](https://github.com/SnepCnep/claudecraft/blob/main/CHANGELOG.md) for what changed.
