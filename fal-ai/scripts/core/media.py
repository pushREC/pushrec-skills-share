#!/usr/bin/env python3
"""
Media Download Utilities (Video/Audio)

Handles downloading video and audio files from FAL.ai URLs with:
- Streaming downloads (memory efficient for large files)
- Retry logic with exponential backoff
- Filename sanitization
- Progress reporting
- Format detection

Usage:
    downloader = MediaDownloader(output_dir="./videos")
    result = downloader.download_video(
        url="https://...",
        prompt="A dragon flying",
        prefix="my_project"
    )
"""

import os
import re
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple, List
from dataclasses import dataclass
from time import sleep
from urllib.parse import urlparse

# Optional imports handled gracefully
try:
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


@dataclass
class DownloadedMedia:
    """Result of a media download (video or audio)."""
    url: str
    local_path: Optional[Path] = None
    success: bool = False
    error: Optional[str] = None
    size_bytes: int = 0
    duration: Optional[float] = None
    media_type: str = "video"  # "video" or "audio"
    format: Optional[str] = None  # mp4, webm, mp3, etc.

    def __str__(self) -> str:
        if self.success:
            size_mb = self.size_bytes / (1024 * 1024)
            duration_str = f"{self.duration:.1f}s" if self.duration else "?"
            return f"{self.local_path} ({self.format}, {duration_str}, {size_mb:.1f} MB)"
        return f"FAILED: {self.error}"


class MediaDownloadError(Exception):
    """Error during media download."""
    pass


