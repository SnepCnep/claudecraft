# Contributing to ClaudeCraft

Thanks for helping out. The two things that help most:

- **Corrections.** A platform changed an API, a version scheme or a repository URL, and a skill still says the old thing.
- **Real bugs.** Claude gave wrong advice with the plugin loaded. Those are worth turning into a checklist item, a lint rule or an eval case.

For both, an issue is fine. A pull request is even better.

## Writing skills

- `SKILL.md` holds short instructions for Claude, written as commands, under roughly 3,000 words. Longer material goes in `references/`, which Claude only reads when it needs it.
- The description of a skill says when to use it, with phrases people really type.
- Don't present a version number as "current". Write it as an example and keep the rule that Claude looks versions up.
- Every line of a skill costs tokens for every user. Leave out what Claude doesn't need, and prefer one table over three paragraphs.
- When you change an API fact, link the official docs in the pull request.

## Tests

`bash tests/run.sh` tests the three scripts and the hook command. It needs Bash and Python 3.8+, takes a few seconds and uses no model. On Windows, run it from Git Bash. CI runs it on Linux, macOS and Windows.

`claude plugin eval .` runs the cases in `evals/`. They check whether Claude gives correct answers for the right Minecraft era with the plugin loaded. This uses model calls on your own account, so run it before a release and not on every change. There is also a manual "Plugin evals" workflow, which needs an `ANTHROPIC_API_KEY` repository secret.

When a user reports wrong advice, add an eval case for it if you can.

## Adding a lint rule

Rules live in `scripts/mc-lint.py` as `(id, regex, condition, message)`. The prefix is `MC` for code, `MB` for build files and `MD` for descriptors.

A rule has to be precise. A noisy rule costs every user tokens on every edit, so when in doubt, leave it out. Each new rule needs a test in `tests/run.sh`. A rule that only applies to some Minecraft versions also needs a test showing it stays quiet on the others: a 26.x rule on a 1.21.x project, a modern-Paper rule on a 1.12.2 project.

## Docs

`docs/lint-rules.md` is generated: run `python3 tests/gen-lint-docs.py` after you add or change a rule. `docs/skills.md` mirrors the skill descriptions and is updated by hand. The tests fail when the lint page is out of date or a skill is missing from the docs.

## Releasing

1. Set the same `version` in `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`.
2. Add an entry for that version to `CHANGELOG.md`.
3. Make sure CI is green. Locally: `claude plugin validate .` and `bash tests/run.sh`.
4. Tag `vX.Y.Z` and push the tag. The release workflow builds `claudecraft.plugin` and attaches it to the GitHub release.
