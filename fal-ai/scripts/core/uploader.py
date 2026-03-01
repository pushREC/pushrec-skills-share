#!/usr/bin/env python3
"""
File Upload Utilities for FAL.ai

Handles uploading local files to FAL.ai CDN with:
- Auto-detection of local paths vs URLs
- Retry logic with exponential backoff
- Batch parallel uploads (respecting rate limits)
- File validation (type, size)
- Progress reporting

Usage:
    uploader = FileUploader()

    # Single upload
    result = uploader.upload_single("./image.jpg")
    print(result.cdn_url)

    # Batch upload
    results = uploader.upload_batch(["a.jpg", "b.png", "c.webp"])

    # Mixed URLs and local paths
    urls, uploads = uploader.resolve_inputs([
        "https://example.com/img.jpg",
        "./local_image.png"
    ])
"""

import os
import sys
from pathlib import Path
from typing import List, Optional, Tuple, Union
from dataclasses import dataclass
from time import sleep
from concurrent.futures import ThreadPoolExecutor, as_completed

# Optional imports handled gracefully
try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


@dataclass
class UploadedFile:
    """Result of a single file upload."""
    local_path: Path
    cdn_url: Optional[str] = None
    success: bool = False
    error: Optional[str] = None
    size_bytes: int = 0
    width: Optional[int] = None
    height: Optional[int] = None
    content_type: Optional[str] = None
    upload_method: str = "standard"  # "standard" or "multipart"

    def __str__(self) -> str:
        if self.success:
            dims = f"{self.width}x{self.height}" if self.width else "?"
            size_kb = self.size_bytes / 1024
            return f"{self.local_path.name} -> {self.cdn_url} ({dims}, {size_kb:.1f} KB)"
        return f"FAILED: {self.local_path} - {self.error}"


class UploadError(Exception):
    """Base exception for upload errors."""
    pass


class FileValidationError(UploadError):
    """File validation failed (not found, too large, wrong type)."""
    pass


class UploadNetworkError(UploadError):
    """Network error during upload."""
    pass


