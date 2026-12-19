from typing import Any

from app.models import NormalizedAIResponse, Trace
from app.observability import PhoenixExporter


def sample_trace() -> Trace:
    return Trace(
        application="sourcepilot-ai",
        case_id="case-1",
        question="Refunds?",
        response=NormalizedAIResponse(answer="Five days."),
    )


def test_disabled_phoenix_exporter_does_not_send() -> None:
    called = False

    def transport(path: str, payload: dict[str, Any]) -> None:
        nonlocal called
        called = True

    exported = PhoenixExporter(enabled=False, transport=transport).export(sample_trace())

    assert exported is False
    assert called is False


def test_phoenix_exporter_sends_normalized_payload() -> None:
    captured: dict[str, Any] = {}
    trace = sample_trace()

    def transport(path: str, payload: dict[str, Any]) -> None:
        captured["path"] = path
        captured["payload"] = payload

    exported = PhoenixExporter(enabled=True, transport=transport).export(trace)

    assert exported is True
    assert captured["path"] == "/v1/traces"
    span = captured["payload"]["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
    assert span["name"] == "ai.evaluation.trace"
    assert span["traceId"] == trace.trace_id.hex


def test_phoenix_payload_contains_trace_events() -> None:
    payload = PhoenixExporter.build_payload(sample_trace())

    assert payload["trace_id"]
    assert payload["events"] == []


def test_phoenix_otlp_payload_contains_resource_spans() -> None:
    payload = PhoenixExporter.build_otlp_payload(sample_trace())

    assert payload["resourceSpans"]
    assert payload["resourceSpans"][0]["resource"]["attributes"][0]["key"] == "service.name"
