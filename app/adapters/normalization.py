"""Convert application-specific payloads into platform response models."""

from collections.abc import Mapping
from typing import Any

from pydantic import ValidationError

from app.models import NormalizedAIResponse


class ResponseNormalizationError(ValueError):
    """Raised when an application payload cannot become a normalized response."""


def normalize_response(payload: Mapping[str, Any]) -> NormalizedAIResponse:
    """Normalize common response aliases while preserving useful metadata."""

    if not isinstance(payload, Mapping):
        raise ResponseNormalizationError("application response must be a mapping")

    normalized = dict(payload)
    aliases = {
        "text": "answer",
        "content": "answer",
        "sources": "citations",
        "documents": "retrieved_items",
        "latency": "latency_ms",
        "input_token_count": "input_tokens",
        "output_token_count": "output_tokens",
    }
    for source, target in aliases.items():
        if target not in normalized and source in normalized:
            normalized[target] = normalized[source]

    try:
        return NormalizedAIResponse.model_validate(normalized)
    except ValidationError as exc:
        raise ResponseNormalizationError(f"invalid normalized response: {exc.errors()}") from exc
