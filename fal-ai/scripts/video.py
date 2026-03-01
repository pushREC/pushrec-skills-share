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
FAL.ai Multi-Model Video Generator

Generate high-quality videos using multiple FAL.ai models including Veo 3,
Kling, Luma Ray, WAN, and Hunyuan.

Usage:
    python video.py --prompt "A dragon flying" --model veo3
    python video.py --prompt "Cat walking" --model kling --duration 5
    python video.py --prompt "Animate this" --model luma-ray --image photo.jpg
    python video.py --list-models

Models Available:
    veo3      - Google's flagship (4-8s, $0.20-0.40/s, audio support)
    kling     - Cost-effective (5-10s, $0.07-0.14/s)
    luma-ray  - HDR/cinematic (5-9s, $0.50-4.00/vid, image-to-video)
    wan       - Fast/affordable (3-6s, $0.20-0.40/vid, image-to-video)
    hunyuan   - Open-source (5s, $0.40/vid, video-to-video)

Aliases:
    video, cinematic, audio -> veo3
    video-fast, motion      -> kling
    animate, i2v            -> luma-ray
    video-budget            -> wan
    v2v, opensource         -> hunyuan

Examples:
    python video.py -p "Drone shot of city" -m veo3 --duration 5
    python video.py -p "Animate this" -m luma-ray -i photo.jpg
    python video.py -p "Apply anime style" -m hunyuan -v input.mp4
    python video.py --list-models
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

from core.client import FalClient, ExecutionMode, VideoResult, FalAuthError
from core.media import MediaDownloader, DownloadedMedia
from core.registry import ModelRegistry, MediaType
from core.uploader import FileUploader

VERSION = "2.0.0"

# Default model
DEFAULT_MODEL = "veo3"


def list_models() -> str:
    """Generate formatted list of available video models."""
    registry = ModelRegistry()
    models = registry.list_video_models()

    lines = [
        "Available Video Models:",
        "",
        "ID        | Name                      | Capabilities       | Cost",
        "-" * 75
    ]

    for m in models:
        caps = []
        if m.capabilities.get("text_to_video"):
            caps.append("T2V")
        if m.capabilities.get("image_to_video"):
            caps.append("I2V")
        if m.capabilities.get("video_to_video"):
            caps.append("V2V")
        if m.capabilities.get("audio_generation"):
            caps.append("Audio")

        caps_str = ", ".join(caps) if caps else "T2V"

        lines.append(
            f"{m.id:<9} | {m.name:<25} | {caps_str:<18} | "
            f"${m.price_per_unit:.2f}/{m.pricing_unit}"
        )

    lines.extend([
        "",
        "Aliases:",
        "  video, cinematic, audio -> veo3",
        "  video-fast, motion      -> kling",
        "  animate, i2v            -> luma-ray",
        "  video-budget            -> wan",
        "  v2v, opensource         -> hunyuan",
        "",
        "Capabilities:",
        "  T2V   = Text-to-Video",
        "  I2V   = Image-to-Video (requires --image)",
        "  V2V   = Video-to-Video (requires --video)",
        "  Audio = Native audio generation",
    ])

    return "\n".join(lines)


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Generate videos with FAL.ai models",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Models:
  veo3       Google's flagship (audio, highest quality)
  kling      Cost-effective text/image to video
  luma-ray   HDR/cinematic image-to-video
  wan        Fast, affordable image-to-video
  hunyuan    Open-source, video-to-video

