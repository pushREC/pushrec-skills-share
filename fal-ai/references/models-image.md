# Image Models Reference

Detailed specifications for all 7 image generation models.

## FLUX Schnell

**ID:** `flux-schnell`
**Endpoint:** `fal-ai/flux/schnell`
**Provider:** Black Forest Labs

### Characteristics
- **Speed:** 1-2 seconds
- **Quality:** Good
- **Cost:** $0.003 per megapixel
- **Max Resolution:** 2048x2048

### Best For
- Quick iterations and drafts
- Real-time prototyping
- High-volume generation
- Cost-sensitive applications

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | max 2000 chars |
| image_size | string | square_hd | see presets |
| num_images | int | 1 | 1-4 |
| seed | int | random | any |
| enable_safety_checker | bool | true | |
| num_inference_steps | int | 4 | 1-8 |

### Aliases
- `flux`
- `fast`
- `quick`

---

## FLUX Dev

**ID:** `flux-dev`
**Endpoint:** `fal-ai/flux/dev`
**Provider:** Black Forest Labs

### Characteristics
- **Speed:** 3-5 seconds
- **Quality:** Very Good
- **Cost:** $0.025 per megapixel
- **Max Resolution:** 2048x2048

### Best For
- Development and testing
- Balance of speed and quality
- Most general-purpose use

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | max 2000 chars |
| image_size | string | square_hd | see presets |
| num_images | int | 1 | 1-4 |
| seed | int | random | any |
| guidance_scale | float | 3.5 | 1.0-10.0 |
| num_inference_steps | int | 28 | 10-50 |
| enable_safety_checker | bool | true | |

---

## FLUX Pro

**ID:** `flux-pro`
**Endpoint:** `fal-ai/flux-pro/v1.1`
**Provider:** Black Forest Labs

### Characteristics
- **Speed:** 5-8 seconds
- **Quality:** Excellent
- **Cost:** $0.05 per megapixel
- **Max Resolution:** 2048x2048

### Best For
- Production quality images
- Professional use cases
- Final deliverables

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | max 2000 chars |
| image_size | string | square_hd | see presets |
| num_images | int | 1 | 1-4 |
| seed | int | random | any |
| guidance_scale | float | 3.0 | 1.0-10.0 |
| num_inference_steps | int | 25 | 10-50 |
| enable_safety_checker | bool | true | |
| safety_tolerance | string | 2 | 1-6 |

---

## FLUX Ultra

**ID:** `flux-ultra`
**Endpoint:** `fal-ai/flux-pro/v1.1-ultra`
**Provider:** Black Forest Labs

### Characteristics
- **Speed:** 8-15 seconds
- **Quality:** Best (4K capable)
- **Cost:** $0.06 per image
- **Max Resolution:** 4096x4096

### Best For
- Maximum quality requirements
- 4K resolution needs
- Print and large format
- Marketing materials

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | max 2000 chars |
| aspect_ratio | string | 16:9 | see below |
| num_images | int | 1 | 1-4 |
| seed | int | random | any |
| enable_safety_checker | bool | true | |
| raw | bool | false | less processed output |

### Aspect Ratios
- `21:9` - Cinematic ultrawide
- `16:9` - Standard widescreen
- `4:3` - Traditional
- `1:1` - Square
- `3:4` - Portrait
- `9:16` - Vertical/mobile
- `9:21` - Tall vertical

### Aliases
- `best`
- `ultra`
- `4k`

---

## Seedream 4.5

**ID:** `seedream`
**Endpoint:** `fal-ai/bytedance/seedream/v4.5/text-to-image`
**Provider:** ByteDance

### Characteristics
- **Speed:** 3-5 seconds
- **Quality:** Excellent
- **Cost:** $0.04 per image
- **Max Resolution:** 4096x4096 (auto_4K)

### Best For
- Artistic and creative images
- Unique visual styles
- Auto-optimized sizing
- Multi-image editing (via edit.py)

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | max 2000 chars |
| image_size | string | square_hd | see presets |
| num_images | int | 1 | 1-6 |
| seed | int | random | any |
| enable_safety_checker | bool | true | |

### Unique Size Presets
- `auto_2K` - Auto-optimized up to 2560px
- `auto_4K` - Maximum quality 4096px

### Aliases
- `artistic`

---

## Recraft V3

**ID:** `recraft`
**Endpoint:** `fal-ai/recraft-v3`
**Provider:** Recraft

### Characteristics
- **Speed:** 5-10 seconds
- **Quality:** Excellent
- **Cost:** $0.04 per image
- **Max Resolution:** 2048x2048

### Best For
- Design and branding
- Vector-style graphics
- Logos and icons
- Digital illustrations

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | max 2000 chars |
| image_size | string | square_hd | see presets |
| num_images | int | 1 | 1-4 |
| seed | int | random | any |
| style | string | realistic_image | see styles |

### Style Options
- `realistic_image` - Photorealistic
- `digital_illustration` - Digital art style
- `vector_illustration` - Clean vector look
- `icon` - Icon/logo style

### Aliases
- `vector`
- `svg`
- `design`

---

## Ideogram v2A Turbo

**ID:** `ideogram`
**Endpoint:** `fal-ai/ideogram/v2a/turbo`
**Provider:** Ideogram

### Characteristics
- **Speed:** 3-5 seconds
- **Quality:** Excellent
- **Cost:** $0.03 per image
- **Max Resolution:** 2048x2048

### Best For
- Text rendering in images
- Typography-heavy designs
- Signs and labels
- Marketing with text

### Parameters
| Parameter | Type | Default | Range |
|-----------|------|---------|-------|
| prompt | string | required | max 2000 chars |
| aspect_ratio | string | 1:1 | see below |
| num_images | int | 1 | 1-4 |
| seed | int | random | any |
| magic_prompt_option | string | AUTO | AUTO, ON, OFF |

### Aspect Ratios
- `1:1` - Square
- `16:9` - Landscape
- `9:16` - Portrait
- `4:3` - Traditional
- `3:4` - Portrait traditional

### Aliases
- `text`
- `typography`

---

## Size Presets Reference

Common presets supported by most models:

| Preset | Dimensions | Aspect | Use Case |
|--------|------------|--------|----------|
| `square` | 1024x1024 | 1:1 | Social, thumbnails |
| `square_hd` | 2048x2048 | 1:1 | High-quality square |
| `portrait_4_3` | 1536x2048 | 3:4 | Mobile, posters |
| `portrait_16_9` | 1152x2048 | 9:16 | Phone backgrounds |
| `landscape_4_3` | 2048x1536 | 4:3 | Desktop, prints |
| `landscape_16_9` | 2048x1152 | 16:9 | Presentations |

**Seedream-only:**
| Preset | Description |
|--------|-------------|
| `auto_2K` | Auto-optimized up to 2560px |
| `auto_4K` | Maximum quality 4096px |
