#!/usr/bin/env python3
"""
Model Registry for FAL.ai Skill

Loads model definitions from JSON and provides lookup, validation,
and model selection utilities.

Usage:
    from core.registry import ModelRegistry, MediaType

    registry = ModelRegistry()
    model = registry.resolve("flux")  # Resolves alias to flux-schnell
    endpoint = model.endpoint

    # List all image models
    image_models = registry.list_models(MediaType.IMAGE)

    # Validate parameters
    errors = registry.validate_params("flux-schnell", {"prompt": "test"})
"""

import json
from pathlib import Path
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass, field
from enum import Enum


# Path to registry JSON files
REGISTRY_DIR = Path(__file__).parent.parent.parent / "resources" / "registry"


class MediaType(Enum):
    """Output media type for models."""
    IMAGE = "image"
    VIDEO = "video"


class SpeedTier(Enum):
    """Model speed classification."""
    REALTIME = "realtime"    # < 2 seconds
    FAST = "fast"            # 2-5 seconds
    STANDARD = "standard"    # 5-30 seconds
    PREMIUM = "premium"      # 30+ seconds


class QualityTier(Enum):
    """Model quality classification."""
    DRAFT = "draft"
    STANDARD = "standard"
    HIGH = "high"
    ULTRA = "ultra"


@dataclass
class ModelConfig:
    """
    Parsed configuration for a FAL.ai model.

    All fields are populated from the JSON registry.
    """
    id: str
    name: str
    endpoint: str
    provider: str
    category: str  # "image" or "video"
    version: str = "1.0"
    speed_tier: str = "standard"
    quality_tier: str = "standard"
    capabilities: Dict[str, bool] = field(default_factory=dict)
    parameters: Dict[str, Any] = field(default_factory=dict)
    pricing: Dict[str, Any] = field(default_factory=dict)
    output: Dict[str, Any] = field(default_factory=dict)
    generation_time: str = ""
    notes: Optional[str] = None

    @property
    def media_type(self) -> MediaType:
        """Get the media type for this model."""
        return MediaType.VIDEO if self.category == "video" else MediaType.IMAGE

    @property
    def is_image_model(self) -> bool:
        """Check if this is an image generation model."""
        return self.category == "image"

    @property
    def is_video_model(self) -> bool:
        """Check if this is a video generation model."""
        return self.category == "video"

    @property
    def supports_text_to_image(self) -> bool:
        return self.capabilities.get("text_to_image", False)

    @property
    def supports_text_to_video(self) -> bool:
        return self.capabilities.get("text_to_video", False)

    @property
    def supports_image_to_video(self) -> bool:
        return self.capabilities.get("image_to_video", False)

    @property
    def supports_video_to_video(self) -> bool:
        return self.capabilities.get("video_to_video", False)

    @property
    def supports_audio(self) -> bool:
        return self.capabilities.get("audio_generation", False)

    @property
    def price_per_unit(self) -> float:
        """Get the base price per unit."""
        return self.pricing.get("price_usd", 0.0)

    @property
    def pricing_unit(self) -> str:
        """Get the pricing unit (image, megapixel, second, video)."""
        return self.pricing.get("unit", "image")

    def get_required_params(self) -> List[str]:
        """Get list of required parameters."""
        return self.parameters.get("required", [])

    def get_optional_params(self) -> Dict[str, Any]:
        """Get dictionary of optional parameters with their schemas."""
        return self.parameters.get("optional", {})

    def get_param_default(self, param_name: str) -> Any:
        """Get the default value for a parameter."""
        optional = self.get_optional_params()
        if param_name in optional:
            return optional[param_name].get("default")
        return None

    def get_param_enum_values(self, param_name: str) -> Optional[List[str]]:
        """Get allowed enum values for a parameter."""
        optional = self.get_optional_params()
        if param_name in optional:
            return optional[param_name].get("enum_values")
        return None


