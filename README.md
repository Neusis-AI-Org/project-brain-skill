# Project Brain skill

The `project-brain` agent skill lets a coding agent read a team's Project Brain. A Project Brain is a GitHub repository that holds the team's rules, requirements and decisions, plus copies of its Jira, Confluence, GitHub and code. A code repository points at its brain with a `.project-brain.json` file at its root, and the agent reads the brain with the GitHub CLI. When the agent has the Project Brain server's tools connected, they are another way to read the brain.

## Requirements

- GitHub CLI 2.106 or newer (`gh --version`), signed in with `gh auth login`. Version 2.106 fixed two `gh skill` security problems: `gh skill update` could install a skill from another repository that reused the skill's name, and `gh skill install` could print terminal control characters taken from remote skill text.
- Read access to the brain repository, or the Project Brain server's tools connected and signed in, which read the brain without the GitHub CLI.

## Install

Neusis Code, Codex, Cursor, GitHub Copilot and other agents that read `~/.agents/skills`:

```
gh skill install Neusis-AI-Org/project-brain-skill project-brain --agent universal --scope user
```

Claude Code:

```
gh skill install Neusis-AI-Org/project-brain-skill project-brain --agent claude-code --scope user
```

Both commands install the latest release and work unchanged in bash, zsh, PowerShell and cmd.

## Update

```
gh skill update project-brain
```

This updates only this skill, and asks before it changes anything.

## Use

Agents load the skill on their own when the repository has a `.project-brain.json` file. To call it directly:

- Neusis Code and Claude Code: `/project-brain`
- Codex: `$project-brain`

To link a repository to a brain, ask your agent: "Use the project-brain skill to link this repo to OWNER/REPO". It checks your access and writes `.project-brain.json`. Commit that file so your teammates use the same brain.

## Releases

Every merge to `main` that changes `skills/` publishes a release, with its notes from [CHANGELOG.md](CHANGELOG.md).

## License

Apache License 2.0. Copyright 2026 Neusis AI GmbH. See [LICENSE](LICENSE). Each release carries the same text as `LICENSE.txt` in the skill folder.
