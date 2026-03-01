---
name: fal-ai
version: 1.3.0
description: >
  Generate and edit images using FAL.ai with 16+ AI models including Nano Banana 2 (Gemini 3.1 Flash Image) and Nano Banana Pro (Gemini 3 Pro Image) for text-to-image, video, and multi-image editing.
  Use when generating AI images (up to 4K), editing with style transfer, creating videos, or processing visual content.
  Aliases: fal, image-gen, ai-images, seedream, flux, banana, nano, gemini, banana2, nano2, flash. Triggers on: AI image generation, Nano Banana, Nano Banana 2, FAL.ai, video generation, image editing, text-to-image.
category: image-visual
tags: [skill]
allowed-tools:
  - Bash
  - Read
  - Write
api_docs: ~/api-docs/fal-ai/
---

# FAL.ai Multi-Model Generation Skill

## API Documentation

For complete endpoint documentation, see:
- `~/api-docs/fal-ai/` - Full FAL.ai API documentation (18 files)
- `~/api-docs/fal-ai/round-3/agent-15-nano-banana-pro.md` - Nano Banana Pro specifics

**MANDATORY**: Before using any new FAL.ai endpoint, check `~/api-docs/fal-ai/` first.

## Quick Reference

| Task | Command |
|------|---------|
| Generate image | `python <SKILLS_ROOT>/fal-ai/scripts/image.py -p "prompt" -m MODEL` |
| Generate video | `python <SKILLS_ROOT>/fal-ai/scripts/video.py -p "prompt" -m MODEL` |
| Edit image | `python <SKILLS_ROOT>/fal-ai/scripts/edit.py -p "prompt" -i "image"` |
| Check job | `python <SKILLS_ROOT>/fal-ai/scripts/status.py -j JOB_ID -m MODEL` |
| Upload file | `python <SKILLS_ROOT>/fal-ai/scripts/upload.py -f "file"` |
| Download | `python <SKILLS_ROOT>/fal-ai/scripts/download.py -u "url"` |
| List models | `python <SKILLS_ROOT>/fal-ai/scripts/image.py --list-models` |

## Model Selection

### Image Models (11)

| Model | Speed | Quality | Cost | Best For |
|-------|-------|---------|------|----------|
| `flux-schnell` | 1-2s | Good | $0.003/MP | Quick drafts, iteration |
| `flux-dev` | 3-5s | Very Good | $0.025/MP | Development, testing |
| `flux-pro` | 5-8s | Excellent | $0.05/MP | Production quality |
| `flux-ultra` | 8-15s | Best | $0.06/img | 4K, maximum quality |
| `seedream` | 3-5s | Excellent | $0.04/img | Artistic, creative |
| `recraft` | 5-10s | Excellent | $0.04/img | Design, vector, logos |
| `ideogram` | 3-5s | Excellent | $0.03/img | Text in images |
| `nano-banana-2` | 2-5s | Ultra | $0.08/img | Fast Google Gemini 3.1 Flash, 4K, text, 5-char consistency |
| `nano-banana-2-edit` | 2-5s | Ultra | $0.08/img | Fast multi-ref editing (up to 14 refs), 5-char consistency |
| `nano-banana-pro` | 3-8s | Ultra | $0.15/img | Max quality Google Gemini 3 Pro, 4K, text, web search |
| `nano-banana-pro-edit` | 3-8s | Ultra | $0.15/img | Max quality multi-ref editing, style transfer (up to 14 refs) |

**Aliases:** `flux`=flux-schnell, `fast`=flux-schnell, `best`=flux-ultra, `4k`=flux-ultra, `text`=ideogram, `vector`=recraft, `artistic`=seedream, `banana2`=nano-banana-2, `nano2`=nano-banana-2, `flash`=nano-banana-2, `gemini-flash`=nano-banana-2, `banana`=nano-banana-pro, `nano`=nano-banana-pro, `gemini`=nano-banana-pro, `style-transfer`=nano-banana-pro-edit

### Video Models (5)

| Model | Duration | Cost | Capabilities |
|-------|----------|------|--------------|
| `veo3` | 4-8s | $0.20-0.40/s | T2V, I2V, Audio |
| `kling` | 5-10s | $0.07-0.14/s | T2V, I2V (cost-effective) |
| `luma-ray` | 5-9s | $0.50-4.00/vid | I2V, HDR/cinematic |
| `wan` | 3-6s | $0.20-0.40/vid | I2V (fast, affordable) |
| `hunyuan` | 5s | $0.40/vid | V2V (video-to-video) |

**Aliases:** `video`=veo3, `cinematic`=veo3, `video-fast`=kling, `animate`=luma-ray, `i2v`=luma-ray, `v2v`=hunyuan

### Model Decision Tree