class ModelRegistry:
    """
    Central registry for all FAL.ai models.

    Singleton pattern - loads model definitions from JSON at first instantiation.
    Provides model lookup, alias resolution, and parameter validation.

    Usage:
        registry = ModelRegistry()

        # Resolve model by ID or alias
        model = registry.resolve("flux")  # -> ModelConfig for flux-schnell

        # Get endpoint
        endpoint = registry.get_endpoint("best")  # -> "fal-ai/flux-pro/v1.1-ultra"

        # List models
        images = registry.list_models(MediaType.IMAGE)
        videos = registry.list_models(MediaType.VIDEO)

        # Validate parameters
        errors = registry.validate_params("veo3", {"prompt": "test", "duration": "5"})
    """

    _instance = None
    _models: Dict[str, ModelConfig] = {}
    _aliases: Dict[str, str] = {}
    _category_defaults: Dict[str, str] = {}
    _recommendations: Dict[str, str] = {}
    _capability_aliases: Dict[str, List[str]] = {}

    def __new__(cls):
        """Singleton pattern - only one registry instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_registry()
        return cls._instance

    def _load_registry(self):
        """Load all model definitions from JSON files."""
        # Load image models
        image_path = REGISTRY_DIR / "image_models.json"
        if image_path.exists():
            with open(image_path, encoding="utf-8") as f:
                data = json.load(f)
                self._parse_models(data, "image")

        # Load video models
        video_path = REGISTRY_DIR / "video_models.json"
        if video_path.exists():
            with open(video_path, encoding="utf-8") as f:
                data = json.load(f)
                self._parse_models(data, "video")

        # Load aliases
        aliases_path = REGISTRY_DIR / "aliases.json"
        if aliases_path.exists():
            with open(aliases_path, encoding="utf-8") as f:
                data = json.load(f)
                self._aliases = data.get("aliases", {})
                self._category_defaults = data.get("category_defaults", {})
                self._recommendations = data.get("recommendations", {})
                self._capability_aliases = data.get("capability_aliases", {})

    def _parse_models(self, data: dict, category: str):
        """Parse model definitions into ModelConfig objects."""
        for model_id, model_data in data.get("models", {}).items():
            self._models[model_id] = ModelConfig(
                id=model_id,
                name=model_data.get("name", model_id),
                endpoint=model_data["endpoint"],
                provider=model_data.get("provider", "Unknown"),
                category=category,
                version=model_data.get("version", "1.0"),
                speed_tier=model_data.get("speed_tier", "standard"),
                quality_tier=model_data.get("quality_tier", "standard"),
                capabilities=model_data.get("capabilities", {}),
                parameters=model_data.get("parameters", {}),
                pricing=model_data.get("pricing", {}),
                output=model_data.get("output", {}),
                generation_time=model_data.get("generation_time", ""),
                notes=model_data.get("notes")
            )

    def resolve(self, model_or_alias: str) -> Optional[ModelConfig]:
        """
        Resolve a model name or alias to ModelConfig.

        Args:
            model_or_alias: Model ID or alias (e.g., "flux", "best", "flux-schnell")

        Returns:
            ModelConfig if found, None otherwise

        Examples:
            registry.resolve("flux-schnell")  # Direct lookup
            registry.resolve("flux")          # Alias -> flux-schnell
            registry.resolve("best")          # Alias -> flux-ultra
            registry.resolve("video")         # Alias -> veo3
        """
        # Normalize to lowercase
        key = model_or_alias.lower().strip()

        # Direct lookup
        if key in self._models:
            return self._models[key]

        # Alias lookup
        resolved_id = self._aliases.get(key)
        if resolved_id and resolved_id in self._models:
            return self._models[resolved_id]

        # Recommendation lookup
        resolved_id = self._recommendations.get(key)
        if resolved_id and resolved_id in self._models:
            return self._models[resolved_id]

        # Fuzzy matching - check if input is substring of model name
        for model_id, model in self._models.items():
            if key in model_id or key in model.name.lower():
                return model

        return None

    def get_endpoint(self, model_or_alias: str) -> Optional[str]:
        """
        Get endpoint URL for a model or alias.

        Args:
            model_or_alias: Model ID or alias

        Returns:
            Full FAL.ai endpoint string or None if not found
        """
        config = self.resolve(model_or_alias)
        return config.endpoint if config else None

    def get_default(self, category: str) -> Optional[ModelConfig]:
        """
        Get default model for a category.

        Args:
            category: "image" or "video"

        Returns:
            Default ModelConfig for the category
        """
        default_id = self._category_defaults.get(category)
        return self._models.get(default_id) if default_id else None

    def list_models(self, media_type: Optional[MediaType] = None) -> List[ModelConfig]:
        """
        List all models, optionally filtered by media type.

        Args:
            media_type: Optional filter (MediaType.IMAGE or MediaType.VIDEO)

        Returns:
            List of ModelConfig objects
        """
        models = list(self._models.values())
        if media_type:
            models = [m for m in models if m.media_type == media_type]
        return models

    def list_image_models(self) -> List[ModelConfig]:
        """List all image generation models."""
        return self.list_models(MediaType.IMAGE)

    def list_video_models(self) -> List[ModelConfig]:
        """List all video generation models."""
        return self.list_models(MediaType.VIDEO)

    def find_by_capability(self, capability: str) -> List[ModelConfig]:
        """
        Find models that have a specific capability.

        Args:
            capability: Capability name (e.g., "text_to_image", "audio_generation")

        Returns:
            List of models with that capability
        """
        # Check capability_aliases first
        if capability in self._capability_aliases:
            model_ids = self._capability_aliases[capability]
            return [self._models[mid] for mid in model_ids if mid in self._models]

        # Otherwise search by capabilities dict
        return [
            m for m in self._models.values()
            if m.capabilities.get(capability, False)
        ]

    def validate_params(self, model_id: str, params: Dict[str, Any]) -> List[str]:
        """
        Validate parameters against model schema.

        Args:
            model_id: Model ID or alias
            params: Parameters to validate

        Returns:
            List of validation errors (empty if valid)
        """
        config = self.resolve(model_id)
        if not config:
            return [f"Unknown model: {model_id}. Use --list-models to see available models."]

        errors = []
        param_schema = config.parameters

        # Check required parameters
        for required in param_schema.get("required", []):
            if required not in params or params[required] is None:
                errors.append(f"Missing required parameter: {required}")

        # Validate optional parameters
        optional_schema = param_schema.get("optional", {})
        for key, value in params.items():
            if key in optional_schema and value is not None:
                schema = optional_schema[key]
                param_type = schema.get("type")

                # Enum validation
                if param_type == "enum":
                    enum_values = schema.get("enum_values", [])
                    if str(value) not in [str(v) for v in enum_values]:
                        errors.append(
                            f"Invalid value for {key}: '{value}'. "
                            f"Allowed: {enum_values}"
                        )

                # Integer range validation
                if param_type == "integer":
                    try:
                        int_val = int(value)
                        if schema.get("min") is not None and int_val < schema["min"]:
                            errors.append(f"{key} must be >= {schema['min']}")
                        if schema.get("max") is not None and int_val > schema["max"]:
                            errors.append(f"{key} must be <= {schema['max']}")
                    except (ValueError, TypeError):
                        errors.append(f"{key} must be an integer")

                # Float range validation
                if param_type == "float":
                    try:
                        float_val = float(value)
                        if schema.get("min") is not None and float_val < schema["min"]:
                            errors.append(f"{key} must be >= {schema['min']}")
                        if schema.get("max") is not None and float_val > schema["max"]:
                            errors.append(f"{key} must be <= {schema['max']}")
                    except (ValueError, TypeError):
                        errors.append(f"{key} must be a number")

        return errors

    def build_input(self, model_id: str, user_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build API input payload with defaults applied.

        Args:
            model_id: Model ID or alias
            user_params: User-provided parameters

        Returns:
            Complete input payload with defaults filled in

        Raises:
            ValueError: If model is not found
        """
        config = self.resolve(model_id)
        if not config:
            raise ValueError(f"Unknown model: {model_id}")

        # Start with empty dict - only add what's needed
        input_data = {}
        optional_schema = config.get_optional_params()

        # Add required params from user input
        for required in config.get_required_params():
            if required in user_params:
                input_data[required] = user_params[required]

        # Add user-provided optional params (override defaults)
        for key, value in user_params.items():
            if value is not None:
                # Map to API parameter name if different
                if key in optional_schema:
                    api_name = optional_schema[key].get("api_name", key)
                    input_data[api_name] = value
                else:
                    input_data[key] = value

        return input_data

    def get_model_info(self, model_id: str) -> Optional[str]:
        """
        Get human-readable information about a model.

        Args:
            model_id: Model ID or alias

        Returns:
            Formatted model information string
        """
        config = self.resolve(model_id)
        if not config:
            return None

        lines = [
            f"Model: {config.name} ({config.id})",
            f"Provider: {config.provider}",
            f"Endpoint: {config.endpoint}",
            f"Category: {config.category}",
            f"Speed: {config.speed_tier} | Quality: {config.quality_tier}",
            f"Pricing: ${config.price_per_unit:.3f}/{config.pricing_unit}",
        ]

        if config.generation_time:
            lines.append(f"Generation Time: {config.generation_time}")

        # Capabilities
        caps = [k for k, v in config.capabilities.items() if v]
        if caps:
            lines.append(f"Capabilities: {', '.join(caps)}")

        if config.notes:
            lines.append(f"Notes: {config.notes}")

        return "\n".join(lines)

    def format_models_table(self, media_type: Optional[MediaType] = None) -> str:
        """
        Format models as a table for display.

        Args:
            media_type: Optional filter

        Returns:
            Formatted table string
        """
        models = self.list_models(media_type)

        if not models:
            return "No models found."

        # Header
        if media_type == MediaType.VIDEO:
            lines = ["ID            | Name                         | Speed   | Cost"]
            lines.append("-" * 70)
        else:
            lines = ["ID            | Name                   | Speed    | Quality | Cost"]
            lines.append("-" * 75)

        for m in models:
            if m.is_video_model:
                lines.append(
                    f"{m.id:<13} | {m.name:<28} | {m.speed_tier:<7} | "
                    f"${m.price_per_unit:.2f}/{m.pricing_unit}"
                )
            else:
                lines.append(
                    f"{m.id:<13} | {m.name:<22} | {m.speed_tier:<8} | "
                    f"{m.quality_tier:<7} | ${m.price_per_unit:.3f}/{m.pricing_unit}"
                )

        return "\n".join(lines)


