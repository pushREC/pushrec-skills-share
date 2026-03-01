#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.8"
# dependencies = [
#     "fal-client>=0.5.0",
#     "python-dotenv>=1.0.0",
#     "requests>=2.28.0",
# ]
# ///
"""
FAL.ai Async Job Status Checker

Check the status of async jobs submitted via image.py, video.py, or edit.py.
Supports both image and video models via the model registry.

Usage:
    python status.py --job-id abc123 --model flux-schnell
    python status.py --job-id abc123 --model veo3 --type video
    python status.py --job-id abc123 --wait  # Poll until complete

Examples:
    # Check image job
    python status.py -j abc123 -m flux-schnell
    python status.py -j abc123 -m seedream

    # Check video job
    python status.py -j abc123 -m veo3 -t video
    python status.py -j abc123 -m kling -t video --wait

    # Legacy (backward compat) - uses seedream endpoint
    python status.py -j abc123 -t t2i
"""

import sys
import argparse
import json
from pathlib import Path
from time import sleep
from datetime import datetime

# Add parent dir for core imports
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from core.client import FalClient, FalAuthError
from core.registry import ModelRegistry
from core.media import MediaDownloader

VERSION = "2.0.0"

# Legacy endpoint mapping (backward compatibility)
LEGACY_ENDPOINTS = {
    "t2i": "fal-ai/bytedance/seedream/v4.5/text-to-image",
    "generate": "fal-ai/bytedance/seedream/v4.5/text-to-image",
    "edit": "fal-ai/bytedance/seedream/v4.5/edit",
}


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Check status of async FAL.ai jobs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Models (use --model):
  Image: flux-schnell, flux-dev, flux-pro, flux-ultra, seedream, recraft, ideogram
  Video: veo3, kling, luma-ray, wan, hunyuan

Legacy Types (use --type, backward compat):
  t2i, generate  Seedream text-to-image
  edit           Seedream edit