class MediaDownloader:
    """
    Download video and audio files from URLs with robust error handling.

    Features:
    - Streaming downloads for memory efficiency (important for large video files)
    - Exponential backoff retry logic
    - Automatic filename generation
    - Path sanitization
    - Progress callback support
    """

    DEFAULT_TIMEOUT = 300  # 5 minutes for video files
    MAX_RETRIES = 3
    CHUNK_SIZE = 65536  # 64KB chunks for video
    VALID_VIDEO_EXTENSIONS = ('mp4', 'webm', 'mov', 'avi', 'mkv')
    VALID_AUDIO_EXTENSIONS = ('mp3', 'wav', 'aac', 'm4a', 'ogg', 'flac')
    DEFAULT_VIDEO_EXTENSION = 'mp4'
    DEFAULT_AUDIO_EXTENSION = 'mp3'
    MAX_WORKERS = 4  # Parallel download threads

    def __init__(
        self,
        output_dir: str = ".",
        timeout: int = DEFAULT_TIMEOUT,
        max_workers: int = MAX_WORKERS
    ):
        """
        Initialize media downloader.

        Args:
            output_dir: Directory to save downloaded files
            timeout: Request timeout in seconds
            max_workers: Max parallel downloads
        """
        self.output_dir = Path(output_dir).expanduser().resolve()
        self.timeout = timeout
        self.max_workers = max_workers
        self._session = None

        if not HAS_REQUESTS:
            raise MediaDownloadError(
                "requests library not installed. Install with:\n"
                "  pip install requests"
            )

    def _get_session(self) -> "requests.Session":
        """Get or create requests session with retry handling."""
        if self._session is None:
            self._session = requests.Session()

            # Configure retry strategy
            retry_strategy = Retry(
                total=self.MAX_RETRIES,
                backoff_factor=1,
                status_forcelist=[429, 500, 502, 503, 504],
                allowed_methods=["HEAD", "GET"]
            )

            adapter = HTTPAdapter(
                max_retries=retry_strategy,
                pool_connections=10,
                pool_maxsize=10
            )
            self._session.mount("https://", adapter)
            self._session.mount("http://", adapter)

            # Set headers
            self._session.headers.update({
                'User-Agent': 'FAL-Skill/2.0 (media-downloader)'
            })

        return self._session

    def _sanitize_filename(self, text: str, max_length: int = 50) -> str:
        """Remove invalid characters from filename."""
        # Remove invalid characters
        sanitized = re.sub(r'[<>:"/\\|?*\x00-\x1f\x7f]', '', text)
        # Replace spaces with underscores
        sanitized = re.sub(r'\s+', '_', sanitized)
        # Remove leading/trailing underscores
        sanitized = sanitized.strip('_')
        # Truncate
        if len(sanitized) > max_length:
            sanitized = sanitized[:max_length]
        return sanitized or "media"

    def _get_extension(self, url: str, content_type: Optional[str] = None, media_type: str = "video") -> str:
        """Determine file extension from URL or content-type."""
        # Try to get from URL path
        parsed = urlparse(url)
        path = parsed.path.lower()

        valid_extensions = self.VALID_VIDEO_EXTENSIONS if media_type == "video" else self.VALID_AUDIO_EXTENSIONS
        default_extension = self.DEFAULT_VIDEO_EXTENSION if media_type == "video" else self.DEFAULT_AUDIO_EXTENSION

        for ext in valid_extensions:
            if path.endswith(f'.{ext}'):
                return ext

        # Try content-type
        if content_type:
            content_type = content_type.lower()
            if 'mp4' in content_type or 'mpeg4' in content_type:
                return 'mp4'
            elif 'webm' in content_type:
                return 'webm'
            elif 'quicktime' in content_type:
                return 'mov'
            elif 'mp3' in content_type or 'mpeg' in content_type:
                return 'mp3'
            elif 'wav' in content_type:
                return 'wav'
            elif 'aac' in content_type:
                return 'aac'

        return default_extension

    def _generate_filename(
        self,
        prompt: str,
        index: int,
        extension: str,
        prefix: Optional[str] = None,
        media_type: str = "video"
    ) -> str:
        """Generate a timestamped filename."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        sanitized_prompt = self._sanitize_filename(prompt, max_length=30)
        type_prefix = media_type

        if prefix:
            sanitized_prefix = self._sanitize_filename(prefix, max_length=20)
            return f"{sanitized_prefix}_{type_prefix}_{timestamp}_{sanitized_prompt}_{index}.{extension}"
        return f"{type_prefix}_{timestamp}_{sanitized_prompt}_{index}.{extension}"

    def download_video(
        self,
        url: str,
        prompt: str = "",
        prefix: Optional[str] = None,
        filename: Optional[str] = None,
        on_progress: Optional[callable] = None,
        silent: bool = False
    ) -> DownloadedMedia:
        """
        Download a video file.

        Args:
            url: Video URL to download
            prompt: Original prompt (used in filename)
            prefix: Optional filename prefix
            filename: Optional explicit filename (overrides generation)
            on_progress: Callback(bytes_downloaded, total_bytes) for progress
            silent: Suppress progress messages

        Returns:
            DownloadedMedia with success status and local path
        """
        return self._download_media(
            url=url,
            prompt=prompt,
            prefix=prefix,
            filename=filename,
            media_type="video",
            on_progress=on_progress,
            silent=silent
        )

    def download_audio(
        self,
        url: str,
        prompt: str = "",
        prefix: Optional[str] = None,
        filename: Optional[str] = None,
        on_progress: Optional[callable] = None,
        silent: bool = False
    ) -> DownloadedMedia:
        """
        Download an audio file.

        Args:
            url: Audio URL to download
            prompt: Original prompt (used in filename)
            prefix: Optional filename prefix
            filename: Optional explicit filename
            on_progress: Callback(bytes_downloaded, total_bytes) for progress
            silent: Suppress progress messages

        Returns:
            DownloadedMedia with success status and local path
        """
        return self._download_media(
            url=url,
            prompt=prompt,
            prefix=prefix,
            filename=filename,
            media_type="audio",
            on_progress=on_progress,
            silent=silent
        )

    def _download_media(
        self,
        url: str,
        prompt: str = "",
        prefix: Optional[str] = None,
        filename: Optional[str] = None,
        media_type: str = "video",
        on_progress: Optional[callable] = None,
        silent: bool = False
    ) -> DownloadedMedia:
        """
        Internal method to download media file.

        Args:
            url: Media URL
            prompt: Original prompt
            prefix: Filename prefix
            filename: Explicit filename
            media_type: "video" or "audio"
            on_progress: Progress callback
            silent: Suppress messages

        Returns:
            DownloadedMedia result
        """
        session = self._get_session()

        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

        for attempt in range(self.MAX_RETRIES):
            try:
                # Stream the download
                response = session.get(url, stream=True, timeout=self.timeout)
                response.raise_for_status()

                # Get content info
                content_type = response.headers.get('content-type', '')
                total_size = int(response.headers.get('content-length', 0))

                # Determine extension
                extension = self._get_extension(url, content_type, media_type)

                # Generate filename
                if filename:
                    final_filename = filename
                else:
                    final_filename = self._generate_filename(
                        prompt=prompt or media_type,
                        index=1,
                        extension=extension,
                        prefix=prefix,
                        media_type=media_type
                    )

                output_path = self.output_dir / final_filename

                # Download with progress
                downloaded = 0
                with open(output_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=self.CHUNK_SIZE):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)

                            if on_progress and total_size > 0:
                                on_progress(downloaded, total_size)

                            if not silent and total_size > 0:
                                pct = (downloaded / total_size) * 100
                                if downloaded % (self.CHUNK_SIZE * 16) == 0:  # Every ~1MB
                                    print(f"\r  Downloading: {pct:.0f}%", end="", flush=True)

                if not silent:
                    print()  # New line after progress

                # Verify file
                file_size = output_path.stat().st_size
                if file_size == 0:
                    output_path.unlink()
                    raise MediaDownloadError("Downloaded file is empty")

                return DownloadedMedia(
                    url=url,
                    local_path=output_path,
                    success=True,
                    size_bytes=file_size,
                    media_type=media_type,
                    format=extension
                )

            except requests.Timeout:
                if attempt < self.MAX_RETRIES - 1:
                    wait_time = 2 ** attempt
                    if not silent:
                        print(f"  Timeout, retrying in {wait_time}s...")
                    sleep(wait_time)
                else:
                    return DownloadedMedia(
                        url=url,
                        success=False,
                        error=f"Download timed out after {self.timeout}s",
                        media_type=media_type
                    )

            except requests.HTTPError as e:
                # Don't retry 4xx errors (client errors)
                if e.response is not None and 400 <= e.response.status_code < 500:
                    return DownloadedMedia(
                        url=url,
                        success=False,
                        error=f"HTTP {e.response.status_code}: {str(e)}",
                        media_type=media_type
                    )
                # Retry server errors
                if attempt < self.MAX_RETRIES - 1:
                    wait_time = 2 ** attempt
                    if not silent:
                        print(f"  Server error, retrying in {wait_time}s...")
                    sleep(wait_time)
                else:
                    return DownloadedMedia(
                        url=url,
                        success=False,
                        error=str(e),
                        media_type=media_type
                    )

            except Exception as e:
                if attempt < self.MAX_RETRIES - 1:
                    wait_time = 2 ** attempt
                    if not silent:
                        print(f"  Error: {e}, retrying in {wait_time}s...")
                    sleep(wait_time)
                else:
                    return DownloadedMedia(
                        url=url,
                        success=False,
                        error=str(e),
                        media_type=media_type
                    )

        return DownloadedMedia(
            url=url,
            success=False,
            error="Max retries exceeded",
            media_type=media_type
        )

    def download_from_result(
        self,
        result: dict,
        prompt: str = "",
        prefix: Optional[str] = None,
        silent: bool = False
    ) -> Tuple[Optional[DownloadedMedia], Optional[DownloadedMedia]]:
        """
        Download video and/or audio from a FAL.ai result.

        Args:
            result: FAL.ai API result dict
            prompt: Original prompt
            prefix: Filename prefix
            silent: Suppress messages

        Returns:
            Tuple of (video_result, audio_result) - either may be None
        """
        video_result = None
        audio_result = None

        # Extract video URL
        video_url = None
        if isinstance(result.get('video'), dict):
            video_url = result['video'].get('url')
        else:
            video_url = result.get('video_url') or result.get('video')

        # Extract audio URL
        audio_url = None
        if isinstance(result.get('audio'), dict):
            audio_url = result['audio'].get('url')
        else:
            audio_url = result.get('audio_url') or result.get('audio')

        # Download video
        if video_url:
            if not silent:
                print(f"  Downloading video...")
            video_result = self.download_video(
                url=video_url,
                prompt=prompt,
                prefix=prefix,
                silent=silent
            )

        # Download audio
        if audio_url:
            if not silent:
                print(f"  Downloading audio...")
            audio_result = self.download_audio(
                url=audio_url,
                prompt=prompt,
                prefix=prefix,
                silent=silent
            )

        return video_result, audio_result


# CLI for testing
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Download media from URL")
    parser.add_argument("url", help="Media URL to download")
    parser.add_argument("-o", "--output", default=".", help="Output directory")
    parser.add_argument("-t", "--type", choices=["video", "audio"], default="video")
    parser.add_argument("-p", "--prompt", default="", help="Prompt for filename")
    parser.add_argument("--prefix", help="Filename prefix")

    args = parser.parse_args()

    downloader = MediaDownloader(output_dir=args.output)

    if args.type == "video":
        result = downloader.download_video(args.url, args.prompt, args.prefix)
    else:
        result = downloader.download_audio(args.url, args.prompt, args.prefix)

    if result.success:
        print(f"Downloaded: {result}")
    else:
        print(f"Failed: {result.error}")
        sys.exit(1)
