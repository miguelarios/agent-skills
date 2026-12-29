# Agent Skills

A collection of skills for AI coding agents (Claude Code, Codex, Goose, etc.).

## Install

```bash
# Install all skills to Claude Code, Codex, and Goose
npx skills add -g miguelarios/agent-skills -a claude-code -a codex -a goose -y

# Install a specific skill
npx skills add -g miguelarios/agent-skills -s recipe-manager -a claude-code -a codex -a goose -y
```

### Hermes Agent

```bash
# Subscribe to this repo as a tap, then search/install like any hub skill
hermes skills tap add miguelarios/agent-skills
hermes skills install miguelarios/agent-skills/skills/recipe-manager

# Or install one skill without adding the tap
hermes skills install miguelarios/agent-skills/skills/agent-skill-creator
```

## Update

```bash
# Check for updates
npx skills check

# Pull latest versions
npx skills update
```

## Skills

| Skill | Description |
|-------|-------------|
| [agent-skill-creator](skills/agent-skill-creator/) | Create and iterate on agent skills |
| [recipe-manager](skills/recipe-manager/) | Manage recipes in Obsidian |
| [superwhisper-custom-mode](skills/superwhisper-custom-mode/) | Configure SuperWhisper custom modes |
| [yt-dlp](skills/yt-dlp/) | Download YouTube videos, audio, transcripts and playlists |
