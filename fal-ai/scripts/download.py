#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.8"
# dependencies = [
#     "requests>=2.28.0",
#     "Pillow>=9.0.0",
# ]
# ///
"""
Standalone Image Downloader for FAL.ai URLs

Download images from FAL.ai or any URL to local storage.

Usage:
    python download.py --urls "url1" "url2" --output ~/Downloads
    python download.py -u "url1" -o ./images --prefix my_project

Examples:
    # Download single image
    python download.py -u "https://fal.media/files/abc/image.png"

    # Download multiple images to Downloads folder
    python download.py \\
      -u "https://..." "https://..." \\
      -o ~/Downloads

    # Download with custom prefix
    python download.py \\
      -u "https://..." \\
      -o ./output \\
      -p "project_v2"
"""

import sys
import argparse
import json
from pathlib import Path

# Add parent dir for core imports
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

from core.downloader import ImageDownloader, DownloadError

VERSION = "1.0.0"


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Download images from URLs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -u "https://fal.media/files/abc/image.png"
  %(prog)s -u "url1" "url2" -o ~/Downloads
  %(prog)s -u "url1" -o ./images -p "my_project"
        """
    )

    parser.add_argument(
        "--urls", "-u",
        nargs="+",
        required=True,
        help="Image URLs to download"
    )

    parser.add_argument(
        "--output", "-o",
        default=".",
        help="Output directory (default: current directory)"
    )

    parser.add_argument(
        "--prefix", "-p",
        default=None,
        help="Filename prefix (default: seedream)"
    )

    parser.add_argument(
        "--prompt",
        default="",
        help="Original prompt (used in filename)"
    )

    parser.add_argument(
        "--timeout",
        type=int,
        default=60,
        help="Download timeout in seconds (default: 60)"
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

    return parser.parse_args()


def format_output(results: list, args) -> str:
    """Format human-readable output."""
    success_count = sum(1 for r in results if r.success)
    total = len(results)

    lines = [
        "",
        f"  Downloaded {success_count}/{total} images",
        "",
    ]

    for i, r in enumerate(results, 1):
        if r.success:
            dims = f"{r.width}x{r.height}" if r.width else "?"
            size_kb = r.size_bytes / 1024
            lines.append(f"  ✓ {i}. {r.local_path}")
            lines.append(f"       {dims} | {size_kb:.1f} KB")
        else:
            lines.append(f"  ✗ {i}. FAILED: {r.error}")
            lines.append(f"       URL: {r.url}")

    lines.append("")

    return "\n".join(lines)


def format_json_output(results: list, args) -> str:
    """Format JSON output."""
    output = {
        "success": all(r.success for r in results),
        "downloaded": sum(1 for r in results if r.success),
        "total": len(results),
        "output_directory": str(args.output),
        "images": []
    }

    for r in results:
        img_data = {
            "url": r.url,
            "success": r.success,
        }

        if r.success:
            img_data["local_path"] = str(r.local_path)
            img_data["width"] = r.width
            img_data["height"] = r.height
            img_data["size_bytes"] = r.size_bytes
        else:
            img_data["error"] = r.error

        output["images"].append(img_data)

    return json.dumps(output, indent=2)


def main():
    """Main entry point."""
    args = parse_args()

    # Validate URLs
    valid_urls = []
    for url in args.urls:
        url = url.strip()
        if url and (url.startswith('http://') or url.startswith('https://')):
            valid_urls.append(url)
        elif url:
            print(f"Warning: Skipping invalid URL: {url}", file=sys.stderr)

    if not valid_urls:
        print("ERROR: No valid URLs provided", file=sys.stderr)
        sys.exit(1)

    # Initialize downloader
    try:
        downloader = ImageDownloader(
            output_dir=args.output,
            timeout=args.timeout
        )
    except DownloadError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)

    # Download
    if not args.quiet:
        print(f"Downloading {len(valid_urls)} image(s) to {args.output}...",
              file=sys.stderr)

    results = downloader.download_batch(
        urls=valid_urls,
        prompt=args.prompt,
        prefix=args.prefix
    )

    # Output
    if args.json:
        print(format_json_output(results, args))
    else:
        print(format_output(results, args))

    # Exit code
    if all(r.success for r in results):
        sys.exit(0)
    elif any(r.success for r in results):
        sys.exit(2)  # Partial success
    else:
        sys.exit(1)  # Complete failure


if __name__ == "__main__":
    main()