Examples:
  %(prog)s -p "Drone shot of city" -m veo3 --audio
  %(prog)s -p "Animate this photo" -m luma-ray -i photo.jpg
  %(prog)s -p "Apply anime style" -m hunyuan -v input.mp4
  %(prog)s --list-models
        """
    )

    parser.add_argument(
        "--prompt", "-p",
        help="Motion/scene description for video generation"
    )

    parser.add_argument(
        "--model", "-m",
        default=DEFAULT_MODEL,
        help=f"Model to use (default: {DEFAULT_MODEL}). See --list-models"
    )

    parser.add_argument(
        "--image", "-i",
        help="Input image for image-to-video (URL or local path)"
    )

    parser.add_argument(
        "--video", "-v",
        help="Input video for video-to-video (URL or local path)"
    )

    parser.add_argument(
        "--duration", "-d",
        help="Video duration in seconds (model-dependent)"
    )

    parser.add_argument(
        "--resolution", "-r",
        choices=["480p", "720p", "1080p"],
        help="Output resolution"
    )

    parser.add_argument(
        "--aspect-ratio",
        choices=["16:9", "9:16", "1:1"],
        default="16:9",
        help="Video aspect ratio (default: 16:9)"
    )

    parser.add_argument(
        "--audio",
        action="store_true",
        help="Enable audio generation (veo3 only)"
    )

    parser.add_argument(
        "--negative-prompt",
        help="What to avoid in generation"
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
        "--sync",
        action="store_true",
        help="Wait for completion (default is async for video)"
    )

    parser.add_argument(
        "--no-download",
        action="store_true",
        help="Skip downloading video (just return URLs)"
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
        "--version",
        action="version",
        version=f"%(prog)s {VERSION}"
    )

    return parser.parse_args()


def upload_if_local(path: str, client: FalClient, quiet: bool = False) -> str:
    """Upload local file to FAL CDN if path is local, return URL."""
    if path.startswith("http://") or path.startswith("https://"):
        return path

    local_path = Path(path).expanduser().resolve()
    if not local_path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if not quiet:
        print(f"Uploading {local_path.name}...")

    uploader = FileUploader()
    result = uploader.upload_single(str(local_path), silent=quiet)

    if not result.success:
        raise RuntimeError(f"Upload failed: {result.error}")

    return result.cdn_url


def format_human_output(
    result: VideoResult,
    model_name: str,
    video_downloaded: DownloadedMedia = None,
    audio_downloaded: DownloadedMedia = None,
    async_mode: bool = False
) -> str:
    """Format result for human-readable output."""
    lines = []

    if async_mode:
        lines.append(f"\n[ASYNC] Video job submitted to {model_name}")
        lines.append(f"  Job ID: {result.job_id}")
        lines.append(f"  Status: {result.status}")
        lines.append(f"\n  Check status with:")
        lines.append(f"    python status.py -j {result.job_id} -m {result.model} -t video")
        lines.append(f"\n  Or wait for completion:")
        lines.append(f"    python status.py -j {result.job_id} -m {result.model} -t video --wait")
    else:
        lines.append(f"\n[SUCCESS] Video generated with {model_name}")

        if result.video_url:
            lines.append(f"  Video URL: {result.video_url}")

        if result.audio_url:
            lines.append(f"  Audio URL: {result.audio_url}")

        if result.duration:
            lines.append(f"  Duration: {result.duration}s")

        if result.fps:
            lines.append(f"  FPS: {result.fps}")

        if video_downloaded and video_downloaded.success:
            size_mb = video_downloaded.size_bytes / (1024 * 1024)
            lines.append(f"  Saved: {video_downloaded.local_path} ({size_mb:.1f} MB)")

        if audio_downloaded and audio_downloaded.success:
            lines.append(f"  Audio saved: {audio_downloaded.local_path}")

    return "\n".join(lines)


def format_json_output(
    result: VideoResult,
    model_name: str,
    video_downloaded: DownloadedMedia = None,
    audio_downloaded: DownloadedMedia = None,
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
        output["check_command"] = f"python status.py -j {result.job_id} -m {result.model} -t video"
    else:
        output["video_url"] = result.video_url
        output["audio_url"] = result.audio_url
        output["duration"] = result.duration
        output["fps"] = result.fps

        if video_downloaded and video_downloaded.success:
            output["video_path"] = str(video_downloaded.local_path)
            output["video_size_bytes"] = video_downloaded.size_bytes

        if audio_downloaded and audio_downloaded.success:
            output["audio_path"] = str(audio_downloaded.local_path)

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
        print("Error: --prompt is required for video generation")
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

    if not model_config.is_video_model:
        print(f"Error: '{args.model}' is an image model. Use image.py instead.")
        return 1

    # Check capability requirements
    if args.image and not model_config.capabilities.get("image_to_video"):
        print(f"Error: '{args.model}' does not support image-to-video.")
        print("Models with I2V: veo3, kling, luma-ray, wan")
        return 1

    if args.video and not model_config.capabilities.get("video_to_video"):
        print(f"Error: '{args.model}' does not support video-to-video.")
        print("Models with V2V: hunyuan")
        return 1

    if args.audio and not model_config.capabilities.get("audio_generation"):
        if not args.quiet:
            print(f"Warning: '{args.model}' does not support audio. Ignoring --audio flag.")

    # Initialize client
    try:
        client = FalClient()
    except FalAuthError as e:
        if args.json:
            print(json.dumps({"success": False, "error": str(e)}))
        else:
            print(f"Error: {e}")
        return 1

    # Build parameters
    params = {
        "prompt": args.prompt,
    }

    # Handle input files
    try:
        if args.image:
            params["image_url"] = upload_if_local(args.image, client, args.quiet)

        if args.video:
            params["video_url"] = upload_if_local(args.video, client, args.quiet)
    except (FileNotFoundError, RuntimeError) as e:
        if args.json:
            print(json.dumps({"success": False, "error": str(e)}))
        else:
            print(f"Error: {e}")
        return 1

    # Add optional parameters
    if args.duration:
        params["duration"] = args.duration

    if args.resolution:
        params["resolution"] = args.resolution

    if args.aspect_ratio:
        params["aspect_ratio"] = args.aspect_ratio

    if args.audio and model_config.capabilities.get("audio_generation"):
        params["generate_audio"] = True

    if args.negative_prompt:
        params["negative_prompt"] = args.negative_prompt

    if args.seed is not None:
        params["seed"] = args.seed

    # Execute generation
    async_mode = not args.sync  # Default to async for video
    mode = ExecutionMode.SYNC if args.sync else ExecutionMode.ASYNC

    if not args.quiet and not args.json:
        mode_str = "sync" if args.sync else "async"
        print(f"Generating video with {model_config.name} ({mode_str})...")

    result = client.generate_video(args.model, params, mode)

    if not result.success:
        if args.json:
            print(json.dumps({"success": False, "error": result.error, "model": model_config.id}))
        else:
            print(f"Error: {result.error}")
        return 1

    # Download video if sync mode and not skipped
    video_downloaded = None
    audio_downloaded = None

    if not async_mode and not args.no_download and result.video_url:
        output_dir = Path(args.output).expanduser().resolve()
        downloader = MediaDownloader(output_dir=str(output_dir))

        if not args.quiet and not args.json:
            print(f"Downloading to {output_dir}...")

        if result.video_url:
            video_downloaded = downloader.download_video(
                url=result.video_url,
                prompt=args.prompt,
                prefix=model_config.id,
                silent=args.quiet or args.json
            )

        if result.audio_url:
            audio_downloaded = downloader.download_audio(
                url=result.audio_url,
                prompt=args.prompt,
                prefix=model_config.id,
                silent=args.quiet or args.json
            )

    # Output results
    if args.json:
        print(format_json_output(result, model_config.id, video_downloaded, audio_downloaded, async_mode))
    else:
        print(format_human_output(result, model_config.name, video_downloaded, audio_downloaded, async_mode))

    return 0


if __name__ == "__main__":
    sys.exit(main())
