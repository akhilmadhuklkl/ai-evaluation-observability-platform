"""Helpers for creating consistent trace events."""

from typing import Any

from app.models import TraceEvent
from app.models.domain import TraceEventType


def build_trace_event(
    event_type: TraceEventType,
    name: str,
    *,
    duration_ms: float | None = None,
    input_data: dict[str, Any] | None = None,
    output_data: dict[str, Any] | None = None,
    error: str | None = None,
) -> TraceEvent:
    """Create a validated event while defaulting optional payloads safely."""

    return TraceEvent(
        event_type=event_type,
        name=name,
        duration_ms=duration_ms,
        input_data=input_data or {},
        output_data=output_data or {},
        error=error,
    )
