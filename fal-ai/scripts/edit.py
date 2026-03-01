#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.8"
# dependencies = [
#     "fal-client>=0.5.0",
#     "python-dotenv>=1.0.0",
#     "requests>=2.28.0",
#     "Pillow>=9.0.0",
# ]
# ///
"""
FAL.ai Seedream 4.5 Multi-Image Editor

Edit images using natural language instructions with up to 10 reference images.
The model can understand spatial references like "Figure 1", "Figure 2", etc.

Supports both URLs and local file paths - local files are automatically uploaded
to FAL.ai CDN before processing.

Usage:
    python edit.py --prompt "Replace background with sunset" --images "url1"
    python edit.py --prompt "Combine elements from Figure 1 and Figure 2" --images "url1" "url2"

Examples:
    # Single image edit (URL)
    python edit.py -p "Make it look like a painting" -i "https://..."

    # Single image edit (local file - auto-uploaded)
    python edit.py -p "Make it look like a painting" -i "./my_photo.jpg"

    # Multi-image composition (mixed local and URL)
    python edit.py \\
      -p "Replace the product in Figure 1 with that in Figure 2" \\
      -i "./local_image.jpg" "https://cdn.example.com/product.jpg"

    # Complex multi-image edit with text from third image
    python edit.py \\
      -p "Put the person from Figure 1 in the scene from Figure 2, with text style from Figure 3" \\
      -i "person.jpg" "background.jpg" "text_style.jpg"
"""

import os
import sys
import argparse
import json
from pathlib import Path
from datetime import datetime

# Add parent dir for core imports
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from core.client import FalClient, ExecutionMode, GenerationResult, FalAuthError
from core.downloader import ImageDownloader
from core.uploader import FileUploader, UploadError

# Constants
ENDPOINT = "fal-ai/bytedance/seedream/v4.5/edit"
VERSION = "1.0.0"
MAX_INPUT_IMAGES = 10
MAX_TOTAL_IMAGES = 15  # input + output combined

VALID_SIZES = [
    "square",
    "square_hd",
    "portrait_4_3",
    "portrait_16_9",
    "landscape_4_3",
    "landscape_16_9",
    "auto_2K",
    "auto_4K",
    "match_input",  # Auto-detect from first input image
]

# Aspect ratio to size preset mapping (tolerance for matching)
ASPECT_RATIO_PRESETS = {
    1.0: "square_hd",       # 1:1
    0.75: "portrait_4_3",   # 3:4
    0.5625: "portrait_16_9", # 9:16
    1.333: "landscape_4_3", # 4:3
    1.778: "landscape_16_9", # 16:9
}


def get_image_dimensions(image_path: str) -> tuple:
    """
    Get dimensions of an image file.

    Args:
        image_path: Path to local image file

    Returns:
        Tuple of (width, height) or (None, None) if unable to read
    """
    try:
        from PIL import Image
        with Image.open(image_path) as img:
            return img.size  # (width, height)
    except Exception:
        return (None, None)


def get_image_dimensions_from_url(url: str) -> tuple:
    """
    Get dimensions of an image from URL by downloading headers/partial content.

    Args:
        url: URL to image

    Returns:
        Tuple of (width, height) or (None, None) if unable to read
    """
    try:
        import requests
        from PIL import Image
        from io import BytesIO

        # Stream download to get just enough for dimensions
        response = requests.get(url, stream=True, timeout=10)
        response.raise_for_status()

        # Read enough data to get image dimensions (usually in first few KB)
        content = b''
        for chunk in response.iter_content(chunk_size=8192):
            content += chunk
            if len(content) > 65536:  # 64KB should be enough for headers
                break

        img = Image.open(BytesIO(content))
        return img.size
    except Exception:
        return (None, None)


