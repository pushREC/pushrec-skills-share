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
FAL.ai Multi-Model Image Generator

Generate high-quality images using multiple FAL.ai models including FLUX,
Seedream, Recraft, Ideogram, and Nano Banana Pro (Google Gemini 3).

Usage:
    python image.py --prompt "A sunset" --model flux-schnell
    python image.py --prompt "4K landscape" --model flux-ultra
    python image.py --prompt "Logo: ACME" --model ideogram
    python image.py --prompt "Infographic" --model nano-banana-pro --aspect-ratio 16:9 --resolution 2K
    python image.py --list-models

Models Available:
    flux-schnell      - Fastest FLUX model (1-2s, $0.003/MP)
    flux-dev          - Best quality/speed balance (5-10s, $0.025/MP)
    flux-pro          - Production quality (10-15s, $0.04/MP)
    flux-ultra        - Maximum quality, 4K (15-25s, $0.06/img)
    seedream          - Artistic/creative, 4K (3-5s, $0.04/img)
    recraft           - Design/vector/text (5-10s, $0.04/img)
    ideogram          - Best text rendering (3-5s, $0.03/img)
    nano-banana-pro   - Google Gemini 3, 4K, text, web search (3-8s, $0.15/img)

Aliases:
    flux, fast, quick -> flux-schnell
    best, ultra, 4k   -> flux-ultra
    text, typography  -> ideogram
    vector, svg       -> recraft
    banana, nano, gemini -> nano-banana-pro

Examples:
    python image.py -p "A cat in Paris" -m flux-schnell
    python image.py -p "Epic landscape" -m best -s landscape_16_9
    python image.py -p "Logo: ACME Corp" -m ideogram
    python image.py -p "Premium infographic" -m banana --aspect-ratio 16:9 --resolution 2K
    python image.py --list-models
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
from core.registry import ModelRegistry, MediaType

VERSION = "2.0.0"

# Default model
DEFAULT_MODEL = "flux-schnell"

# Common size presets (supported by most models)
COMMON_SIZES = [
    "square",        # 1024x1024
    "square_hd",     # 2048x2048
    "portrait_4_3",  # 1536x2048
    "portrait_16_9", # 1152x2048
    "landscape_4_3", # 2048x1536
    "landscape_16_9",# 2048x1152
]

# Seedream-only sizes
SEEDREAM_SIZES = COMMON_SIZES + ["auto_2K", "auto_4K"]

SIZE_DESCRIPTIONS = {
    "square": "1024x1024 - Social posts, thumbnails",
    "square_hd": "2048x2048 - High quality square",
    "portrait_4_3": "1536x2048 - Mobile, posters",
    "portrait_16_9": "1152x2048 - Phone backgrounds",
    "landscape_4_3": "2048x1536 - Desktop, prints",
    "landscape_16_9": "2048x1152 - Presentations, banners",
    "auto_2K": "Auto - Optimized up to 2K (Seedream only)",
    "auto_4K": "Auto - Maximum quality 4K (Seedream only)",
}


def list_models() -> str:
    """Generate formatted list of available models."""
    registry = ModelRegistry()
    models = registry.list_image_models()

    lines = [
        "Available Image Models:",
        "",
        "ID            | Name                   | Speed    | Quality | Cost",
        "-" * 75
    ]

    for m in models:
        lines.append(
            f"{m.id:<13} | {m.name:<22} | {m.speed_tier:<8} | "
            f"{m.quality_tier:<7} | ${m.price_per_unit:.3f}/{m.pricing_unit}"
        )

    lines.extend([
        "",
        "Aliases:",
        "  flux, fast, quick -> flux-schnell",
        "  best, ultra, 4k   -> flux-ultra",
        "  text, typography  -> ideogram",
        "  vector, svg       -> recraft",
        "  artistic          -> seedream",
    ])

    return "\n".join(lines)


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Generate images with FAL.ai models",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Models:
  flux-schnell    Fastest (1-2s, $0.003/MP)
  flux-dev        Best balance (5-10s, $0.025/MP)
  flux-pro        Production (10-15s, $0.04/MP)
  flux-ultra      4K maximum (15-25s, $0.06/img)
  seedream        Artistic (3-5s, $0.04/img)
  recraft         Design/vector (5-10s, $0.04/img)
  ideogram        Text rendering (3-5s, $0.03/img)

Aliases: flux=flux-schnell, best=flux-ultra, text=ideogram