Examples:
  %(prog)s -j abc123 -m flux-schnell
  %(prog)s -j abc123 -m veo3 -t video --wait
  %(prog)s -j abc123 -t t2i  # Legacy mode
        """
    )

    parser.add_argument(
        "--job-id", "-j",
        help="Job/request ID from async submission"
    )

    parser.add_argument(
        "--model", "-m",
        help="Model ID or alias (e.g., flux-schnell, veo3). Use --list-models to see all."
    )

    parser.add_argument(
        "--type", "-t",
        choices=["image", "video", "t2i", "generate", "edit"],
        default="image",
        help="Job type: image, video, or legacy (t2i/generate/edit)"
    )

    parser.add_argument(
        "--wait", "-w",
        action="store_true",
        help="Poll until job completes"
    )

    parser.add_argument(
        "--timeout",
        type=int,
        default=600,
        help="Max wait time in seconds (default: 600)"
    )

    parser.add_argument(
        "--interval",
        type=int,
        default=2,
        help="Poll interval in seconds (default: 2)"
    )

    parser.add_argument(
        "--download", "-d",
        action="store_true",
        help="Download media when complete"
    )

    parser.add_argument(
        "--output", "-o",
        default=".",
        help="Output directory for downloads (default: current directory)"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON"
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
        "--version", "-v",
        action="version",
        version=f"%(prog)s {VERSION}"
    )

    return parser.parse_args()


def list_models():
    """List all available models."""
    registry = ModelRegistry()

    lines = ["Available Models:", ""]

    lines.append("IMAGE MODELS:")
    for m in registry.list_image_models():
        lines.append(f"  {m.id:<13} - {m.name}")

    lines.append("")
    lines.append("VIDEO MODELS:")
    for m in registry.list_video_models():
        lines.append(f"  {m.id:<13} - {m.name}")

    lines.extend([
        "",
        "Legacy types (backward compat):",
        "  t2i, generate, edit -> Seedream endpoints"
    ])

    return "\n".join(lines)


def format_image_status(result, args, downloaded=None) -> str:
    """Format image job status output."""
    status_upper = result.status.upper()

    # Status emoji
    status_icons = {
        "COMPLETED": "[OK]",
        "IN_PROGRESS": "[...]",
        "IN_QUEUE": "[Q]",
        "QUEUED": "[Q]",
        "FAILED": "[FAIL]",
    }
    icon = status_icons.get(status_upper, "[?]")

    lines = [
        "",
        f"  Job ID: {args.job_id}",
        f"  Status: {icon} {status_upper}",
    ]

    if args.model:
        lines.append(f"  Model:  {args.model}")

    if result.status == "completed" and result.images:
        lines.append(f"  Images: {len(result.images)}")

        if result.seed:
            lines.append(f"  Seed:   {result.seed}")

        lines.append("")
        lines.append("  Image URLs:")
        for i, img in enumerate(result.images, 1):
            url = img.get('url', 'N/A')
            lines.append(f"    {i}. {url}")

        if downloaded:
            lines.append("")
            lines.append("  Downloaded:")
            for dl in downloaded:
                if dl.success:
                    lines.append(f"    {dl.local_path}")
        elif not args.download:
            # Download command
            urls_str = " ".join(f'"{img.get("url")}"' for img in result.images if img.get("url"))
            lines.extend([
                "",
                "  Download with:",
                f"    python download.py -u {urls_str}",
            ])

    elif result.status == "failed":
        lines.append(f"  Error: {result.error or 'Unknown error'}")

    lines.append("")
    return "\n".join(lines)


def format_video_status(result, args, video_downloaded=None, audio_downloaded=None) -> str:
    """Format video job status output."""
    status_upper = result.status.upper()

    # Status emoji
    status_icons = {
        "COMPLETED": "[OK]",
        "IN_PROGRESS": "[...]",
        "IN_QUEUE": "[Q]",
        "QUEUED": "[Q]",
        "FAILED": "[FAIL]",
    }
    icon = status_icons.get(status_upper, "[?]")

    lines = [
        "",
        f"  Job ID: {args.job_id}",
        f"  Status: {icon} {status_upper}",
    ]

    if args.model:
        lines.append(f"  Model:  {args.model}")

    if result.status == "completed":
        if result.video_url:
            lines.append(f"  Video:  {result.video_url}")

        if result.audio_url:
            lines.append(f"  Audio:  {result.audio_url}")

        if result.duration:
            lines.append(f"  Duration: {result.duration}s")

        if result.fps:
            lines.append(f"  FPS:    {result.fps}")

        if video_downloaded and video_downloaded.success:
            size_mb = video_downloaded.size_bytes / (1024 * 1024)
            lines.extend([
                "",
                "  Downloaded:",
                f"    Video: {video_downloaded.local_path} ({size_mb:.1f} MB)"
            ])
            if audio_downloaded and audio_downloaded.success:
                lines.append(f"    Audio: {audio_downloaded.local_path}")

        elif result.video_url and not args.download:
            lines.extend([
                "",
                "  Download with:",
                f"    python video.py --download {result.video_url}",
            ])

    elif result.status == "failed":
        lines.append(f"  Error: {result.error or 'Unknown error'}")

    lines.append("")
    return "\n".join(lines)


def format_json_output(result, args, is_video=False, video_downloaded=None, audio_downloaded=None, image_downloaded=None) -> str:
    """Format JSON output."""
    output = {
        "job_id": args.job_id,
        "status": result.status,
        "success": result.success,
        "type": "video" if is_video else "image",
    }

    if args.model:
        output["model"] = args.model

    if is_video:
        if result.video_url:
            output["video_url"] = result.video_url
        if result.audio_url:
            output["audio_url"] = result.audio_url
        if result.duration:
            output["duration"] = result.duration
        if result.fps:
            output["fps"] = result.fps

        # Include downloaded file paths
        if video_downloaded and video_downloaded.success:
            output["video_path"] = str(video_downloaded.local_path)
            output["video_size_bytes"] = video_downloaded.size_bytes
        if audio_downloaded and audio_downloaded.success:
            output["audio_path"] = str(audio_downloaded.local_path)
    else:
        if result.images:
            output["images"] = [img.get("url") for img in result.images]
            output["image_count"] = len(result.images)
        if result.seed:
            output["seed"] = result.seed

        # Include downloaded file paths
        if image_downloaded:
            output["downloaded"] = []
            for dl in image_downloaded:
                if dl.success:
                    output["downloaded"].append({
                        "local_path": str(dl.local_path),
                        "size_bytes": dl.size_bytes if hasattr(dl, 'size_bytes') else None
                    })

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

    # Require job-id for status checks
    if not args.job_id:
        print("Error: --job-id is required for status checks", file=sys.stderr)
        print("Use --list-models to see available models", file=sys.stderr)
        return 1

    # Validate timeout is positive
    if args.timeout < 1:
        print("Error: --timeout must be at least 1 second", file=sys.stderr)
        return 1

    # Initialize client
    try:
        client = FalClient()
    except FalAuthError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    # Determine endpoint and type
    registry = ModelRegistry()
    is_video = False
    endpoint = None

    if args.model:
        # Use model registry
        config = registry.resolve(args.model)
        if not config:
            print(f"ERROR: Unknown model '{args.model}'", file=sys.stderr)
            print("\nUse --list-models to see available models", file=sys.stderr)
            return 1

        endpoint = config.endpoint
        is_video = config.is_video_model

        # Override with explicit type if provided
        if args.type == "video":
            is_video = True
        elif args.type == "image":
            is_video = False

    elif args.type in LEGACY_ENDPOINTS:
        # Legacy mode
        endpoint = LEGACY_ENDPOINTS[args.type]
        is_video = False

    else:
        # Default to seedream for backward compatibility
        endpoint = LEGACY_ENDPOINTS["t2i"]
        is_video = args.type == "video"
        if is_video:
            print("ERROR: --model required for video jobs", file=sys.stderr)
            return 1

    start_time = datetime.now()

    if args.wait:
        # Poll until complete
        if not args.quiet:
            print(f"Waiting for job {args.job_id}...", file=sys.stderr)

        while True:
            elapsed = (datetime.now() - start_time).total_seconds()

            if elapsed > args.timeout:
                print(f"ERROR: Timeout after {args.timeout}s", file=sys.stderr)
                return 1

            if is_video:
                result = client.check_video_status(args.model, args.job_id)
            else:
                result = client.check_status(endpoint, args.job_id)

            if result.status == "completed":
                break
            elif result.status == "failed":
                print(f"ERROR: Job failed: {result.error}", file=sys.stderr)
                return 1

            if not args.quiet:
                print(f"  Status: {result.status.upper()} ({int(elapsed)}s elapsed)",
                      file=sys.stderr)
            sleep(args.interval)

    else:
        # Single status check
        if is_video:
            result = client.check_video_status(args.model, args.job_id)
        else:
            result = client.check_status(endpoint, args.job_id)

    # Download if requested and complete
    video_downloaded = None
    audio_downloaded = None
    image_downloaded = None

    if args.download and result.status == "completed":
        output_dir = Path(args.output).expanduser().resolve()

        if is_video and result.video_url:
            downloader = MediaDownloader(output_dir=str(output_dir))

            if not args.quiet and not args.json:
                print(f"Downloading to {output_dir}...", file=sys.stderr)

            video_downloaded = downloader.download_video(
                url=result.video_url,
                prompt="async_job",
                prefix=args.model or "video",
                silent=args.quiet or args.json
            )

            if result.audio_url:
                audio_downloaded = downloader.download_audio(
                    url=result.audio_url,
                    prompt="async_job",
                    prefix=args.model or "video",
                    silent=args.quiet or args.json
                )

        elif not is_video and result.images:
            from core.downloader import ImageDownloader
            downloader = ImageDownloader(output_dir=str(output_dir))

            if not args.quiet and not args.json:
                print(f"Downloading to {output_dir}...", file=sys.stderr)

            image_downloaded = downloader.download_from_result(
                images=result.images,
                prompt="async_job",
                prefix=args.model or "image"
            )

    # Output
    if args.json:
        print(format_json_output(result, args, is_video, video_downloaded, audio_downloaded, image_downloaded))
    else:
        if is_video:
            print(format_video_status(result, args, video_downloaded, audio_downloaded))
        else:
            print(format_image_status(result, args, image_downloaded))

    # Exit code based on status
    if result.status == "completed":
        return 0
    elif result.status == "failed":
        return 1
    else:
        return 0  # Still in progress


if __name__ == "__main__":
    sys.exit(main())