def detect_size_preset_from_image(image_source: str) -> str:
    """
    Detect the best size preset based on input image aspect ratio.

    Args:
        image_source: Local path or URL to image

    Returns:
        Size preset string (e.g., "portrait_4_3", "square_hd")
    """
    # Get dimensions
    if FileUploader.is_url(image_source):
        width, height = get_image_dimensions_from_url(image_source)
    else:
        # Expand path and check if local file
        expanded = Path(image_source).expanduser()
        if expanded.exists():
            width, height = get_image_dimensions(str(expanded))
        else:
            width, height = None, None

    if width is None or height is None:
        # Fallback to square_hd if we can't detect
        return "square_hd"

    # Calculate aspect ratio
    aspect_ratio = width / height

    # Find closest preset
    best_preset = "square_hd"
    best_diff = float('inf')

    for preset_ratio, preset_name in ASPECT_RATIO_PRESETS.items():
        diff = abs(aspect_ratio - preset_ratio)
        if diff < best_diff:
            best_diff = diff
            best_preset = preset_name

    return best_preset


def parse_args():
    parser = argparse.ArgumentParser(
        description="Edit images with FAL.ai Seedream 4.5",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Multi-Image Editing:
  Reference images as "Figure 1", "Figure 2", etc. in your prompt.
  The model understands spatial and compositional relationships.

  Maximum 10 input images, 15 total (input + output combined).

Examples:
  # Simple edit
  %(prog)s -p "Add a sunset background" -i "portrait.jpg"

  # Product replacement
  %(prog)s -p "Replace product in Figure 1 with Figure 2" \\
    -i "scene.jpg" "new_product.jpg"

  # Style transfer
  %(prog)s -p "Apply the style of Figure 2 to Figure 1" \\
    -i "content.jpg" "style.jpg"
        """
    )

    parser.add_argument(
        "--prompt", "-p",
        required=True,
        help="Edit instructions (reference images as Figure 1, Figure 2, etc.)"
    )

    parser.add_argument(
        "--images", "-i",
        nargs="+",
        required=True,
        help="Input images: URLs or local file paths (max 10). Local files are auto-uploaded."
    )

    parser.add_argument(
        "--size", "-s",
        choices=VALID_SIZES,
        default="match_input",
        help="Output image size (default: match_input - auto-detects from first input image)"
    )

    parser.add_argument(
        "--num-outputs", "-n",
        type=int,
        default=1,
        choices=range(1, 7),
        metavar="1-6",
        help="Number of output variations (default: 1)"
    )

    parser.add_argument(
        "--seed",
        type=int,
        help="Random seed for reproducibility"
    )

    parser.add_argument(
        "--output", "-o",
        default=".",
        help="Output directory (default: current directory)"
    )

    parser.add_argument(
        "--async", "-a",
        dest="async_mode",
        action="store_true",
        help="Submit async job (returns job ID immediately)"
    )

    parser.add_argument(
        "--no-download",
        action="store_true",
        help="Skip downloading images (just return URLs)"
    )

    parser.add_argument(
        "--no-safety",
        action="store_true",
        help="Disable safety checker"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON"
    )

    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress progress messages"
    )

    parser.add_argument(
        "--version", "-v",
        action="version",
        version=f"%(prog)s {VERSION}"
    )

    args = parser.parse_args()

    # Validate input images
    if len(args.images) > MAX_INPUT_IMAGES:
        parser.error(f"Too many input images ({len(args.images)}). Maximum is {MAX_INPUT_IMAGES}.")

    # Validate total images constraint
    total_images = len(args.images) + args.num_outputs
    if total_images > MAX_TOTAL_IMAGES:
        parser.error(
            f"Total images ({total_images}) exceeds limit of {MAX_TOTAL_IMAGES}. "
            f"Reduce --num-outputs or input images."
        )

    # Validate prompt is not empty/whitespace
    if not args.prompt.strip():
        parser.error("Prompt cannot be empty or whitespace-only")

    # Validate prompt length
    if len(args.prompt) > 1500:
        parser.error(f"Prompt too long ({len(args.prompt)} chars). Maximum is 1500 for edit.")

    return args


def resolve_inputs(inputs: list, uploader: FileUploader, quiet: bool = False) -> tuple:
    """
    Resolve mixed URLs and local paths to FAL.ai CDN URLs.

    URLs are passed through unchanged.
    Local paths are uploaded to CDN automatically.

    Args:
        inputs: List of URLs or local file paths
        uploader: FileUploader instance
        quiet: Suppress upload progress

    Returns:
        Tuple of (resolved_urls, upload_results, errors)
    """
    resolved_urls = []
    upload_results = []
    errors = []

    for input_path in inputs:
        if not input_path:
            continue

        input_path = input_path.strip()

        # Already a URL - pass through
        if FileUploader.is_url(input_path):
            resolved_urls.append(input_path)
            continue

        # Check if it's a valid local path
        if not FileUploader.is_local_path(input_path):
            # Could be a path that doesn't exist
            expanded = Path(input_path).expanduser()
            if not expanded.exists():
                errors.append(f"File not found: {input_path}")
                continue
            errors.append(f"Invalid input: {input_path}")
            continue

        # Local path - upload to CDN
        if not quiet:
            print(f"  Uploading local file: {input_path}...", file=sys.stderr)

        result = uploader.upload_single(input_path, silent=True)
        upload_results.append(result)

        if result.success:
            resolved_urls.append(result.cdn_url)
            if not quiet:
                print(f"    -> {result.cdn_url}", file=sys.stderr)
        else:
            errors.append(f"Upload failed for {input_path}: {result.error}")
            if not quiet:
                print(f"    FAILED: {result.error}", file=sys.stderr)

    return resolved_urls, upload_results, errors


def build_input(args: argparse.Namespace, image_urls: list) -> dict:
    """Build FAL.ai edit input payload."""
    input_data = {
        "prompt": args.prompt,
        "image_urls": image_urls,
        "image_size": args.size,
        "num_images": args.num_outputs,
        "enable_safety_checker": not args.no_safety,
    }

    if args.seed is not None:
        input_data["seed"] = args.seed

    return input_data


def format_output(
    result: GenerationResult,
    downloaded: list,
    args: argparse.Namespace,
    elapsed_time: float
) -> str:
    """Format human-readable output."""
    lines = [
        "",
        "=" * 55,
        "   FAL.ai Seedream 4.5 Edit Complete",
        "=" * 55,
        "",
    ]

    # Prompt
    prompt_display = args.prompt
    if len(prompt_display) > 70:
        prompt_display = prompt_display[:67] + "..."
    lines.append(f"  Prompt: \"{prompt_display}\"")

    lines.append(f"  Input Images: {len(args.images)}")
    lines.append(f"  Output Size:  {args.size}")
    lines.append(f"  Outputs:      {len(result.images)}")
    lines.append(f"  Time:         {elapsed_time:.1f}s")
    lines.append("")

    if downloaded:
        lines.append("  Downloaded Images:")
        for i, img in enumerate(downloaded, 1):
            if img.success:
                dims = f"{img.width}x{img.height}" if img.width else "unknown"
                size_kb = img.size_bytes / 1024
                lines.append(f"    {i}. {img.local_path}")
                lines.append(f"       {dims} | {size_kb:.1f} KB")
            else:
                lines.append(f"    {i}. FAILED: {img.error}")
    elif result.images:
        lines.append("  Output URLs:")
        for i, img in enumerate(result.images, 1):
            lines.append(f"    {i}. {img.get('url', 'N/A')}")

    lines.extend(["", "=" * 55, ""])

    return "\n".join(lines)


def format_json(
    result: GenerationResult,
    downloaded: list,
    args: argparse.Namespace,
    elapsed_time: float
) -> str:
    """Format JSON output."""
    output = {
        "success": result.success,
        "prompt": args.prompt,
        "input_images": args.images,
        "size": args.size,
        "elapsed_time_seconds": round(elapsed_time, 2),
        "images": []
    }

    for i, img in enumerate(result.images):
        img_data = {
            "index": i + 1,
            "url": img.get("url"),
        }

        if i < len(downloaded):
            dl = downloaded[i]
            if dl.success:
                img_data["local_path"] = str(dl.local_path)
                img_data["width"] = dl.width
                img_data["height"] = dl.height
                img_data["size_bytes"] = dl.size_bytes
            else:
                img_data["download_error"] = dl.error

        output["images"].append(img_data)

    if result.error:
        output["error"] = result.error

    return json.dumps(output, indent=2)


def format_async_output(result: GenerationResult, args: argparse.Namespace) -> str:
    """Format async submission output."""
    if args.json:
        return json.dumps({
            "success": True,
            "job_id": result.job_id,
            "status": result.status,
            "prompt": args.prompt,
            "input_images": len(args.images),
            "check_command": f"python status.py --job-id {result.job_id} --type edit"
        }, indent=2)

    return f"""
Edit job submitted successfully!

  Job ID: {result.job_id}
  Status: {result.status.upper()}
  Prompt: "{args.prompt[:50]}{'...' if len(args.prompt) > 50 else ''}"
  Input Images: {len(args.images)}

Check status with:
  python <SKILLS_ROOT>/fal-ai/scripts/status.py --job-id {result.job_id} --type edit
"""


def log(message: str, args: argparse.Namespace):
    """Print message if not in quiet mode."""
    if not args.quiet:
        print(message, file=sys.stderr)


def main():
    """Main entry point."""
    args = parse_args()
    start_time = datetime.now()

    # Initialize client and uploader
    try:
        client = FalClient()
        uploader = FileUploader()
    except (FalAuthError, UploadError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Failed to initialize: {e}", file=sys.stderr)
        sys.exit(1)

    # Resolve inputs (auto-uploads local files)
    log("Resolving input images...", args)
    resolved_urls, upload_results, errors = resolve_inputs(
        args.images,
        uploader,
        quiet=args.quiet
    )

    # Check for errors
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)

    if not resolved_urls:
        print("ERROR: No valid images after resolution", file=sys.stderr)
        sys.exit(1)

    # Auto-detect size from first input image if "match_input" is specified
    if args.size == "match_input":
        first_image = args.images[0]
        detected_size = detect_size_preset_from_image(first_image)
        log(f"Auto-detected size from input: {detected_size}", args)
        args.size = detected_size

    # Build request with resolved URLs
    input_data = build_input(args, resolved_urls)

    mode = ExecutionMode.ASYNC if args.async_mode else ExecutionMode.SYNC

    log(f"Editing with {len(resolved_urls)} input image(s)...", args)
    log(f"This may take 30-60 seconds...", args)

    # Execute edit
    result = client.generate(ENDPOINT, input_data, mode)

    if not result.success:
        print(f"ERROR: {result.error}", file=sys.stderr)
        sys.exit(1)

    # Handle async mode
    if args.async_mode:
        print(format_async_output(result, args))
        return

    elapsed = (datetime.now() - start_time).total_seconds()

    # Download images
    downloaded = []
    if not args.no_download and result.images:
        log(f"Downloading edited images to {args.output}...", args)
        try:
            downloader = ImageDownloader(args.output)
            downloaded = downloader.download_from_result(
                result.images,
                prompt=f"edit_{args.prompt[:30]}"
            )
        except Exception as e:
            log(f"Warning: Download failed: {e}", args)

    # Output results
    if args.json:
        print(format_json(result, downloaded, args, elapsed))
    else:
        print(format_output(result, downloaded, args, elapsed))

    # Exit with error if downloads failed
    if downloaded and not all(d.success for d in downloaded):
        sys.exit(2)

    # Explicit success exit
    sys.exit(0)


if __name__ == "__main__":
    main()
