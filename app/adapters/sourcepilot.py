"""Adapter for the SourcePilot AI HTTP answer API."""

from collections.abc import Callable
from time import perf_counter
from typing import Any

import httpx

from app.adapters.base import AdapterContext, AIApplicationAdapter, ApplicationRunResult
from app.adapters.normalization import normalize_response
from app.models import EvaluationCase, Trace
from app.models.domain import TraceEventType
from app.tracing import build_trace_event


class SourcePilotAdapter(AIApplicationAdapter):
    application_name = "sourcepilot-ai"

    def __init__(
        self,
        base_url: str = "http://localhost:8001",
        *,
        auth_token: str | None = None,
        timeout_seconds: float = 30.0,
        transport: Callable[[str, dict[str, Any], dict[str, str]], dict[str, Any]] | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.auth_token = auth_token
        self.timeout_seconds = timeout_seconds
        self._transport = transport

    def _request(self, question: str, limit: int, context: AdapterContext | None) -> dict[str, Any]:
        payload: dict[str, Any] = {"question": question, "limit": limit}
        if context and context.conversation_id:
            payload["conversation_id"] = context.conversation_id
        headers = {"Content-Type": "application/json"}
        if self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        if self._transport:
            return self._transport("/answer", payload, headers)
        response = httpx.post(
            f"{self.base_url}/answer",
            json=payload,
            headers=headers,
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        return response.json()

    @staticmethod
    def _citation_strings(citations: list[dict[str, Any]]) -> list[str]:
        return [
            f"{item.get('filename', 'Document')}:{item.get('page_number', 'unknown')}"
            for item in citations
        ]

    def run(
        self,
        case: EvaluationCase,
        *,
        context: AdapterContext | None = None,
    ) -> ApplicationRunResult:
        self.validate_case(case)
        started = perf_counter()
        payload = self._request(case.question, int(case.metadata.get("limit", 5)), context)
        total_latency_ms = round((perf_counter() - started) * 1000, 2)
        evidence = payload.get("evidence", [])
        citations = payload.get("citations", [])
        response = normalize_response({
            "answer": payload.get("answer", ""),
            "citations": self._citation_strings(citations),
            "retrieved_items": evidence,
            "latency_ms": payload.get("latency_ms", total_latency_ms),
            "input_tokens": payload.get("usage", {}).get("prompt_token_count"),
            "output_tokens": payload.get("usage", {}).get("candidates_token_count"),
            "model_name": payload.get("mode"),
            "metadata": {"grounded": payload.get("grounded"), "mode": payload.get("mode")},
        })
        trace = Trace(
            application=self.application_name,
            case_id=case.case_id,
            question=case.question,
            events=[
                build_trace_event(
                    TraceEventType.RETRIEVAL,
                    "sourcepilot_search",
                    output_data={"result_count": len(evidence)},
                ),
                build_trace_event(
                    TraceEventType.RESPONSE,
                    "sourcepilot_answer",
                    duration_ms=total_latency_ms,
                    output_data={"citation_count": len(citations)},
                ),
            ],
            response=response,
        )
        return ApplicationRunResult(response=response, trace=trace)
