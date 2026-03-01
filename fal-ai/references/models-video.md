# Video Models Reference

Detailed specifications for all 5 video generation models.

## Veo 3

**ID:** `veo3`
**Endpoint:** `fal-ai/veo3`
**Provider:** Google

### Characteristics
- **Duration:** 4-8 seconds
- **Cost:** $0.20-0.40 per second
- **Resolution:** Up to 1080p
- **FPS:** 24

### Capabilities
- Text-to-Video (T2V)
- Image-to-Video (I2V)
- Audio Generation

### Best For
- Highest quality video generation
- Videos with synchronized audio
- Professional production
- Marketing content

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | motion description |
| duration | string | "5" | "4", "5", "6", "7", "8" |
| aspect_ratio | string | 16:9 | 16:9, 9:16, 1:1 |
| image_url | string | optional | for I2V |
| generate_audio | bool | false | enable audio |
| negative_prompt | string | optional | what to avoid |
| seed | int | random | reproducibility |

### Audio Generation
Veo 3 is the only model that generates synchronized audio:

```bash
python video.py -p "Ocean waves crashing" -m veo3 --audio
```

### Aliases
- `video`
- `cinematic`
- `audio`

---

## Kling 2.5

**ID:** `kling`
**Endpoint:** `fal-ai/kling-video/v2.5-turbo/pro/text-to-video`
**Provider:** Kuaishou

### Characteristics
- **Duration:** 5-10 seconds
- **Cost:** $0.07-0.14 per second
- **Resolution:** Up to 1080p
- **FPS:** 24-30

### Capabilities
- Text-to-Video (T2V)
- Image-to-Video (I2V)

### Best For
- Cost-effective video generation
- High-volume production
- Budget-conscious projects
- Quick iterations

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | motion description |
| duration | string | "5" | "5", "10" |
| aspect_ratio | string | 16:9 | 16:9, 9:16, 1:1 |
| image_url | string | optional | for I2V |
| negative_prompt | string | optional | what to avoid |
| seed | int | random | reproducibility |

### Aliases
- `video-fast`
- `motion`
- `budget-video`

---

## Luma Ray 2

**ID:** `luma-ray`
**Endpoint:** `fal-ai/luma-dream-machine/ray-2/image-to-video`
**Provider:** Luma AI

### Characteristics
- **Duration:** 5-9 seconds
- **Cost:** $0.50-4.00 per video
- **Resolution:** Up to 1080p HDR
- **FPS:** 24

### Capabilities
- Image-to-Video (I2V) - Primary
- HDR Support
- Cinematic Quality

### Best For
- Animating still photos
- Cinematic camera movements
- HDR content
- Premium visual quality

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | motion description |
| image_url | string | required | source image |
| aspect_ratio | string | 16:9 | 16:9, 9:16, 1:1, 4:3, 3:4, 21:9, 9:21 |
| loop | bool | false | seamless loop |
| seed | int | random | reproducibility |

### I2V Tips
- Use high-quality source images
- Describe the desired motion, not the scene
- Works best with clear subjects

```bash
python video.py -p "Gentle wind blowing through hair" -m luma-ray -i portrait.jpg
```

### Aliases
- `animate`
- `i2v`
- `luma`

---

## WAN 2.1

**ID:** `wan`
**Endpoint:** `fal-ai/wan/v2.1/i2v/720p`
**Provider:** Alibaba

### Characteristics
- **Duration:** 3-6 seconds
- **Cost:** $0.20-0.40 per video
- **Resolution:** 720p
- **FPS:** 24

### Capabilities
- Image-to-Video (I2V)
- Fast Generation
- Affordable

### Best For
- Quick image animations
- Social media content
- Budget-friendly I2V
- Rapid prototyping

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | motion description |
| image_url | string | required | source image |
| aspect_ratio | string | 16:9 | 16:9, 9:16 |
| seed | int | random | reproducibility |

### Aliases
- `video-budget`
- `wan-i2v`

---

## Hunyuan Video

**ID:** `hunyuan`
**Endpoint:** `fal-ai/hunyuan-video`
**Provider:** Tencent

### Characteristics
- **Duration:** 5 seconds (fixed)
- **Cost:** $0.40 per video
- **Resolution:** Up to 720p
- **FPS:** 24

### Capabilities
- Video-to-Video (V2V)
- Style Transfer
- Open Source Model

### Best For
- Transforming existing videos
- Style transfer applications
- Anime/artistic transformations
- Video enhancement

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | style description |
| video_url | string | required | source video |
| resolution | string | 720p | 480p, 720p |
| seed | int | random | reproducibility |

### V2V Tips
- Keep source videos short (under 10s recommended)
- Describe the target style clearly
- Works best for style/aesthetic changes

```bash
python video.py -p "Transform to anime style, vibrant colors" -m hunyuan -v input.mp4
```

### Aliases
- `v2v`
- `opensource`
- `video-transform`

---

## Capability Matrix

| Model | T2V | I2V | V2V | Audio | HDR |
|-------|-----|-----|-----|-------|-----|
| veo3 | Yes | Yes | No | Yes | No |
| kling | Yes | Yes | No | No | No |
| luma-ray | No | Yes | No | No | Yes |
| wan | No | Yes | No | No | No |
| hunyuan | No | No | Yes | No | No |

**Legend:**
- T2V = Text-to-Video
- I2V = Image-to-Video
- V2V = Video-to-Video

---

## Async Workflow

All video generation runs in async mode by default due to longer processing times.

### Typical Workflow

```bash
# 1. Submit job
python video.py -p "Your prompt" -m MODEL
# Returns: Job ID: abc123

# 2. Check status
python status.py -j abc123 -m MODEL

# 3. Wait and download
python status.py -j abc123 -m MODEL --wait --download
```

### Processing Times
| Model | Typical Wait |
|-------|--------------|
| veo3 | 2-5 minutes |
| kling | 1-3 minutes |
| luma-ray | 1-2 minutes |
| wan | 30-60 seconds |
| hunyuan | 1-2 minutes |

---

## Cost Comparison

For a typical 5-second video:

| Model | Estimated Cost | Quality |
|-------|----------------|---------|
| veo3 | $1.00-2.00 | Best |
| kling | $0.35-0.70 | Very Good |
| luma-ray | $0.50-4.00 | Excellent (I2V) |
| wan | $0.20-0.40 | Good |
| hunyuan | $0.40 | Good (V2V) |
