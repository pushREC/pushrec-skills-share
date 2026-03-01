# Troubleshooting Reference

Common errors and solutions for FAL.ai skill.

## Authentication Errors

### FAL_KEY not found

**Error:**
```
FAL_KEY not found. Set via:
  1. export FAL_KEY='your-key'
  2. Add to .env: FAL_KEY=your-key
  3. Add to <CLAUDE_ENV_FILE>
```

**Solutions:**

1. **Environment variable:**
```bash
export FAL_KEY='your-key-here'
```

2. **Project .env file:**
```bash
echo "FAL_KEY=your-key-here" >> .env
```

3. **Global config:**
```bash
echo "FAL_KEY=your-key-here" >> <CLAUDE_ENV_FILE>
```

### Authentication failed

**Error:**
```
Authentication failed - check your FAL_KEY
```

**Causes:**
- Invalid API key
- Expired API key
- Key doesn't have required permissions

**Solutions:**
1. Verify key at https://fal.ai/dashboard
2. Generate new key if expired
3. Check key has correct permissions

---

## Model Errors

### Unknown model

**Error:**
```
Unknown model 'xyz'. Use --list-models to see available models.
```

**Solution:**
```bash
python image.py --list-models
python video.py --list-models
```

### Wrong model type

**Error:**
```
'veo3' is a video model. Use generate_image() instead.
```

**Solution:**
Use correct script:
- Images: `image.py`
- Videos: `video.py`
- Edits: `edit.py`

### Model capability mismatch

**Error:**
```
'flux-schnell' does not support image-to-video.
Models with I2V: veo3, kling, luma-ray, wan
```

**Solution:**
Check model capabilities in `models-video.md` reference.

---

## Parameter Errors

### Missing required parameter

**Error:**
```
Error: --prompt is required for image generation
```

**Solution:**
```bash
python image.py -p "Your prompt here"
```

### Invalid parameter value

**Error:**
```
Invalid parameters: num_images must be between 1 and 6
```

**Solution:**
Check valid ranges in `parameters.md` reference.

### Invalid size preset

**Error:**
```
Invalid size: 'huge'. Valid options: square, square_hd, ...
```

**Solution:**
```bash
# List valid sizes
python image.py --help
```

---

## Rate Limiting

### Rate limit exceeded

**Error:**
```
Rate limit exceeded - please wait and try again
```

**Solutions:**

1. **Wait and retry:**
```bash
sleep 60 && python image.py -p "prompt"
```

2. **Use async mode:**
```bash
python image.py -p "prompt" --async
```

3. **Reduce batch size:**
```bash
# Instead of 6 images at once
python image.py -p "prompt" -n 2
```

### Concurrent request limit

**Error:**
```
Too many concurrent requests
```

**Solution:**
Wait for current jobs to complete before submitting new ones.

---

## Timeout Errors

### Request timeout

**Error:**
```
Request timed out after 300s
```

**Solutions:**

1. **Use async mode:**
```bash
python video.py -p "prompt" -m veo3  # Default async
```

2. **Check job status:**
```bash
python status.py -j JOB_ID -m MODEL --wait --timeout 600
```

3. **For video, always use async:**
Video generation can take 2-5 minutes.

---

## Download Errors

### Download failed

**Error:**
```
FAILED: Download timed out after 300s
```

**Solutions:**

1. **Retry download:**
```bash
python download.py -u "URL" --timeout 600
```

2. **Check URL validity:**
FAL.ai URLs expire after ~24 hours.

3. **Network issues:**
Check internet connection and try again.

### Empty file downloaded

**Error:**
```
Downloaded file is empty
```

**Cause:**
URL may have expired or generation failed.

**Solution:**
Re-run generation to get fresh URL.

---

## Upload Errors

### File too large

**Error:**
```
File size exceeds maximum (100MB)
```

**Solution:**
Compress or resize file before upload.

### Unsupported format

**Error:**
```
Unsupported file format
```

**Supported formats:**
- Images: JPEG, PNG, WebP, GIF, BMP
- Videos: MP4, WebM

---

## Async Job Errors

### Job not found

**Error:**
```
Job not found: abc123
```

**Causes:**
- Job ID is incorrect
- Job expired (>24 hours)
- Wrong model specified

**Solution:**
```bash
# Ensure correct model
python status.py -j abc123 -m flux-schnell
```

### Job failed

**Error:**
```
Job failed: Content policy violation
```

**Common causes:**
- Prompt violates content policy
- Safety checker triggered
- Input image/video issues

**Solutions:**
1. Modify prompt to comply with policies
2. Use different input media
3. Try with `--no-safety` if appropriate

---

## Installation Issues

### fal-client not installed

**Error:**
```
fal-client not installed. Install with:
  pip install fal-client
```

**Solutions:**

1. **Use uv (recommended):**
Scripts have inline dependencies:
```bash
uv run <SKILLS_ROOT>/fal-ai/scripts/image.py -p "test"
```

2. **Manual install:**
```bash
pip install fal-client python-dotenv requests Pillow
```

### requests library missing

**Error:**
```
requests library not installed
```

**Solution:**
```bash
pip install requests
```

---

## Video-Specific Issues

### I2V requires image

**Error:**
```
Image URL required for image-to-video with luma-ray
```

**Solution:**
```bash
python video.py -p "Animate" -m luma-ray -i ./image.jpg
```

### V2V requires video

**Error:**
```
Video URL required for video-to-video with hunyuan
```

**Solution:**
```bash
python video.py -p "Style transfer" -m hunyuan -v ./video.mp4
```

### Audio only with veo3

**Error:**
```
Warning: 'kling' does not support audio. Ignoring --audio flag.
```

**Solution:**
Use veo3 for audio generation:
```bash
python video.py -p "prompt" -m veo3 --audio
```

---

## Debug Mode

### Enable verbose output

For debugging, check the raw API response:

```bash
python image.py -p "test" --json 2>&1 | tee debug.log
```

### Check job details

```bash
python status.py -j JOB_ID -m MODEL --json
```

---

## Getting Help

### FAL.ai Status
Check https://status.fal.ai for service issues.

### API Documentation
https://fal.ai/docs

### Update Skill
```bash
# Re-read SKILL.md
cat <SKILLS_ROOT>/fal-ai/SKILL.md
```