class FileUploader:
    """
    Upload local files to FAL.ai CDN with robust error handling.

    Features:
    - Auto-detection of local paths vs URLs
    - Automatic multipart for large files (>10MB, handled by fal_client)
    - Batch parallel uploads (respecting FAL rate limits)
    - Retry logic with exponential backoff
    - File validation (type, size)
    """

    # Class constants (hardcoded, matching downloader.py pattern)
    MULTIPART_THRESHOLD = 10 * 1024 * 1024   # 10MB - FAL auto-multipart
    MAX_FILE_SIZE = 100 * 1024 * 1024        # 100MB practical limit
    MAX_RETRIES = 3
    RETRY_BACKOFF_BASE = 2
    MAX_WORKERS = 2                           # FAL rate limit: 2 concurrent
    DEFAULT_TIMEOUT = 120

    SUPPORTED_IMAGE_TYPES = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp',
        '.gif': 'image/gif',
        '.bmp': 'image/bmp',
    }

    def __init__(
        self,
        api_key: Optional[str] = None,
        timeout: int = DEFAULT_TIMEOUT,
        max_workers: int = MAX_WORKERS
    ):
        """
        Initialize uploader.

        Args:
            api_key: FAL.ai API key (loads from env if not provided)
            timeout: Upload timeout in seconds
            max_workers: Max parallel uploads (respects FAL rate limit of 2)
        """
        self.api_key = api_key or self._load_api_key()
        self.timeout = timeout
        self.max_workers = min(max_workers, self.MAX_WORKERS)  # Enforce rate limit
        self._fal = None
        self._init_client()

    def _load_api_key(self) -> str:
        """
        Load API key with priority: env var > .env > client global env file (Claude default supported)

        Returns:
            The FAL.ai API key.

        Raises:
            UploadError: If no API key is found.
        """
        # Try to load from dotenv files
        try:
            from dotenv import load_dotenv

            # Load project .env first
            load_dotenv()

            # Load global .env as fallback
            claude_home = Path(os.getenv("PUSHREC_CLAUDE_HOME")).expanduser() if os.getenv("PUSHREC_CLAUDE_HOME") else (Path.home() / ".claude")
            global_env = Path(os.getenv("PUSHREC_CLAUDE_ENV_FILE")).expanduser() if os.getenv("PUSHREC_CLAUDE_ENV_FILE") else (claude_home / ".env")
            if global_env.exists():
                load_dotenv(global_env)
        except ImportError:
            pass  # dotenv not available, rely on env vars

        key = os.getenv('FAL_KEY')
        if not key:
            raise UploadError(
                "FAL_KEY not found. Set via:\n"
                "  1. export FAL_KEY='your-key'\n"
                "  2. Add to .env: FAL_KEY=your-key\n"
                "  3. Add to your client global env file (Claude default: <CLAUDE_ENV_FILE>)"
            )
        return key

    def _init_client(self):
        """Initialize the fal-client library."""
        try:
            import fal_client
            fal_client.api_key = self.api_key
            self._fal = fal_client
        except ImportError:
            raise UploadError(
                "fal-client not installed. Install with:\n"
                "  pip install fal-client\n"
                "  OR use: uv run --script upload.py"
            )

    @staticmethod
    def is_url(path: str) -> bool:
        """
        Check if string is a URL (http/https) vs local path.

        Args:
            path: String to check

        Returns:
            True if path is a URL
        """
        if not path or not isinstance(path, str):
            return False
        return path.strip().startswith(('http://', 'https://'))

    @staticmethod
    def is_local_path(path: str) -> bool:
        """
        Check if string is a valid local file path that exists.

        Args:
            path: String to check

        Returns:
            True if path is a local file that exists
        """
        if not path or not isinstance(path, str):
            return False
        if FileUploader.is_url(path):
            return False
        try:
            expanded = Path(path).expanduser().resolve()
            return expanded.exists() and expanded.is_file()
        except Exception:
            return False

    def _validate_file(self, path: Path) -> None:
        """
        Validate file exists, is readable, and within limits.

        Args:
            path: Path to validate

        Raises:
            FileValidationError: If validation fails
        """
        # Check exists
        if not path.exists():
            raise FileValidationError(f"File not found: {path}")

        # Check is file
        if not path.is_file():
            raise FileValidationError(f"Not a file: {path}")

        # Check readable
        if not os.access(path, os.R_OK):
            raise FileValidationError(f"File not readable: {path}")

        # Check size
        size = path.stat().st_size
        if size == 0:
            raise FileValidationError(f"File is empty: {path}")
        if size > self.MAX_FILE_SIZE:
            max_mb = self.MAX_FILE_SIZE / (1024 * 1024)
            size_mb = size / (1024 * 1024)
            raise FileValidationError(
                f"File too large: {size_mb:.1f}MB (max {max_mb:.0f}MB)"
            )

        # Check type
        ext = path.suffix.lower()
        if ext not in self.SUPPORTED_IMAGE_TYPES:
            supported = ', '.join(sorted(self.SUPPORTED_IMAGE_TYPES.keys()))
            raise FileValidationError(
                f"Unsupported file type: {ext} (supported: {supported})"
            )

    def _get_content_type(self, path: Path) -> str:
        """Get content type for file."""
        ext = path.suffix.lower()
        return self.SUPPORTED_IMAGE_TYPES.get(ext, 'application/octet-stream')

    def _get_upload_method(self, file_size: int) -> str:
        """Determine upload method based on file size."""
        if file_size >= self.MULTIPART_THRESHOLD:
            return "multipart"
        return "standard"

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

    def _do_upload(self, path: Path) -> str:
        """
        Execute the actual upload via fal_client.upload_file().

        Args:
            path: Path to file

        Returns:
            CDN URL

        Raises:
            UploadNetworkError: On upload failure
        """
        try:
            return self._fal.upload_file(str(path))
        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "unauthorized" in error_msg.lower():
                raise UploadError("Authentication failed - check your FAL_KEY")
            elif "429" in error_msg or "rate limit" in error_msg.lower():
                raise UploadNetworkError("Rate limit exceeded")
            else:
                raise UploadNetworkError(f"Upload failed: {error_msg}")

    def _upload_with_retry(self, path: Path) -> str:
        """
        Upload with exponential backoff retry.

        Args:
            path: Path to file

        Returns:
            CDN URL

        Raises:
            UploadError: After all retries exhausted
        """
        last_error = None

        for attempt in range(self.MAX_RETRIES):
            try:
                return self._do_upload(path)

            except UploadNetworkError as e:
                last_error = str(e)
                if attempt < self.MAX_RETRIES - 1:
                    # Rate limit gets longer backoff
                    if "rate limit" in last_error.lower():
                        wait_time = self.RETRY_BACKOFF_BASE ** (attempt + 2)
                    else:
                        wait_time = self.RETRY_BACKOFF_BASE ** attempt
                    sleep(wait_time)
                    continue

            except (FileValidationError, UploadError):
                # Don't retry validation or auth errors
                raise

        raise UploadNetworkError(
            f"Upload failed after {self.MAX_RETRIES} attempts: {last_error}"
        )

    def upload_single(
        self,
        local_path: Union[str, Path],
        silent: bool = False
    ) -> UploadedFile:
        """
        Upload single file to FAL.ai CDN.

        Args:
            local_path: Path to local file
            silent: Suppress progress output

        Returns:
            UploadedFile with result
        """
        # Resolve path
        if isinstance(local_path, str):
            path = Path(local_path).expanduser().resolve()
        else:
            path = local_path.expanduser().resolve()

        # Validate
        try:
            self._validate_file(path)
        except FileValidationError as e:
            return UploadedFile(
                local_path=path,
                success=False,
                error=str(e)
            )

        # Get file info
        size_bytes = path.stat().st_size
        content_type = self._get_content_type(path)
        upload_method = self._get_upload_method(size_bytes)
        width, height = self._get_image_dimensions(path)

        # Upload
        try:
            cdn_url = self._upload_with_retry(path)

            return UploadedFile(
                local_path=path,
                cdn_url=cdn_url,
                success=True,
                size_bytes=size_bytes,
                width=width,
                height=height,
                content_type=content_type,
                upload_method=upload_method
            )

        except Exception as e:
            return UploadedFile(
                local_path=path,
                success=False,
                error=str(e),
                size_bytes=size_bytes,
                content_type=content_type
            )

    def upload_batch(
        self,
        paths: List[Union[str, Path]],
        silent: bool = False
    ) -> List[UploadedFile]:
        """
        Upload multiple files in parallel (respecting rate limits).

        Args:
            paths: List of local file paths
            silent: Suppress progress output

        Returns:
            List of UploadedFile results (in original order)
        """
        if not paths:
            return []

        # For single file, upload directly (no thread overhead)
        if len(paths) == 1:
            if not silent:
                print(f"  Uploading file 1/1...", file=sys.stderr)
            result = self.upload_single(paths[0], silent=True)
            if not silent:
                if result.success:
                    print(f"    Uploaded: {result.local_path.name}", file=sys.stderr)
                else:
                    print(f"    Failed: {result.error}", file=sys.stderr)
            return [result]

        # Parallel upload for multiple files
        results = [None] * len(paths)
        if not silent:
            print(f"  Uploading {len(paths)} files...", file=sys.stderr)

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all uploads
            future_to_index = {
                executor.submit(self.upload_single, path, silent=True): i
                for i, path in enumerate(paths)
            }

            # Collect results as they complete
            for future in as_completed(future_to_index):
                i = future_to_index[future]
                try:
                    result = future.result()
                    results[i] = result
                    if not silent:
                        if result.success:
                            print(
                                f"    [{i + 1}/{len(paths)}] Uploaded: {result.local_path.name}",
                                file=sys.stderr
                            )
                        else:
                            print(
                                f"    [{i + 1}/{len(paths)}] Failed: {result.error}",
                                file=sys.stderr
                            )
                except Exception as e:
                    # Resolve the path for error reporting
                    path = paths[i]
                    if isinstance(path, str):
                        path = Path(path).expanduser().resolve()
                    results[i] = UploadedFile(
                        local_path=path,
                        success=False,
                        error=f"Thread error: {e}"
                    )
                    if not silent:
                        print(
                            f"    [{i + 1}/{len(paths)}] Failed: {e}",
                            file=sys.stderr
                        )

        return results

    def resolve_inputs(
        self,
        inputs: List[str],
        silent: bool = False
    ) -> Tuple[List[str], List[UploadedFile]]:
        """
        Process mixed list of URLs and local paths.

        URLs are passed through unchanged.
        Local paths are uploaded to CDN.

        Args:
            inputs: Mix of URLs and local file paths
            silent: Suppress progress output

        Returns:
            Tuple of (resolved_urls, upload_results)
            - resolved_urls: All inputs as CDN URLs (in order)
            - upload_results: UploadedFile for each local file uploaded
        """
        resolved_urls = []
        upload_results = []
        paths_to_upload = []
        path_indices = []

        # First pass: separate URLs from local paths
        for i, input_path in enumerate(inputs):
            if not input_path:
                continue

            input_path = input_path.strip()

            # Already a URL - pass through
            if self.is_url(input_path):
                resolved_urls.append((i, input_path, None))
                continue

            # Local path - queue for upload
            paths_to_upload.append(input_path)
            path_indices.append(i)

        # Batch upload local files
        if paths_to_upload:
            if not silent:
                print(f"Uploading {len(paths_to_upload)} local file(s)...", file=sys.stderr)

            results = self.upload_batch(paths_to_upload, silent=silent)
            upload_results = results

            # Add results to resolved_urls with original indices
            for idx, result in zip(path_indices, results):
                if result.success:
                    resolved_urls.append((idx, result.cdn_url, result))
                else:
                    # Keep track of failed uploads but don't add to resolved
                    resolved_urls.append((idx, None, result))

        # Sort by original index and extract URLs
        resolved_urls.sort(key=lambda x: x[0])
        final_urls = [url for _, url, _ in resolved_urls if url is not None]

        return final_urls, upload_results
