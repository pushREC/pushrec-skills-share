#!/usr/bin/env python3
"""
FAL.ai API Client Wrapper

Reusable client for all FAL.ai endpoints.
Handles authentication, request building, and response parsing.
Now with multi-model support via the model registry.

Usage:
    client = FalClient()

    # Using model registry (recommended)
    result = client.generate_image("flux-schnell", {"prompt": "A sunset"})
    result = client.generate_video("veo3", {"prompt": "A flying dragon"})

    # Legacy endpoint mode (still supported)
    result = client.generate(
        endpoint="fal-ai/bytedance/seedream/v4.5/text-to-image",
        input_data={"prompt": "..."},
        mode=ExecutionMode.SYNC
    )
"""

import os
import sys
from pathlib import Path
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass, field
from enum import Enum

# Import registry for model lookup
try:
    from .registry import ModelRegistry, ModelConfig, MediaType
    REGISTRY_AVAILABLE = True
except ImportError:
    REGISTRY_AVAILABLE = False


class ExecutionMode(Enum):
    """Execution mode for FAL.ai requests."""
    SYNC = "subscribe"      # Blocking until completion
    ASYNC = "queue"         # Returns job ID immediately


@dataclass
class GenerationResult:
    """Standardized result for image generation endpoints."""
    success: bool
    job_id: Optional[str] = None
    status: str = "unknown"
    images: List[Dict[str, Any]] = field(default_factory=list)
    seed: Optional[int] = None
    error: Optional[str] = None
    logs: List[str] = field(default_factory=list)
    model: Optional[str] = None  # Model ID used for generation


@dataclass
class VideoResult:
    """Standardized result for video generation endpoints."""
    success: bool
    job_id: Optional[str] = None
    status: str = "unknown"
    video_url: Optional[str] = None
    audio_url: Optional[str] = None
    duration: Optional[float] = None
    fps: Optional[int] = None
    error: Optional[str] = None
    logs: List[str] = field(default_factory=list)
    model: Optional[str] = None  # Model ID used for generation
    video: Optional[Dict[str, Any]] = None  # Raw video response dict
    audio: Optional[Dict[str, Any]] = None  # Raw audio response dict


class FalClientError(Exception):
    """Base exception for FAL.ai client errors."""
    pass


class FalAuthError(FalClientError):
    """Authentication error - invalid or missing API key."""
    pass


class FalAPIError(FalClientError):
    """API error from FAL.ai service."""
    pass


