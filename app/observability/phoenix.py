"""Optional Phoenix trace exporter.

The exporter is deliberately isolated from the core runner. Phoenix can be
disabled for fully local JSON-only runs, and export failures do not change the
evaluation result unless the caller explicitly chooses to raise them.
"""

from collections.abc import Callable
from typing import Any

import httpx

from app.models import Trace
from app.observability.base import TraceExporter
from app.observability.redaction import redact_value


class PhoenixExportError(RuntimeError):
    """Raised when a trace cannot be exported to Phoenix."""


class PhoenixExporter(TraceExporter):
    """Export normalized traces to a local Phoenix OTLP HTTP endpoint."""

    def __init__(
        self,
        endpoint: str = "http://localhost:6006",
        *,
        enabled: bool = False,
        timeout_seconds: float = 10.0,
        transport: Callable[[str, dict[str, Any]], None] | None = None,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.enabled = enabled
        self.timeout_seconds = timeout_seconds
        self._transport = transport

    @staticmethod
    def build_payload(trace: Trace) -> dict[str, Any]:
        """Convert a platform trace to a stable export payload."""

        return redact_value({
            "trace_id": str(trace.trace_id),
            "correlation_id": trace.correlation_id,
            "application": trace.application,
            "case_id": trace.case_id,
            "question": trace.question,
            "started_at": trace.started_at.isoformat(),
            "completed_at": trace.completed_at.isoformat() if trace.completed_at else None,
            "events": [event.model_dump(mode="json") for event in trace.events],
            "response": trace.response.model_dump(mode="json") if trace.response else None,
        })

    def export(self, trace: Trace) -> bool:
        """Export one trace, returning False when the exporter is disabled."""

        if not self.enabled:
            return False
        payload = self.build_otlp_payload(trace)
        if self._transport:
            self._transport("/v1/traces", payload)
            return True
        try:
            response = httpx.post(
                f"{self.endpoint}/v1/traces",
                json=payload,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise PhoenixExportError("Phoenix trace export failed") from exc
        return True

    @classmethod
    def build_otlp_payload(cls, trace: Trace) -> dict[str, Any]:
        """Build an OTLP/HTTP JSON resourceSpans payload for Phoenix."""

        normalized = cls.build_payload(trace)
        start_ns = int(trace.started_at.timestamp() * 1_000_000_000)
        end_ns = int((trace.completed_at or trace.started_at).timestamp() * 1_000_000_000)
        attributes = [
            {"key": "ai.application", "value": {"stringValue": trace.application}},
            {"key": "ai.case_id", "value": {"stringValue": trace.case_id}},
            {"key": "ai.question", "value": {"stringValue": trace.question}},
            {"key": "ai.correlation_id", "value": {"stringValue": trace.correlation_id}},
        ]
        return {
            "resourceSpans": [
                {
                    "resource": {
                        "attributes": [
                            {"key": "service.name", "value": {"stringValue": trace.application}}
                        ]
                    },
                    "scopeSpans": [
                        {
                            "scope": {"name": "ai-evaluation-observability-platform"},
                            "spans": [
                                {
                                    "traceId": trace.trace_id.hex,
                                    "spanId": trace.trace_id.hex[:16],
                                    "name": "ai.evaluation.trace",
                                    "startTimeUnixNano": str(start_ns),
                                    "endTimeUnixNano": str(end_ns),
                                    "attributes": attributes,
                                    "events": [
                                        {
                                            "name": "normalized.trace",
                                            "attributes": [
                                                {
                                                    "key": "payload",
                                                    "value": {"stringValue": str(normalized)},
                                                }
                                            ],
                                        }
                                    ],
                                }
                            ],
                        }
                    ],
                }
            ]
        }
