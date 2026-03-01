# Advanced Parameters Reference

Detailed parameter documentation for fine-tuning generation results.

## Common Parameters (All Models)

### prompt
The text description for generation.

| Property | Value |
|----------|-------|
| Type | string |
| Required | Yes |
| Max Length | 2000 characters |

**Tips:**
- Be specific and descriptive
- Include style, mood, lighting details
- For video: describe motion, not just scene
- Avoid ambiguous terms

### seed
Random seed for reproducibility.

| Property | Value |
|----------|-------|
| Type | integer |
| Required | No |
| Default | Random |
| Range | 0 to 2^32-1 |

**Usage:**
```bash
# Generate with seed
python image.py -p "A sunset" --seed 42

# Reproduce same image
python image.py -p "A sunset" --seed 42
```

### num_images
Number of images to generate (image models only).

| Property | Value |
|----------|-------|
| Type | integer |
| Default | 1 |
| Range | 1-6 (model dependent) |

**Note:** Higher counts increase cost proportionally.

---

## Image-Specific Parameters

### image_size
Preset size for output image.

**Standard Presets:**
| Preset | Dimensions | Megapixels |
|--------|------------|------------|
| `square` | 1024x1024 | 1.0 |
| `square_hd` | 2048x2048 | 4.2 |
| `portrait_4_3` | 1536x2048 | 3.1 |
| `portrait_16_9` | 1152x2048 | 2.4 |
| `landscape_4_3` | 2048x1536 | 3.1 |
| `landscape_16_9` | 2048x1152 | 2.4 |

**Seedream-only:**
| Preset | Description |
|--------|-------------|
| `auto_2K` | Auto-optimized up to 2560px |
| `auto_4K` | Maximum quality 4096px |

### aspect_ratio
Used by FLUX Ultra and Ideogram instead of image_size.

| Value | Description |
|-------|-------------|
| `1:1` | Square |
| `16:9` | Standard widescreen |
| `9:16` | Vertical/mobile |
| `4:3` | Traditional |
| `3:4` | Portrait |
| `21:9` | Ultrawide (Ultra only) |

### guidance_scale
Controls prompt adherence vs. creativity.

| Property | Value |
|----------|-------|
| Type | float |
| Default | Model-dependent (3.0-7.5) |
| Range | 1.0-20.0 |

**Effects:**
- Lower (1-3): More creative, less prompt-following
- Medium (4-7): Balanced
- Higher (8+): Strict prompt adherence, may reduce quality

**Supported by:** flux-dev, flux-pro

### num_inference_steps
Number of denoising steps.

| Property | Value |
|----------|-------|
| Type | integer |
| Default | Model-dependent |
| Range | 1-50 |

**Trade-offs:**
- Fewer steps: Faster, lower quality
- More steps: Slower, potentially higher quality (diminishing returns after ~30)

**Supported by:** flux-schnell (1-8), flux-dev (10-50), flux-pro (10-50)

### enable_safety_checker
Toggle NSFW/safety filtering.

| Property | Value |
|----------|-------|
| Type | boolean |
| Default | true |

**Note:** Disabling may still be restricted by FAL.ai policies.

### style (Recraft only)
Visual style preset for Recraft model.

| Value | Description |
|-------|-------------|
| `realistic_image` | Photorealistic |
| `digital_illustration` | Digital art |
| `vector_illustration` | Clean vector |
| `icon` | Icon/logo style |

```bash
python image.py -p "App icon for music player" -m recraft --style icon
```

### magic_prompt_option (Ideogram only)
Automatic prompt enhancement.

| Value | Description |
|-------|-------------|
| `AUTO` | System decides |
| `ON` | Always enhance |
| `OFF` | Use exact prompt |

---

## Video-Specific Parameters

### duration
Video length in seconds.

| Model | Options | Default |
|-------|---------|---------|
| veo3 | 4, 5, 6, 7, 8 | 5 |
| kling | 5, 10 | 5 |
| luma-ray | 5-9 | 5 |
| wan | 3-6 | 5 |
| hunyuan | 5 (fixed) | 5 |

### resolution
Output video resolution.

| Value | Dimensions | Models |
|-------|------------|--------|
| `480p` | 854x480 | hunyuan |
| `720p` | 1280x720 | all |
| `1080p` | 1920x1080 | veo3, kling, luma-ray |

### aspect_ratio (video)
Video aspect ratio.

| Value | Use Case |
|-------|----------|
| `16:9` | Standard landscape |
| `9:16` | Vertical/TikTok/Reels |
| `1:1` | Square/Instagram |
| `4:3` | Traditional |
| `21:9` | Cinematic ultrawide |

### image_url
Source image for Image-to-Video (I2V).

| Property | Value |
|----------|-------|
| Type | string (URL) |
| Required | For I2V models |
| Formats | JPEG, PNG, WebP |

**Auto-upload:** Local files are automatically uploaded when using `--image`:
```bash
python video.py -p "Animate" -m luma-ray -i ./photo.jpg
```

### video_url
Source video for Video-to-Video (V2V).

| Property | Value |
|----------|-------|
| Type | string (URL) |
| Required | For hunyuan |
| Formats | MP4, WebM |
| Max Size | 100MB |

### generate_audio (veo3 only)
Enable synchronized audio generation.

| Property | Value |
|----------|-------|
| Type | boolean |
| Default | false |

```bash
python video.py -p "Thunderstorm with rain" -m veo3 --audio
```

### negative_prompt
What to avoid in generation.

| Property | Value |
|----------|-------|
| Type | string |
| Required | No |
| Max Length | 1000 characters |

**Example:**
```bash
python video.py -p "Beautiful landscape" --negative-prompt "people, text, watermark"
```

### loop (luma-ray only)
Generate seamless looping video.

| Property | Value |
|----------|-------|
| Type | boolean |
| Default | false |

---

## Edit-Specific Parameters

### images
List of input images for editing.

| Property | Value |
|----------|-------|
| Type | array of URLs/paths |
| Required | Yes |
| Max Count | 10 |

Reference images in prompt as "Figure 1", "Figure 2", etc.

### num_output_images
Number of variations to generate.

| Property | Value |
|----------|-------|
| Type | integer |
| Default | 1 |
| Range | 1-5 |

### size (edit)
Output size for edited images.

| Value | Description |
|-------|-------------|
| `match_input` | Match first input image |
| `square_hd` | 2048x2048 |
| Other presets | See image_size |

---

## Parameter Validation

The registry validates parameters before submission:

**Required Parameters:**
- Missing required params → Error with message

**Type Validation:**
- Wrong type → Conversion attempted or error

**Range Validation:**
- Out of range → Clamped to valid range with warning

**Model Compatibility:**
- Unsupported param → Ignored with warning
- Wrong model type → Error (e.g., I2V param on T2V-only model)
