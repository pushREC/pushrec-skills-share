# Pricing Reference

Cost optimization guide for FAL.ai models.

## Image Model Pricing

### Per-Megapixel Models

These models charge based on output resolution:

| Model | Cost/MP | 1024x1024 | 2048x2048 |
|-------|---------|-----------|-----------|
| flux-schnell | $0.003 | $0.003 | $0.012 |
| flux-dev | $0.025 | $0.026 | $0.105 |
| flux-pro | $0.050 | $0.052 | $0.210 |

**Megapixel Calculation:**
```
MP = (width * height) / 1,000,000
Cost = MP * price_per_MP
```

### Per-Image Models

Fixed price regardless of resolution:

| Model | Cost/Image | Notes |
|-------|------------|-------|
| flux-ultra | $0.06 | 4K capable |
| seedream | $0.04 | Up to 4K |
| recraft | $0.04 | Design-focused |
| ideogram | $0.03 | Text rendering |

### Image Cost Comparison

For a single 2048x2048 image:

| Model | Cost | Quality | Speed |
|-------|------|---------|-------|
| flux-schnell | $0.012 | Good | 1-2s |
| flux-dev | $0.105 | Very Good | 3-5s |
| flux-pro | $0.210 | Excellent | 5-8s |
| flux-ultra | $0.060 | Best | 8-15s |
| seedream | $0.040 | Excellent | 3-5s |
| recraft | $0.040 | Excellent | 5-10s |
| ideogram | $0.030 | Excellent | 3-5s |

**Best Value:** flux-schnell for drafts, seedream/ideogram for production

---

## Video Model Pricing

### Per-Second Models

| Model | Cost/Second | 5s Video |
|-------|-------------|----------|
| veo3 | $0.20-0.40 | $1.00-2.00 |
| kling | $0.07-0.14 | $0.35-0.70 |

### Per-Video Models

| Model | Cost/Video | Notes |
|-------|------------|-------|
| luma-ray | $0.50-4.00 | I2V, HDR |
| wan | $0.20-0.40 | I2V, fast |
| hunyuan | $0.40 | V2V only |

### Video Cost Comparison

For a 5-second video:

| Model | Min Cost | Max Cost | Best For |
|-------|----------|----------|----------|
| wan | $0.20 | $0.40 | Budget I2V |
| kling | $0.35 | $0.70 | Budget T2V |
| hunyuan | $0.40 | $0.40 | V2V |
| luma-ray | $0.50 | $4.00 | Premium I2V |
| veo3 | $1.00 | $2.00 | Premium T2V |

---

## Cost Optimization Strategies

### 1. Choose the Right Model

**For Images:**
- Drafts/iteration: flux-schnell ($0.003/MP)
- Production: seedream or ideogram ($0.03-0.04/img)
- Text in images: ideogram ($0.03/img)
- 4K requirement: flux-ultra ($0.06/img)

**For Videos:**
- Budget: kling ($0.07-0.14/s)
- Premium: veo3 ($0.20-0.40/s)
- Animate photos: wan ($0.20-0.40/vid)

### 2. Optimize Resolution

Per-MP models cost more at higher resolutions:

| Resolution | Megapixels | flux-schnell | flux-dev |
|------------|------------|--------------|----------|
| 1024x1024 | 1.0 | $0.003 | $0.025 |
| 1536x1024 | 1.6 | $0.005 | $0.040 |
| 2048x2048 | 4.2 | $0.012 | $0.105 |

**Tip:** Use smaller sizes for drafts, upscale final versions.

### 3. Batch Efficiently

Single API calls are more efficient than multiple small calls:

```bash
# More efficient: single call for 4 images
python image.py -p "Prompt" -n 4 -m flux-schnell

# Less efficient: 4 separate calls
python image.py -p "Prompt" -n 1 -m flux-schnell  # x4
```

### 4. Use Async for Long Jobs

Async mode doesn't affect cost but improves reliability:

```bash
# Recommended for video
python video.py -p "Prompt" -m veo3  # Default async

# For large image batches
python image.py -p "Prompt" -n 6 --async
```

---

## Monthly Budget Examples

### Light Usage (~$5/month)
- 100 flux-schnell images (1024x1024): $0.30
- 50 seedream images: $2.00
- 5 kling videos (5s each): $1.75
- Buffer: $0.95

### Moderate Usage (~$25/month)
- 200 flux-schnell drafts: $0.60
- 100 flux-dev production: $10.50
- 50 seedream artistic: $2.00
- 20 ideogram with text: $0.60
- 10 kling videos: $3.50
- 5 veo3 premium videos: $7.50
- Buffer: $0.30

### Heavy Usage (~$100/month)
- 500 flux-schnell drafts: $1.50
- 300 flux-pro production: $63.00
- 100 seedream/ideogram: $4.00
- 20 veo3 videos: $30.00
- Buffer: $1.50

---

## Cost Tracking

### Monitor Usage

Check FAL.ai dashboard for:
- Current balance
- Usage history
- Cost per endpoint

### JSON Output for Tracking

Use `--json` to capture costs:

```bash
python image.py -p "Test" -m flux-schnell --json > result.json
```

Parse for tracking:
```bash
jq '.model' result.json  # Track which model used
```

---

## Price Changes

FAL.ai pricing may change. Current prices last verified: **2025-12-30**.

**To verify current pricing:**
1. Check FAL.ai pricing page
2. Review model registry: `<SKILLS_ROOT>/fal-ai/resources/registry/`
3. Update JSON files if needed (no code changes required)
