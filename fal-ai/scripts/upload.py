#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.8"
# dependencies = [
#     "fal-client>=0.5.0",
#     "python-dotenv>=1.0.0",
#     "Pillow>=9.0.0",
# ]
# ///
"""
FAL.ai File Uploader

Upload local files to FAL.ai CDN for use with other scripts.

Usage:
    python upload.py --files "image1.jpg" "image2.png"
    python upload.py -f ~/Downloads/photo.jpg --json

Examples:
    # Upload single file
    python upload.py -f ./my_image.png

    # Upload multiple files
    python upload.py -f "photo1.jpg" "photo2.jpg" "photo3.jpg"

    # Get JSON output for scripting
    python upload.py -f image.png --json

    # Use with edit.py
    URL=$(python upload.py -f local.jpg --json | jq -r '.uploads[0].cdn_url')
    python edit.py -p "Edit this" -i "$URL"
"""

import sys
import argparse
import json
from pathlib import Path
from datetime import datetime

# Add parent dir for core imports
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from core.uploader import FileUploader, UploadedFile, UploadError

VERSION = "1.0.0"


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Upload files to FAL.ai CDN",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -f image.jpg
  %(prog)s -f "img1.png" "img2.png" --json
  %(prog)s -f ~/Downloads/photo.jpg

Supported formats: JPEG, PNG, WebP, GIF, BMP
Max file size: 100MB
CDN retention: 7 days minimum
        """
    )

    parser.add_argument(
        "--files", "-f",
        nargs="+",
        required=True,
        help="Local file paths to upload"
    )

    parser.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Upload timeout in seconds (default: 120)"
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
        "--version", "-v",
        action="version",
        version=f"%(prog)s {VERSION}"
    )

    return parser.parse_args()


def format_output(results: list, elapsed: float) -> str:
    """Format human-readable output."""
    success_count = sum(1 for r in results if r.success)

    lines = [
        "",
        "=" * 55,
        "   FAL.ai File Upload Complete",
        "=" * 55,
        "",
        f"  Uploaded: {success_count}/{len(results)} files",
        f"  Time:     {elapsed:.1f}s",
        "",
    ]

    for i, r in enumerate(results, 1):
        if r.success:
            size_kb = r.size_bytes / 1024
            dims = f"{r.width}x{r.height}" if r.width else "N/A"
            lines.append(f"  {i}. {r.local_path.name}")
            lines.append(f"     URL: {r.cdn_url}")
            lines.append(f"     Size: {size_kb:.1f} KB | Dimensions: {dims}")
        else:
            lines.append(f"  {i}. FAILED: {r.local_path}")
            lines.append(f"     Error: {r.error}")

    lines.extend(["", "=" * 55, ""])
    return "\n".join(lines)


def format_json_output(results: list, elapsed: float) -> str:
    """Format JSON output."""
    output = {
        "success": all(r.success for r in results),
        "uploaded": sum(1 for r in results if r.success),
        "total": len(results),
        "elapsed_seconds": round(elapsed, 2),
        "uploads": []
    }

    for r in results:
        upload_data = {
            "local_path": str(r.local_path),
            "success": r.success,
        }

        if r.success:
            upload_data["cdn_url"] = r.cdn_url
            upload_data["size_bytes"] = r.size_bytes
            upload_data["width"] = r.width
            upload_data["height"] = r.height
            upload_data["upload_method"] = r.upload_method
        else:
            upload_data["error"] = r.error

        output["uploads"].append(upload_data)

    return json.dumps(output, indent=2)


def log(message: str, args: argparse.Namespace):
    """Print message if not in quiet mode."""
    if not args.quiet:
        print(message, file=sys.stderr)


def main():
    """Main entry point."""
    args = parse_args()
    start_time = datetime.now()

    # Initialize uploader
    try:
        uploader = FileUploader(timeout=args.timeout)
    except UploadError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Failed to initialize uploader: {e}", file=sys.stderr)
        sys.exit(1)

    # Expand and resolve paths
    paths = []
    for p in args.files:
        try:
            expanded = Path(p).expanduser().resolve()
            paths.append(expanded)
        except Exception as e:
            print(f"ERROR: Invalid path '{p}': {e}", file=sys.stderr)
            sys.exit(1)

    # Upload
    log(f"Uploading {len(paths)} file(s)...", args)
    results = uploader.upload_batch(paths, silent=args.quiet)

    elapsed = (datetime.now() - start_time).total_seconds()

    # Output
    if args.json:
        print(format_json_output(results, elapsed))
    else:
        print(format_output(results, elapsed))

    # Exit code: 0=all success, 1=all failed, 2=partial
    if all(r.success for r in results):
        sys.exit(0)
    elif any(r.success for r in results):
        sys.exit(2)  # Partial success
    else:
        sys.exit(1)  # All failed


if __name__ == "__main__":
    main()
