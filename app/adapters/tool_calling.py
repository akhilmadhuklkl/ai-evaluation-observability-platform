"""Adapter for the Tool-Calling Assistant local chat API."""

from collections.abc import Callable
from time import perf_counter
from typing import Any

import httpx

from app.adapters.base import AdapterContext, AIApplicationAdapter, ApplicationRunResult
from app.adapters.normalization import normalize_response
from app.models import EvaluationCase, Trace
from app.models.domain import TraceEventType
from app.tracing import build_trace_event


class ToolCallingAssistantAdapter(AIApplicationAdapter):
    application_name = "tool-calling-assistant"

    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        *,
        timeout_seconds: float = 30.0,
        transport: Callable[[str, dict[str, Any], dict[str, str]], dict[str, Any]] | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._transport = transport

    def _request(self, case: EvaluationCase, context: AdapterContext | None) -> dict[str, Any]:
        payload = {
            "message": case.question,
            "conversation_id": (
                context.conversation_id if context and context.conversation_id else "evaluation"
            ),
        }
        headers = {"Content-Type": "application/json"}
        if self._transport:
            return self._transport("/chat", payload, headers)
        response = httpx.post(
            f"{self.base_url}/chat",
            json=payload,
            headers=headers,
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        return response.json()

    @staticmethod
    def _tool_calls(metadata: dict[str, Any]) -> list[dict[str, Any]]:
        raw_tools = metadata.get("tools_called", [])
        if isinstance(raw_tools, str):
            raw_tools = [item.strip() for item in raw_tools.split(",") if item.strip()]
        if not isinstance(raw_tools, list):
            return []
        return [{"name": item} if isinstance(item, str) else item for item in raw_tools]

    def run(
        self,
        case: EvaluationCase,
        *,
        context: AdapterContext | None = None,
    ) -> ApplicationRunResult:
        self.validate_case(case)
        started = perf_counter()
        payload = self._request(case, context)
        latency_ms = round((perf_counter() - started) * 1000, 2)
        metadata = payload.get("metadata", {})
        tool_calls = self._tool_calls(metadata)
        response = normalize_response({
            "answer": payload.get("text", payload.get("answer", "")),
            "tool_calls": tool_calls,
            "latency_ms": payload.get("latency_ms", latency_ms),
            "metadata": {"platform": payload.get("platform"), **metadata},
        })
        events = [
            build_trace_event(
                TraceEventType.RESPONSE,
                "assistant_response",
                duration_ms=latency_ms,
                output_data={"tool_count": len(tool_calls)},
            )
        ]
        events[0].event_type = TraceEventType.RESPONSE
        for tool in tool_calls:
            events.insert(
                0,
                build_trace_event(TraceEventType.TOOL_CALL, str(tool.get("name", "unknown_tool"))),
            )
        trace = Trace(
            application=self.application_name,
            case_id=case.case_id,
            question=case.question,
            events=events,
            response=response,
        )
        return ApplicationRunResult(response=response, trace=trace)