Examples:
  %(prog)s -p "A cat in Paris" -m flux-schnell
  %(prog)s -p "4K landscape" -m best -s landscape_16_9
  %(prog)s -p "Logo: ACME" -m ideogram
  %(prog)s --list-models
        """
    )

    parser.add_argument(
        "--prompt", "-p",
        help="Text prompt for image generation"
    )

    parser.add_argument(
        "--model", "-m",
        default=DEFAULT_MODEL,
        help=f"Model to use (default: {DEFAULT_MODEL}). See --list-models"
    )

    parser.add_argument(
        "--size", "-s",
        default="square_hd",
        help="Image size preset (default: square_hd)"
    )

    parser.add_argument(
        "--num-images", "-n",
        type=int,
        default=1,
        help="Number of images to generate (default: 1)"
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
        help="Disable safety checker (if supported)"
    )

    parser.add_argument(
        "--style",
        help="Style preset (for recraft: realistic_image, digital_illustration, vector_illustration, icon)"
    )

    parser.add_argument(
        "--guidance-scale",
        type=float,
        help="Guidance scale for prompt adherence (model-dependent)"
    )

    parser.add_argument(
        "--steps",
        type=int,
        help="Number of inference steps (model-dependent)"
    )

    parser.add_argument(
        "--aspect-ratio",
        help="Aspect ratio for nano-banana-pro/flux-ultra (e.g., 16:9, 1:1, 9:16)"
    )

    parser.add_argument(
        "--resolution",
        choices=["0.5K", "1K", "2K", "4K"],
        default="1K",
        help="Resolution tier for nano-banana models (default: 1K; nano-banana-2: 0.5K=$0.06, 1K=$0.08, 2K=$0.12, 4K=$0.16)"
    )

    parser.add_argument(
        "--web-search",
        action="store_true",
        help="Enable web search grounding for nano-banana models (+$0.015)"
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
        "--list-models",
        action="store_true",
        help="List available models and exit"
    )

    parser.add_argument(
        "--model-info",
        metavar="MODEL",
        help="Show detailed info about a specific model"
    )

    parser.add_argument(
        "--version", "-v",
        action="version",
        version=f"%(prog)s {VERSION}"
    )

    return parser.parse_args()


def format_human_output(
    result: GenerationResult,
    model_name: str,
    downloaded: list = None,
    async_mode: bool = False
) -> str:
    """Format result for human-readable output."""
    lines = []

    if async_mode:
        lines.append(f"\n[ASYNC] Job submitted to {model_name}")
        lines.append(f"  Job ID: {result.job_id}")
        lines.append(f"  Status: {result.status}")
        lines.append(f"\n  Check status with:")
        lines.append(f"    python status.py -j {result.job_id} -t image")
    else:
        lines.append(f"\n[SUCCESS] Generated {len(result.images)} image(s) with {model_name}")

        if result.seed is not None:
            lines.append(f"  Seed: {result.seed}")

        for i, img in enumerate(result.images, 1):
            url = img.get('url', 'N/A')
            width = img.get('width', '?')
            height = img.get('height', '?')
            lines.append(f"\n  Image {i}: {width}x{height}")
            lines.append(f"    URL: {url}")

            if downloaded and i <= len(downloaded):
                dl = downloaded[i - 1]
                if dl.success:
                    lines.append(f"    Saved: {dl.local_path}")
                    if dl.width and dl.height:
                        size_kb = dl.size_bytes / 1024
                        lines.append(f"    Size: {dl.width}x{dl.height}, {size_kb:.1f} KB")

    return "\n".join(lines)


def format_json_output(
    result: GenerationResult,
    model_name: str,
    downloaded: list = None,
    async_mode: bool = False
) -> str:
    """Format result as JSON."""
    output = {
        "success": result.success,
        "model": model_name,
        "status": result.status,
    }

    if async_mode:
        output["job_id"] = result.job_id
        output["check_command"] = f"python status.py -j {result.job_id} -t image"
    else:
        output["seed"] = result.seed
        output["images"] = []

        for i, img in enumerate(result.images):
            img_data = {
                "url": img.get('url'),
                "width": img.get('width'),
                "height": img.get('height'),
            }

            if downloaded and i < len(downloaded):
                dl = downloaded[i]
                if dl.success:
                    img_data["local_path"] = str(dl.local_path)
                    img_data["size_bytes"] = dl.size_bytes

            output["images"].append(img_data)

    if result.error:
        output["error"] = result.error

    return json.dumps(output, indent=2)


def main():
    """Main entry point."""
    args = parse_args()

    # Handle --list-models
    if args.list_models:
        print(list_models())
        return 0

    # Handle --model-info
    if args.model_info:
        registry = ModelRegistry()
        info = registry.get_model_info(args.model_info)
        if info:
            print(info)
            return 0
        else:
            print(f"Model not found: {args.model_info}")
            print("\nAvailable models:")
            print(list_models())
            return 1

    # Require prompt for generation
    if not args.prompt or not args.prompt.strip():
        print("Error: --prompt is required for image generation")
        print("Use --list-models to see available models")
        return 1

    # Validate seed is non-negative
    if args.seed is not None and args.seed < 0:
        print("Error: --seed must be non-negative")
        return 1

    # Resolve model
    registry = ModelRegistry()
    model_config = registry.resolve(args.model)

    if not model_config:
        print(f"Error: Unknown model '{args.model}'")
        print("\nAvailable models:")
        print(list_models())
        return 1

    if not model_config.is_image_model:
        print(f"Error: '{args.model}' is a video model. Use video.py instead.")
        return 1

    # Build parameters
    params = {
        "prompt": args.prompt,
    }

    # Add size/aspect ratio based on model
    NANO_BANANA_MODELS = [
        "nano-banana-pro", "nano-banana-pro-edit",
        "nano-banana-2", "nano-banana-2-edit",
    ]
    if model_config.id in NANO_BANANA_MODELS:
        # Nano Banana Pro uses aspect_ratio and resolution
        if args.aspect_ratio:
            params["aspect_ratio"] = args.aspect_ratio
        else:
            # Map size preset to aspect ratio
            aspect_map = {
                "square": "1:1",
                "square_hd": "1:1",
                "portrait_4_3": "3:4",
                "portrait_16_9": "9:16",
                "landscape_4_3": "4:3",
                "landscape_16_9": "16:9",
            }
            params["aspect_ratio"] = aspect_map.get(args.size, "1:1")
        params["resolution"] = args.resolution
        params["output_format"] = "png"
        if args.web_search:
            params["enable_web_search"] = True
    elif model_config.id in ["flux-ultra"]:
        # Flux Ultra uses aspect_ratio
        if args.aspect_ratio:
            params["aspect_ratio"] = args.aspect_ratio
        else:
            aspect_map = {
                "square": "1:1",
                "square_hd": "1:1",
                "portrait_4_3": "3:4",
                "portrait_16_9": "9:16",
                "landscape_4_3": "4:3",
                "landscape_16_9": "16:9",
            }
            params["aspect_ratio"] = aspect_map.get(args.size, "16:9")
    elif model_config.id in ["ideogram"]:
        # Ideogram uses aspect_ratio
        if args.aspect_ratio:
            params["aspect_ratio"] = args.aspect_ratio
        else:
            aspect_map = {
                "square": "1:1",
                "square_hd": "1:1",
                "portrait_4_3": "3:4",
                "portrait_16_9": "9:16",
                "landscape_4_3": "4:3",
                "landscape_16_9": "16:9",
            }
            params["aspect_ratio"] = aspect_map.get(args.size, "1:1")
    else:
        # Most models use image_size
        params["image_size"] = args.size

    # Add optional parameters
    if args.num_images > 1:
        params["num_images"] = min(args.num_images, 6)

    if args.seed is not None:
        params["seed"] = args.seed

    if not args.no_safety:
        params["enable_safety_checker"] = True
    else:
        params["enable_safety_checker"] = False

    if args.style and model_config.id == "recraft":
        params["style"] = args.style

    if args.guidance_scale is not None:
        params["guidance_scale"] = args.guidance_scale

    if args.steps is not None:
        params["num_inference_steps"] = args.steps

    # Initialize client
    try:
        client = FalClient()
    except FalAuthError as e:
        if args.json:
            print(json.dumps({"success": False, "error": str(e)}))
        else:
            print(f"Error: {e}")
        return 1

    # Execute generation
    mode = ExecutionMode.ASYNC if args.async_mode else ExecutionMode.SYNC

    if not args.quiet and not args.json:
        print(f"Generating with {model_config.name}...")

    result = client.generate_image(args.model, params, mode)

    if not result.success:
        if args.json:
            print(json.dumps({"success": False, "error": result.error, "model": model_config.id}))
        else:
            print(f"Error: {result.error}")
        return 1

    # Download images if sync mode and not skipped
    downloaded = []
    if not args.async_mode and not args.no_download and result.images:
        output_dir = Path(args.output).expanduser().resolve()
        downloader = ImageDownloader(output_dir=str(output_dir))

        if not args.quiet and not args.json:
            print(f"Downloading to {output_dir}...")

        downloaded = downloader.download_from_result(
            images=result.images,
            prompt=args.prompt,
            prefix=model_config.id
        )

    # Output results
    if args.json:
        print(format_json_output(result, model_config.id, downloaded, args.async_mode))
    else:
        print(format_human_output(result, model_config.name, downloaded, args.async_mode))

    # Exit codes: 0 = success, 1 = error, 2 = partial failure
    if downloaded:
        failures = sum(1 for d in downloaded if not d.success)
        if failures == len(downloaded):
            return 2
        elif failures > 0:
            return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
