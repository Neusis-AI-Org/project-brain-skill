# Changelog

Each new `## vX.Y.Z` heading becomes a draft GitHub release when it reaches `main`, with its section as the release notes and the skill as `project-brain.zip`. A repo admin publishes the draft, and `gh skill install` then uses it. A pull request that changes `skills/` must add a new version at the top. Bump the patch number for wording, the minor number for new guidance, and the major number when the `.project-brain.json` marker or the expected brain layout changes incompatibly.

## v0.9.0 - 2026-11-29

- First release. The skill lives in `skills/project-brain/`, so `gh skill install Neusis-AI-Org/project-brain-skill project-brain` finds it.
