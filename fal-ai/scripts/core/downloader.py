#!/usr/bin/env python3
"""
Image Download Utilities

Handles downloading images from FAL.ai URLs with:
- Streaming downloads (memory efficient)
- Retry logic with exponential backoff
- Filename sanitization
- Progress reporting
- Dimension extraction

Usage:
    downloader = ImageDownloader(output_dir="./images")
    results = downloader.download_batch(
        urls=["https://..."],
        prompt="A beautiful sunset",
        prefix="my_project"
    )
"""

import os
import re
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Tuple
from dataclasses import dataclass
from time import sleep
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed

# Optional imports handled gracefully
try:
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


@dataclass
class DownloadedImage:
    """Result of a single image download."""
    url: str
    local_path: Optional[Path] = None
    success: bool = False
    error: Optional[str] = None
    size_bytes: int = 0
    width: Optional[int] = None
    height: Optional[int] = None

    def __str__(self) -> str:
        if self.success:
            dims = f"{self.width}x{self.height}" if self.width else "?"
            size_kb = self.size_bytes / 1024
            return f"{self.local_path} ({dims}, {size_kb:.1f} KB)"
        return f"FAILED: {self.error}"


class DownloadError(Exception):
    """Error during image download."""
    pass


class ImageDownloader:
    """
    Download images from URLs with robust error handling.

    Features:
    - Streaming downloads for memory efficiency
    - Exponential backoff retry logic
    - Automatic filename generation
    - Path sanitization
    - Dimension extraction (with PIL)
    """

    DEFAULT_TIMEOUT = 60
    MAX_RETRIES = 3
    CHUNK_SIZE = 8192
    VALID_EXTENSIONS = ('jpg', 'jpeg', 'png', 'webp', 'gif')
    DEFAULT_EXTENSION = 'png'
    MAX_WORKERS = 6  # Parallel download threads

    def __init__(
        self,
        output_dir: str = ".",
        timeout: int = DEFAULT_TIMEOUT,
        max_workers: int = MAX_WORKERS
    ):
        """
        Initialize downloader.

        Args:
            output_dir: Directory to save images (supports ~)
            timeout: Request timeout in seconds
            max_workers: Maximum parallel downloads (default: 6)
        """
        if not HAS_REQUESTS:
            raise ImportError(
                "requests library required. Install with:\n"
                "  pip install requests"
            )

        self.output_dir = self._resolve_path(output_dir)
        self.timeout = timeout
        self.max_workers = max_workers
        self._ensure_dir_exists()

        # Create session with connection pooling
        self.session = requests.Session()
        adapter = HTTPAdapter(
            pool_connections=10,
            pool_maxsize=10,
            max_retries=Retry(total=0)  # We handle retries ourselves
        )
        self.session.mount('https://', adapter)
        self.session.mount('http://', adapter)
        self.session.headers.update({
            'User-Agent': 'FAL-Skill/1.0',
            'Accept': 'image/*'
        })

    def _resolve_path(self, path: str) -> Path:
        """Resolve path with ~ expansion and absolute resolution."""
        expanded = os.path.expanduser(path)
        return Path(expanded).resolve()

    def _ensure_dir_exists(self):
        """Create output directory if needed."""
        try:
            self.output_dir.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            raise DownloadError(f"Cannot create output directory: {e}")

    def _sanitize_filename(self, text: str, max_length: int = 40) -> str:
        """
        Remove invalid characters from filename component.

        Args:
            text: Raw text to sanitize
            max_length: Maximum length of result

        Returns:
            Safe filename component
        """
        if not text:
            return ""

        # Remove invalid filename characters
        sanitized = re.sub(r'[<>:"/\\|?*\x00-\x1f\x7f]', '', text)

        # Replace spaces and special chars with underscores
        sanitized = re.sub(r'[\s\-\.]+', '_', sanitized)

        # Collapse multiple underscores
        sanitized = re.sub(r'_+', '_', sanitized)

        # Remove leading/trailing underscores and truncate
        return sanitized[:max_length].strip('_')

    def _get_extension(self, url: str, content_type: Optional[str] = None) -> str:
        """
        Determine file extension from URL or content type.

        Args:
            url: Image URL
            content_type: HTTP Content-Type header value

        Returns:
            File extension without dot
        """
        # Try URL path first
        try:
            path = urlparse(url).path
            if '.' in path:
                ext = path.rsplit('.', 1)[-1].lower()
                if ext in self.VALID_EXTENSIONS:
                    return ext
        except Exception:
            pass

        # Try content type
        if content_type:
            type_map = {
                'image/jpeg': 'jpg',
                'image/jpg': 'jpg',
                'image/png': 'png',
                'image/webp': 'webp',
                'image/gif': 'gif'
            }
            # Handle content type with charset
            base_type = content_type.split(';')[0].strip().lower()
            if base_type in type_map:
                return type_map[base_type]

        return self.DEFAULT_EXTENSION

    def _generate_filename(
        self,
        prompt: str,
        index: int,
        extension: str,
        prefix: Optional[str] = None
    ) -> str:
        """
        Generate timestamped filename.

        Format: [prefix_]seedream_YYYYMMDD_HHMMSS_prompt_N.ext

        Args:
            prompt: Generation prompt (for filename)
            index: Image index (0-based)
            extension: File extension
            prefix: Optional prefix

        Returns:
            Generated filename
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        sanitized_prompt = self._sanitize_filename(prompt)

        parts = ["seedream", timestamp]

        if prefix:
            sanitized_prefix = self._sanitize_filename(prefix, max_length=20)
            if sanitized_prefix:
                parts.insert(0, sanitized_prefix)

        if sanitized_prompt:
            parts.append(sanitized_prompt)

        parts.append(str(index + 1))

        return f"{'_'.join(parts)}.{extension}"

    def download_single(
        self,
        url: str,
        filename: str,
        silent: bool = False
    ) -> DownloadedImage:
        """
        Download single image with retry logic.

        Args:
            url: Image URL
            filename: Target filename
            silent: Suppress progress output (for parallel downloads)

        Returns:
            DownloadedImage with result
        """
        local_path = self.output_dir / filename
        last_error = None

        for attempt in range(self.MAX_RETRIES):
            try:
                # Use session for connection pooling
                response = self.session.get(
                    url,
                    timeout=self.timeout,
                    stream=True
                )
                response.raise_for_status()

                # Write to file in chunks
                size = 0
                with open(local_path, 'wb') as f:
                    for chunk in response.iter_content(self.CHUNK_SIZE):
                        if chunk:
                            f.write(chunk)
                            size += len(chunk)

                # Verify file was written
                if size == 0:
                    raise DownloadError("Downloaded file is empty")

                # Get dimensions if PIL available
                width, height = self._get_image_dimensions(local_path)

                return DownloadedImage(
                    url=url,
                    local_path=local_path,
                    success=True,
                    size_bytes=size,
                    width=width,
                    height=height
                )

            except requests.Timeout as e:
                last_error = f"Timeout after {self.timeout}s"
                if attempt < self.MAX_RETRIES - 1:
                    wait_time = 2 ** attempt
                    if not silent:
                        print(f"  Retry {attempt + 1}/{self.MAX_RETRIES} in {wait_time}s...",
                              file=sys.stderr)
                    sleep(wait_time)
                    continue

            except requests.HTTPError as e:
                status_code = e.response.status_code if e.response else "unknown"
                last_error = f"HTTP {status_code}: {e}"
                # Don't retry client errors (4xx)
                if e.response and 400 <= e.response.status_code < 500:
                    break

            except requests.RequestException as e:
                last_error = f"Request failed: {e}"
                if attempt < self.MAX_RETRIES - 1:
                    sleep(2 ** attempt)
                    continue

            except IOError as e:
                last_error = f"Failed to write file: {e}"
                break

            except Exception as e:
                last_error = f"Unexpected error: {e}"
                break

        # Clean up partial file on failure
        if local_path.exists():
            try:
                local_path.unlink()
            except Exception:
                pass

        return DownloadedImage(
            url=url,
            success=False,
            error=last_error or "Unknown error"
        )

    def _get_image_dimensions(self, path: Path) -> Tuple[Optional[int], Optional[int]]:
        """
        Get image dimensions without loading full image.

        Args:
            path: Path to image file

        Returns:
            Tuple of (width, height) or (None, None) if unavailable
        """
        if not HAS_PIL:
            return None, None

        try:
            with Image.open(path) as img:
                return img.size
        except Exception:
            return None, None

    def download_batch(
        self,
        urls: List[str],
        prompt: str = "",
        prefix: Optional[str] = None
    ) -> List[DownloadedImage]:
        """
        Download multiple images in parallel.

        Args:
            urls: List of image URLs
            prompt: Generation prompt (for filename)
            prefix: Optional filename prefix

        Returns:
            List of DownloadedImage results (in original order)
        """
        if not urls:
            return []

        # Prepare download tasks: (index, url, filename)
        tasks = []
        for i, url in enumerate(urls):
            # Infer extension from URL (no HEAD request needed)
            ext = self._get_extension(url)
            filename = self._generate_filename(prompt, i, ext, prefix)
            tasks.append((i, url, filename))

        # For single image, download directly (no thread overhead)
        if len(tasks) == 1:
            i, url, filename = tasks[0]
            print(f"  Downloading image 1/1...", file=sys.stderr)
            result = self.download_single(url, filename)
            if result.success:
                print(f"    Saved: {result.local_path.name}", file=sys.stderr)
            else:
                print(f"    Failed: {result.error}", file=sys.stderr)
            return [result]

        # Parallel download for multiple images
        results = [None] * len(tasks)
        print(f"  Downloading {len(tasks)} images in parallel...", file=sys.stderr)

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all downloads
            future_to_task = {
                executor.submit(self.download_single, url, filename, silent=True): (i, url, filename)
                for i, url, filename in tasks
            }

            # Collect results as they complete
            for future in as_completed(future_to_task):
                i, url, filename = future_to_task[future]
                try:
                    result = future.result()
                    results[i] = result
                    if result.success:
                        print(f"    [{i + 1}/{len(tasks)}] Saved: {result.local_path.name}", file=sys.stderr)
                    else:
                        print(f"    [{i + 1}/{len(tasks)}] Failed: {result.error}", file=sys.stderr)
                except Exception as e:
                    results[i] = DownloadedImage(
                        url=url,
                        success=False,
                        error=f"Thread error: {e}"
                    )
                    print(f"    [{i + 1}/{len(tasks)}] Failed: {e}", file=sys.stderr)

        return results

    def download_from_result(
        self,
        images: List[dict],
        prompt: str = "",
        prefix: Optional[str] = None
    ) -> List[DownloadedImage]:
        """
        Download images from FAL.ai result format.

        Args:
            images: List of image dicts with 'url' key
            prompt: Generation prompt
            prefix: Optional filename prefix

        Returns:
            List of DownloadedImage results
        """
        urls = [img.get('url') for img in images if img.get('url')]
        return self.download_batch(urls, prompt, prefix)