```
Need FASTEST Google quality? → nano-banana-2 (Gemini 3.1 Flash, $0.08, 2-5s)
Need MAXIMUM Google quality? → nano-banana-pro (Gemini 3 Pro, $0.15, 3-8s)
Need fast multi-ref editing? → nano-banana-2-edit (up to 14 refs, faster/cheaper)
Need max quality multi-ref?  → nano-banana-pro-edit (up to 14 refs, max quality)
Need character consistency?  → nano-banana-2 or nano-banana-pro (up to 5 chars)
Need TEXT rendered in image? → ideogram or nano-banana-2
Need vector/logo/design? → recraft
Need video? → veo3 (quality) or kling (budget)
Need 4K image? → flux-ultra or nano-banana-2
Need fast iteration? → flux-schnell
Need artistic/creative? → seedream
Production image quality? → flux-pro
Animate a photo? → luma-ray or wan
Transform video style? → hunyuan
Style transfer with references? → nano-banana-2-edit or nano-banana-pro-edit
```

## Image Generation

```bash
python <SKILLS_ROOT>/fal-ai/scripts/image.py \
  --prompt "Your description" \
  --model flux-schnell \
  --size square_hd \
  --output .
```

### Image Options

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--prompt` | `-p` | required | Image description |
| `--model` | `-m` | flux-schnell | Model ID or alias |
| `--size` | `-s` | square_hd | Size preset |
| `--num-images` | `-n` | 1 | Batch size (1-6) |
| `--seed` | | random | Reproducibility |
| `--output` | `-o` | . | Output directory |
| `--async` | `-a` | false | Return job ID |
| `--json` | | false | JSON output |
| `--list-models` | | | Show available models |

### Size Presets

| Preset | Dimensions | Best For |
|--------|------------|----------|
| `square` | 1024x1024 | Social posts |
| `square_hd` | 2048x2048 | High-quality square |
| `portrait_4_3` | 1536x2048 | Mobile, posters |
| `portrait_16_9` | 1152x2048 | Phone backgrounds |
| `landscape_4_3` | 2048x1536 | Desktop, prints |
| `landscape_16_9` | 2048x1152 | Presentations |

### Image Examples

```bash
# Fast draft with flux-schnell (default)
python <SKILLS_ROOT>/fal-ai/scripts/image.py \
  -p "A cute cat wearing a tiny hat"

# 4K landscape with best quality
python <SKILLS_ROOT>/fal-ai/scripts/image.py \
  -p "Epic mountain vista at golden hour" \
  -m flux-ultra \
  -s landscape_16_9

# Logo with text rendering
python <SKILLS_ROOT>/fal-ai/scripts/image.py \
  -p "Logo: ACME Corporation, minimalist design" \
  -m ideogram

# Artistic/creative image
python <SKILLS_ROOT>/fal-ai/scripts/image.py \
  -p "Surreal dreamscape with floating islands" \
  -m seedream

# Multiple variations
python <SKILLS_ROOT>/fal-ai/scripts/image.py \
  -p "Cyberpunk portrait" \
  -m flux-pro \
  -n 4 \
  --seed 42

# Nano Banana Pro (Google Gemini 3) - Premium quality
python <SKILLS_ROOT>/fal-ai/scripts/image.py \
  -p "A warm infographic with cream background (#FAF9F5) and terracotta accents (#D97B4A)" \
  -m nano-banana-pro \
  --aspect-ratio 16:9 \
  --resolution 2K

# Nano Banana Pro Edit - Style transfer with reference
python <SKILLS_ROOT>/fal-ai/scripts/edit.py \
  -p "Apply the visual style of Figure 1 to create a new infographic" \
  -i "./style-reference.png" \
  -m nano-banana-pro-edit \
  --resolution 2K
```

## Video Generation

Videos default to **async mode** - returns job ID immediately.

```bash
python <SKILLS_ROOT>/fal-ai/scripts/video.py \
  --prompt "Motion description" \
  --model veo3 \
  --duration 5
```

### Video Options

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--prompt` | `-p` | required | Motion/scene description |
| `--model` | `-m` | veo3 | Model ID or alias |
| `--image` | `-i` | | Input image for I2V |
| `--video` | `-v` | | Input video for V2V |
| `--duration` | `-d` | | Seconds (model-dependent) |
| `--resolution` | `-r` | | 480p/720p/1080p |
| `--aspect-ratio` | | 16:9 | 16:9, 9:16, 1:1 |
| `--audio` | | false | Enable audio (veo3 only) |
| `--sync` | | false | Wait for completion |
| `--output` | `-o` | . | Output directory |

### Video Examples

