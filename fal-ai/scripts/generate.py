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
FAL.ai Seedream 4.5 Text-to-Image Generator

Generate high-quality images up to 4 megapixels (2048x2048) using
ByteDance's Seedream 4.5 model on FAL.ai infrastructure.

Usage:
    python generate.py --prompt "A sunset over mountains"
    python generate.py --prompt "..." --size landscape_16_9 --num-images 4
    python generate.py --prompt "..." --async  # Returns job ID immediately
    python generate.py --prompt "..." --output ~/Downloads --json

Examples:
    # Simple generation (saves to current directory)
    python generate.py -p "A cute cat wearing a tiny hat"

    # High-quality landscape
    python generate.py -p "Epic mountain vista" -s auto_4K -o ~/Desktop

    # Multiple images with seed for reproducibility
    python generate.py -p "Cyberpunk character" -n 4 --seed 42

    # Async batch (returns immediately)
    python generate.py -p "Abstract art" -n 6 --async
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
from core.downloader import ImageDownloader, DownloadedImage

# Constants
ENDPOINT = "fal-ai/bytedance/seedream/v4.5/text-to-image"
VERSION = "1.0.0"

VALID_SIZES = [
    "square",        # 1024x1024
    "square_hd",     # 2048x2048
    "portrait_4_3",  # 1536x2048
    "portrait_16_9", # 1152x2048
    "landscape_4_3", # 2048x1536
    "landscape_16_9",# 2048x1152
    "auto_2K",       # Auto up to 2560px
    "auto_4K",       # Auto up to 4096px
]

SIZE_DESCRIPTIONS = {
    "square": "1024x1024 - Social posts, thumbnails",
    "square_hd": "2048x2048 - High quality square",
    "portrait_4_3": "1536x2048 - Mobile, posters",
    "portrait_16_9": "1152x2048 - Phone backgrounds",
    "landscape_4_3": "2048x1536 - Desktop, prints",
    "landscape_16_9": "2048x1152 - Presentations, banners",
    "auto_2K": "Auto - Optimized up to 2K",
    "auto_4K": "Auto - Maximum quality 4K",
}


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Generate images with FAL.ai Seedream 4.5",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Image Size Presets:
  square        1024x1024  Social posts, thumbnails
  square_hd     2048x2048  High quality square
  portrait_4_3  1536x2048  Mobile, posters
  portrait_16_9 1152x2048  Phone backgrounds
  landscape_4_3 2048x1536  Desktop, prints
  landscape_16_9 2048x1152 Presentations, banners
  auto_2K       Auto       Optimized up to 2K
  auto_4K       Auto       Maximum quality 4K

Examples:
  %(prog)s -p "A cat in Paris"
  %(prog)s -p "Sunset" -s landscape_16_9 -o ~/Downloads
  %(prog)s -p "Art" -n 4 --async
        """
    )

    parser.add_argument(
        "--prompt", "-p",
        required=True,
        help="Text prompt for image generation (max 2000 chars)"
    )

    parser.add_argument(
        "--size", "-s",
        choices=VALID_SIZES,
        default="square_hd",
        help="Image size preset (default: square_hd)"
    )

    parser.add_argument(
        "--num-images", "-n",
        type=int,
        default=1,
        choices=range(1, 7),
        metavar="1-6",
        help="Number of images to generate (default: 1, max: 6)"
    )

    parser.add_argument(
        "--seed",
        type=int,
        help="Random seed for reproducibility"
    )

    parser.add_argument(
        "--output", "-o",
        default=".",
        help="Output directory (default: current directory, supports ~)"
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
        help="Disable safety checker (use responsibly)"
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

    # Validate prompt is not empty/whitespace
    if not args.prompt.strip():
        parser.error("Prompt cannot be empty or whitespace-only")

    # Validate prompt length
    if len(args.prompt) > 2000:
        parser.error(f"Prompt too long ({len(args.prompt)} chars). Maximum is 2000.")

    # Validate seed is non-negative
    if args.seed is not None and args.seed < 0:
        parser.error("--seed must be non-negative")

    return args


def build_input(args: argparse.Namespace) -> dict:
    """Build FAL.ai input payload."""
    input_data = {
        "prompt": args.prompt,
        "image_size": args.size,
        "num_images": args.num_images,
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
        "   FAL.ai Seedream 4.5 Generation Complete",
        "=" * 55,
        "",
    ]

    # Prompt (truncated if long)
    prompt_display = args.prompt
    if len(prompt_display) > 70:
        prompt_display = prompt_display[:67] + "..."
    lines.append(f"  Prompt: \"{prompt_display}\"")

    lines.append(f"  Size:   {args.size} ({SIZE_DESCRIPTIONS.get(args.size, '')})")
    lines.append(f"  Images: {len(result.images)}")

    if result.seed:
        lines.append(f"  Seed:   {result.seed}")

    lines.append(f"  Time:   {elapsed_time:.1f}s")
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
                if img.url:
                    lines.append(f"       URL: {img.url}")
    elif result.images:
        lines.append("  Image URLs:")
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
    """Format JSON output for programmatic use."""
    output = {
        "success": result.success,
        "prompt": args.prompt,
        "size": args.size,
        "num_images": args.num_images,
        "seed": result.seed,
        "elapsed_time_seconds": round(elapsed_time, 2),
        "images": []
    }

    for i, img in enumerate(result.images):
        img_data = {
            "index": i + 1,
            "url": img.get("url"),
        }

        # Add local file info if downloaded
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
            "check_command": f"python status.py --job-id {result.job_id}"
        }, indent=2)

    return f"""
Job submitted successfully!

  Job ID: {result.job_id}
  Status: {result.status.upper()}
  Prompt: "{args.prompt[:50]}{'...' if len(args.prompt) > 50 else ''}"

Check status with:
  python <SKILLS_ROOT>/fal-ai/scripts/status.py --job-id {result.job_id}
"""


def log(message: str, args: argparse.Namespace):
    """Print message if not in quiet mode."""
    if not args.quiet:
        print(message, file=sys.stderr)


def main():
    """Main entry point."""
    args = parse_args()
    start_time = datetime.now()

    # Initialize client
    try:
        client = FalClient()
    except FalAuthError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Failed to initialize client: {e}", file=sys.stderr)
        sys.exit(1)

    # Build request
    input_data = build_input(args)
    mode = ExecutionMode.ASYNC if args.async_mode else ExecutionMode.SYNC

    log(f"Generating {args.num_images} image(s) with Seedream 4.5...", args)

    # Execute generation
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
        log(f"Downloading images to {args.output}...", args)
        try:
            downloader = ImageDownloader(args.output)
            downloaded = downloader.download_from_result(
                result.images,
                prompt=args.prompt
            )
        except Exception as e:
            log(f"Warning: Download failed: {e}", args)

    # Output results
    if args.json:
        print(format_json(result, downloaded, args, elapsed))
    else:
        print(format_output(result, downloaded, args, elapsed))

    # Exit with error if any downloads failed
    if downloaded and not all(d.success for d in downloaded):
        sys.exit(2)


if __name__ == "__main__":
    main()
