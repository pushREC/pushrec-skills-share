# pushREC Claude Code Skills

A collection of Claude Code skills for AI-powered content creation, image generation, and product development.

## Skills Included

| Skill | Description |
|-------|-------------|
| **ad-image-prompts** | 186 universal visual frameworks for creating native Facebook/Instagram ad image prompts with awareness-level targeting and emotional architecture |
| **nano-image-prompts** | Prompt engineering for Google's Nano Banana Pro with reasoning-first physics/causality and six-element framework |
| **fal-ai** | FAL AI image and video generation with 16+ models including Seedream, Nano Banana, FLUX, and more |
| **native-ads** | Ultra-native Facebook/Instagram image ad concepts that blend seamlessly into feeds |
| **prd-creator** | Universal PRD engine with 12-phase first-principles protocol, dynamic type routing, and sprint planning |

## Installation

Each skill folder is a standalone Claude Code skill. To install:

1. Copy the desired skill folder to `~/.claude/skills/`
2. The skill will be available in your next Claude Code session

```bash
# Install all skills
cp -r ad-image-prompts ~/.claude/skills/
cp -r nano-image-prompts ~/.claude/skills/
cp -r fal-ai ~/.claude/skills/
cp -r native-ads ~/.claude/skills/
cp -r prd-creator ~/.claude/skills/
```

Or install a single skill:

```bash
cp -r ad-image-prompts ~/.claude/skills/
```

## Usage

Once installed, invoke any skill in Claude Code:

- `/ad-image-prompts` — Generate scroll-stopping ad image concepts
- `/nano-image-prompts` — Create Nano Banana Pro image prompts
- `/fal-ai` — Generate images/videos with FAL AI models
- `/native-ads` — Design native-looking social ad creatives
- `/prd-creator` — Build comprehensive PRDs for any project type

## Requirements

- [Claude Code](https://claude.ai/claude-code) CLI
- For `fal-ai`: Python 3.10+ and a FAL AI API key (`FAL_KEY` env var)

## License

MIT
