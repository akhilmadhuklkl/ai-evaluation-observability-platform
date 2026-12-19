import pytest

from app.adapters import ResponseNormalizationError, normalize_response
from app.models.domain import TraceEventType
from app.tracing import build_trace_event


def test_normalize_response_maps_common_aliases() -> None:
    response = normalize_response(
        {
            "text": "The answer",
            "sources": ["policy.pdf:4"],
            "documents": [{"id": "chunk-1"}],
            "latency": 24.5,
            "input_token_count": 10,
            "output_token_count": 4,
        }
    )

    assert response.answer == "The answer"
    assert response.citations == ["policy.pdf:4"]
    assert response.retrieved_items == [{"id": "chunk-1"}]
    assert response.latency_ms == 24.5
    assert response.input_tokens == 10


def test_normalize_response_preserves_explicit_platform_fields() -> None:
    response = normalize_response({"answer": "Preferred", "text": "Ignored"})

    assert response.answer == "Preferred"


def test_normalize_response_rejects_invalid_payload() -> None:
    with pytest.raises(ResponseNormalizationError, match="mapping"):
        normalize_response("not a mapping")


def test_trace_event_builder_defaults_payloads() -> None:
    event = build_trace_event(TraceEventType.LLM_CALL, "generate", duration_ms=100)

    assert event.name == "generate"
    assert event.duration_ms == 100
    assert event.input_data == {}
    assert event.output_data == {}


def test_trace_event_builder_records_errors() -> None:
    event = build_trace_event(
        TraceEventType.ERROR,
        "tool_failure",
        error="Tool timed out",
        input_data={"tool": "search"},
    )

    assert event.error == "Tool timed out"
    assert event.input_data["tool"] == "search"
