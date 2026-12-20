"""Optional Langfuse exporter using the public ingestion API."""

from base64 import b64encode
from collections.abc import Callable
from typing import Any

import httpx

from app.models import Trace
from app.observability.base import TraceExporter
from app.observability.redaction import redact_value


class LangfuseExportError(RuntimeError):
    """Raised when a trace cannot be exported to Langfuse."""


class LangfuseExporter(TraceExporter):
    """Send normalized traces to Langfuse without making it a core dependency."""

    def __init__(
        self,
        endpoint: str = "https://cloud.langfuse.com",
        *,
        public_key: str = "",
        secret_key: str = "",
        enabled: bool = False,
        timeout_seconds: float = 10.0,
        transport: Callable[[str, dict[str, Any], dict[str, str]], None] | None = None,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.public_key = public_key
        self.secret_key = secret_key
        self.enabled = enabled
        self.timeout_seconds = timeout_seconds
        self._transport = transport

    @staticmethod
    def build_payload(trace: Trace) -> dict[str, Any]:
        response = trace.response.model_dump(mode="json") if trace.response else None
        return redact_value({
            "batch": [
                {
                    "id": str(trace.trace_id),
                    "type": "trace-create",
                    "timestamp": trace.started_at.isoformat(),
                    "body": {
                        "id": str(trace.trace_id),
                        "name": trace.application,
                        "input": {"case_id": trace.case_id, "question": trace.question},
                        "output": response,
                        "metadata": {
                            "events": [event.model_dump(mode="json") for event in trace.events]
                        },
                    },
                }
            ]
        })

    def export(self, trace: Trace) -> bool:
        if not self.enabled:
            return False
        if not self.public_key or not self.secret_key:
            raise LangfuseExportError(
                "Langfuse public and secret keys are required when export is enabled"
            )
        payload = self.build_payload(trace)
        token = b64encode(f"{self.public_key}:{self.secret_key}".encode()).decode()
        headers = {"Authorization": f"Basic {token}", "Content-Type": "application/json"}
        if self._transport:
            self._transport("/api/public/ingestion", payload, headers)
            return True
        try:
            response = httpx.post(
                f"{self.endpoint}/api/public/ingestion",
                json=payload,
                headers=headers,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise LangfuseExportError("Langfuse trace export failed") from exc
        return True