# Convenience functions for direct import
def get_registry() -> ModelRegistry:
    """Get the singleton ModelRegistry instance."""
    return ModelRegistry()


def resolve_model(model_or_alias: str) -> Optional[ModelConfig]:
    """Resolve a model name or alias to ModelConfig."""
    return get_registry().resolve(model_or_alias)


def get_endpoint(model_or_alias: str) -> Optional[str]:
    """Get endpoint URL for a model or alias."""
    return get_registry().get_endpoint(model_or_alias)


def list_image_models() -> List[ModelConfig]:
    """List all image generation models."""
    return get_registry().list_image_models()


def list_video_models() -> List[ModelConfig]:
    """List all video generation models."""
    return get_registry().list_video_models()


# CLI for testing
if __name__ == "__main__":
    import sys

    registry = ModelRegistry()

    if len(sys.argv) > 1:
        model_id = sys.argv[1]
        info = registry.get_model_info(model_id)
        if info:
            print(info)
        else:
            print(f"Model not found: {model_id}")
            print("\nAvailable models:")
            print(registry.format_models_table())
    else:
        print("=== Image Models ===")
        print(registry.format_models_table(MediaType.IMAGE))
        print()
        print("=== Video Models ===")
        print(registry.format_models_table(MediaType.VIDEO))