```bash
# Text-to-video with Veo 3 (async)
python <SKILLS_ROOT>/fal-ai/scripts/video.py \
  -p "Drone shot flying over a modern city at sunset" \
  -m veo3 \
  --duration 5

# Image-to-video (animate a photo)
python <SKILLS_ROOT>/fal-ai/scripts/video.py \
  -p "Gentle camera movement, leaves rustling" \
  -m luma-ray \
  -i ./landscape_photo.jpg

# Budget-friendly video
python <SKILLS_ROOT>/fal-ai/scripts/video.py \
  -p "Cat walking across the room" \
  -m kling \
  --duration 5

# Video-to-video style transfer
python <SKILLS_ROOT>/fal-ai/scripts/video.py \
  -p "Apply anime style to this video" \
  -m hunyuan \
  -v ./input_video.mp4

# With audio generation (veo3 only)
python <SKILLS_ROOT>/fal-ai/scripts/video.py \
  -p "Ocean waves crashing on rocks" \
  -m veo3 \
  --audio \
  --sync
```

## Multi-Image Editing

Edit images using natural language. Reference inputs as "Figure 1", "Figure 2", etc.

```bash
python <SKILLS_ROOT>/fal-ai/scripts/edit.py \
  --prompt "Replace the background with a sunset beach" \
  --images "./photo.jpg" \
  --output ./edited
```

### Edit Examples

```bash
# Background replacement
python <SKILLS_ROOT>/fal-ai/scripts/edit.py \
  -p "Replace background with professional studio" \
  -i "./product.jpg"

# Style transfer
python <SKILLS_ROOT>/fal-ai/scripts/edit.py \
  -p "Apply the style of Figure 2 to Figure 1" \
  -i "./content.jpg" "./style.jpg"

# Multi-image composition
python <SKILLS_ROOT>/fal-ai/scripts/edit.py \
  -p "Put the person from Figure 1 in the scene from Figure 2" \
  -i "person.jpg" "background.jpg"
```

## Async Workflow

Video generation and large batches use async mode by default.

```bash
# 1. Submit job (returns job ID)
python <SKILLS_ROOT>/fal-ai/scripts/video.py \
  -p "A dragon flying over mountains" \
  -m veo3

# Output: Job ID: abc123def456

# 2. Check status
python <SKILLS_ROOT>/fal-ai/scripts/status.py \
  -j abc123def456 \
  -m veo3

# 3. Wait for completion (polls every 2s)
python <SKILLS_ROOT>/fal-ai/scripts/status.py \
  -j abc123def456 \
  -m veo3 \
  --wait \
  --download

# Or for images:
python <SKILLS_ROOT>/fal-ai/scripts/image.py \
  -p "Large batch" \
  -n 6 \
  --async

python <SKILLS_ROOT>/fal-ai/scripts/status.py \
  -j JOB_ID \
  -m flux-schnell \
  --wait
```

## File Upload

Upload local files to FAL.ai CDN:

```bash
python <SKILLS_ROOT>/fal-ai/scripts/upload.py \
  --files "./image1.jpg" "./image2.png" \
  --json
```

**Note:** Edit and video scripts auto-upload local files. Manual upload rarely needed.

## Environment Setup

Requires `FAL_KEY`. Set via:

1. `export FAL_KEY='your-key'`
2. Project `.env`: `FAL_KEY=your-key`
3. Global `<CLAUDE_ENV_FILE>` (Claude default env file): `FAL_KEY=your-key`

## JSON Output

All scripts support `--json`:

```bash
python <SKILLS_ROOT>/fal-ai/scripts/image.py \
  -p "Test" -m flux-schnell --json
```

## References (Load on Demand)

| Need | Load |
|------|------|
| Full model specs | `<SKILLS_ROOT>/fal-ai/references/models-image.md` |
| Video model details | `<SKILLS_ROOT>/fal-ai/references/models-video.md` |
| Advanced parameters | `<SKILLS_ROOT>/fal-ai/references/parameters.md` |
| Cost optimization | `<SKILLS_ROOT>/fal-ai/references/pricing.md` |
| Error handling | `<SKILLS_ROOT>/fal-ai/references/troubleshooting.md` |

## Backward Compatibility

Legacy `generate.py` still works (uses Seedream):

```bash
python <SKILLS_ROOT>/fal-ai/scripts/generate.py \
  -p "A sunset" \
  -s square_hd
```

This is equivalent to:

```bash
python <SKILLS_ROOT>/fal-ai/scripts/image.py \
  -p "A sunset" \
  -m seedream \
  -s square_hd
```

## Script Locations

All scripts in: `<SKILLS_ROOT>/fal-ai/scripts/`

| Script | Purpose |
|--------|---------|
| `image.py` | Multi-model image generation |
| `video.py` | Multi-model video generation |
| `edit.py` | Multi-image editing (Seedream) |
| `status.py` | Async job status checker |
| `upload.py` | File upload to CDN |
| `download.py` | Download images/videos |
| `generate.py` | Legacy (backward compat) |

---

## Verification Checklist (Before Finishing)

- [ ] FAL_KEY environment variable set and valid
- [ ] Image generation completed successfully with expected output
- [ ] Video job submitted or completed with valid job ID
- [ ] Output files saved to correct directory
- [ ] API response format matches specification (success/error structure)
- [ ] No sensitive data exposed in logs or console output