class FalClient:
    """
    FAL.ai API client with support for multiple endpoints.

    Attributes:
        ENDPOINTS: Registry of known FAL.ai endpoints
        api_key: The FAL.ai API key
    """

    ENDPOINTS = {
        "seedream_t2i": "fal-ai/bytedance/seedream/v4.5/text-to-image",
        "seedream_edit": "fal-ai/bytedance/seedream/v4.5/edit",
        # Future endpoints can be added here:
        # "flux_pro": "fal-ai/flux-pro",
        # "flux_dev": "fal-ai/flux/dev",
        # "flux_schnell": "fal-ai/flux/schnell",
        # "sdxl": "fal-ai/fast-sdxl",
    }

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize FAL.ai client.

        Args:
            api_key: FAL.ai API key. If not provided, will be loaded from environment.

        Raises:
            FalAuthError: If no API key is found.
        """
        self.api_key = api_key or self._load_api_key()
        self._fal = None
        self._init_client()

    def _load_api_key(self) -> str:
        """
        Load API key with priority: env var > .env > client global env file (Claude default supported)

        Returns:
            The FAL.ai API key.

        Raises:
            FalAuthError: If no API key is found.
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
            raise FalAuthError(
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
            raise FalClientError(
                "fal-client not installed. Install with:\n"
                "  pip install fal-client\n"
                "  OR use: uv run --script generate.py"
            )

    def generate(
        self,
        endpoint: str,
        input_data: Dict[str, Any],
        mode: ExecutionMode = ExecutionMode.SYNC,
        timeout: int = 300
    ) -> GenerationResult:
        """
        Execute generation request.

        Args:
            endpoint: FAL.ai endpoint identifier (e.g., "fal-ai/bytedance/seedream/v4.5/text-to-image")
            input_data: Request parameters (prompt, image_size, etc.)
            mode: SYNC (blocking) or ASYNC (returns job ID)
            timeout: Max wait time for sync mode (seconds)

        Returns:
            GenerationResult with images or job_id
        """
        try:
            if mode == ExecutionMode.ASYNC:
                return self._submit_async(endpoint, input_data)
            else:
                return self._subscribe_sync(endpoint, input_data)
        except Exception as e:
            error_msg = str(e)
            
            # Check for common error types
            if "401" in error_msg or "unauthorized" in error_msg.lower():
                return GenerationResult(
                    success=False,
                    error="Authentication failed - check your FAL_KEY"
                )
            elif "429" in error_msg or "rate limit" in error_msg.lower():
                return GenerationResult(
                    success=False,
                    error="Rate limit exceeded - please wait and try again"
                )
            elif "timeout" in error_msg.lower():
                return GenerationResult(
                    success=False,
                    error=f"Request timed out after {timeout}s"
                )
            else:
                return GenerationResult(
                    success=False,
                    error=error_msg
                )

    def _subscribe_sync(self, endpoint: str, input_data: Dict) -> GenerationResult:
        """
        Blocking execution - waits for completion.

        Uses fal.subscribe() which polls until the job completes.
        """
        logs = []

        def on_queue_update(update):
            """Capture logs during processing."""
            if hasattr(update, 'status') and update.status == "IN_PROGRESS":
                if hasattr(update, 'logs') and update.logs:
                    for log in update.logs:
                        if hasattr(log, 'message'):
                            logs.append(log.message)

        result = self._fal.subscribe(
            endpoint,
            arguments=input_data,
            with_logs=True,
            on_queue_update=on_queue_update
        )

        # Extract images and seed from result
        images = result.get('images', [])
        seed = result.get('seed')

        return GenerationResult(
            success=True,
            status="completed",
            images=images,
            seed=seed,
            logs=logs
        )

    def _submit_async(self, endpoint: str, input_data: Dict) -> GenerationResult:
        """
        Non-blocking - returns job ID immediately.

        Use check_status() to poll for completion.
        """
        handler = self._fal.submit(endpoint, arguments=input_data)

        return GenerationResult(
            success=True,
            job_id=handler.request_id,
            status="queued"
        )

    def check_status(self, endpoint: str, job_id: str) -> GenerationResult:
        """
        Check status of async job.

        Args:
            endpoint: The endpoint the job was submitted to
            job_id: The job/request ID from submit

        Returns:
            GenerationResult with current status and images if completed
        """
        try:
            status = self._fal.status(endpoint, job_id, with_logs=True)

            # fal_client returns typed objects: Completed, InProgress, Queued
            # Check using isinstance rather than status.status
            if isinstance(status, self._fal.Completed):
                result = self._fal.result(endpoint, job_id)
                return GenerationResult(
                    success=True,
                    job_id=job_id,
                    status="completed",
                    images=result.get('images', []),
                    seed=result.get('seed')
                )
            elif isinstance(status, self._fal.InProgress):
                return GenerationResult(
                    success=True,
                    job_id=job_id,
                    status="in_progress"
                )
            elif isinstance(status, self._fal.Queued):
                return GenerationResult(
                    success=True,
                    job_id=job_id,
                    status="queued"
                )
            else:
                # Unknown status type - extract what we can
                status_name = type(status).__name__.lower()
                return GenerationResult(
                    success=True,
                    job_id=job_id,
                    status=status_name
                )
        except Exception as e:
            return GenerationResult(
                success=False,
                job_id=job_id,
                error=str(e)
            )

    def cancel_job(self, endpoint: str, job_id: str) -> bool:
        """
        Cancel a running async job.

        Args:
            endpoint: The endpoint the job was submitted to
            job_id: The job/request ID to cancel

        Returns:
            True if cancelled successfully, False otherwise
        """
        try:
            self._fal.cancel(endpoint, job_id)
            return True
        except Exception:
            return False

    @classmethod
    def get_endpoint(cls, name: str) -> Optional[str]:
        """
        Get endpoint URL by short name.

        Args:
            name: Short name like "seedream_t2i" or "seedream_edit"

        Returns:
            Full endpoint string or None if not found
        """
        return cls.ENDPOINTS.get(name)

    def test_connection(self) -> bool:
        """
        Test API connection with a minimal request.

        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Just check if we can initialize without error
            # A real test would require API credits
            return self._fal is not None
        except Exception:
            return False

    # =========================================================================
    # Registry-based methods (recommended for new code)
    # =========================================================================

    def generate_image(
        self,
        model: str,
        params: Dict[str, Any],
        mode: ExecutionMode = ExecutionMode.SYNC,
    ) -> GenerationResult:
        """
        Generate images using a model from the registry.

        Args:
            model: Model ID or alias (e.g., "flux", "flux-schnell", "best")
            params: Generation parameters (prompt, size, etc.)
            mode: SYNC (blocking) or ASYNC (returns job ID)

        Returns:
            GenerationResult with images or job_id

        Examples:
            result = client.generate_image("flux", {"prompt": "A sunset"})
            result = client.generate_image("best", {"prompt": "4K landscape"})
        """
        if not REGISTRY_AVAILABLE:
            return GenerationResult(
                success=False,
                error="Model registry not available. Use generate() with explicit endpoint."
            )

        registry = ModelRegistry()
        config = registry.resolve(model)

        if not config:
            return GenerationResult(
                success=False,
                error=f"Unknown model: {model}. Use --list-models to see available models."
            )

        if not config.is_image_model:
            return GenerationResult(
                success=False,
                error=f"'{model}' is a video model. Use generate_video() instead."
            )

        # Validate parameters
        errors = registry.validate_params(model, params)
        if errors:
            return GenerationResult(
                success=False,
                error=f"Invalid parameters: {'; '.join(errors)}"
            )

        # Build input payload
        input_data = registry.build_input(model, params)

        # Execute using endpoint from registry
        result = self.generate(config.endpoint, input_data, mode)

        # Add model info to result
        result.model = config.id
        return result

    def generate_video(
        self,
        model: str,
        params: Dict[str, Any],
        mode: ExecutionMode = ExecutionMode.ASYNC,  # Default to async for video
    ) -> VideoResult:
        """
        Generate videos using a model from the registry.

        Args:
            model: Model ID or alias (e.g., "veo3", "kling", "video")
            params: Generation parameters (prompt, duration, etc.)
            mode: SYNC (blocking) or ASYNC (returns job ID) - defaults to ASYNC

        Returns:
            VideoResult with video_url or job_id

        Examples:
            result = client.generate_video("veo3", {"prompt": "A dragon flying"})
            result = client.generate_video("kling", {"prompt": "Cat walking", "duration": "5"})
        """
        if not REGISTRY_AVAILABLE:
            return VideoResult(
                success=False,
                error="Model registry not available. Use generate() with explicit endpoint."
            )

        registry = ModelRegistry()
        config = registry.resolve(model)

        if not config:
            return VideoResult(
                success=False,
                error=f"Unknown model: {model}. Use --list-models to see available models."
            )

        if not config.is_video_model:
            return VideoResult(
                success=False,
                error=f"'{model}' is an image model. Use generate_image() instead."
            )

        # Validate parameters
        errors = registry.validate_params(model, params)
        if errors:
            return VideoResult(
                success=False,
                error=f"Invalid parameters: {'; '.join(errors)}"
            )

        # Build input payload
        input_data = registry.build_input(model, params)

        # Execute request
        try:
            if mode == ExecutionMode.ASYNC:
                handler = self._fal.submit(config.endpoint, arguments=input_data)
                return VideoResult(
                    success=True,
                    job_id=handler.request_id,
                    status="queued",
                    model=config.id
                )
            else:
                # Sync mode for video
                logs = []

                def on_queue_update(update):
                    if hasattr(update, 'status') and update.status == "IN_PROGRESS":
                        if hasattr(update, 'logs') and update.logs:
                            for log in update.logs:
                                if hasattr(log, 'message'):
                                    logs.append(log.message)

                result = self._fal.subscribe(
                    config.endpoint,
                    arguments=input_data,
                    with_logs=True,
                    on_queue_update=on_queue_update
                )

                # Extract video-specific fields
                video_url = result.get('video', {}).get('url') if isinstance(result.get('video'), dict) else result.get('video_url')
                audio_url = result.get('audio', {}).get('url') if isinstance(result.get('audio'), dict) else result.get('audio_url')

                return VideoResult(
                    success=True,
                    status="completed",
                    video_url=video_url,
                    audio_url=audio_url,
                    duration=result.get('duration'),
                    fps=result.get('fps'),
                    logs=logs,
                    model=config.id
                )

        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "unauthorized" in error_msg.lower():
                return VideoResult(success=False, error="Authentication failed - check your FAL_KEY", model=config.id)
            elif "429" in error_msg or "rate limit" in error_msg.lower():
                return VideoResult(success=False, error="Rate limit exceeded - please wait and try again", model=config.id)
            else:
                return VideoResult(success=False, error=error_msg, model=config.id)

    def check_video_status(self, model: str, job_id: str) -> VideoResult:
        """
        Check status of async video job.

        Args:
            model: Model ID or alias
            job_id: The job/request ID from submit

        Returns:
            VideoResult with current status and video_url if completed
        """
        if not REGISTRY_AVAILABLE:
            return VideoResult(
                success=False,
                error="Model registry not available."
            )

        registry = ModelRegistry()
        config = registry.resolve(model)

        if not config:
            return VideoResult(
                success=False,
                error=f"Unknown model: {model}"
            )

        try:
            status = self._fal.status(config.endpoint, job_id, with_logs=True)

            if isinstance(status, self._fal.Completed):
                result = self._fal.result(config.endpoint, job_id)
                video_url = result.get('video', {}).get('url') if isinstance(result.get('video'), dict) else result.get('video_url')
                audio_url = result.get('audio', {}).get('url') if isinstance(result.get('audio'), dict) else result.get('audio_url')

                return VideoResult(
                    success=True,
                    job_id=job_id,
                    status="completed",
                    video_url=video_url,
                    audio_url=audio_url,
                    duration=result.get('duration'),
                    fps=result.get('fps'),
                    model=config.id
                )
            elif isinstance(status, self._fal.InProgress):
                return VideoResult(success=True, job_id=job_id, status="in_progress", model=config.id)
            elif isinstance(status, self._fal.Queued):
                return VideoResult(success=True, job_id=job_id, status="queued", model=config.id)
            else:
                status_name = type(status).__name__.lower()
                return VideoResult(success=True, job_id=job_id, status=status_name, model=config.id)

        except Exception as e:
            return VideoResult(success=False, job_id=job_id, error=str(e), model=config.id)

    def list_models(self, media_type: str = None) -> List[Dict[str, Any]]:
        """
        List available models.

        Args:
            media_type: Optional filter - "image" or "video"

        Returns:
            List of model info dictionaries
        """
        if not REGISTRY_AVAILABLE:
            return []

        registry = ModelRegistry()
        mt = None
        if media_type == "image":
            mt = MediaType.IMAGE
        elif media_type == "video":
            mt = MediaType.VIDEO

        models = registry.list_models(mt)
        return [
            {
                "id": m.id,
                "name": m.name,
                "provider": m.provider,
                "category": m.category,
                "speed_tier": m.speed_tier,
                "quality_tier": m.quality_tier,
                "price": m.price_per_unit,
                "unit": m.pricing_unit,
                "endpoint": m.endpoint
            }
            for m in models
        ]

    def resolve_model(self, model_or_alias: str) -> Optional[str]:
        """
        Resolve a model alias to its full endpoint.

        Args:
            model_or_alias: Model ID or alias

        Returns:
            Full endpoint string or None
        """
        if not REGISTRY_AVAILABLE:
            # Fallback to legacy ENDPOINTS
            return self.ENDPOINTS.get(model_or_alias)

        registry = ModelRegistry()
        config = registry.resolve(model_or_alias)
        return config.endpoint if config else None
