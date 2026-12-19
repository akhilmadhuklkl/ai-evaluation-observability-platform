from typing import Any

from app.adapters.sourcepilot import SourcePilotAdapter
from app.models import EvaluationCase
from app.models.domain import TraceEventType


def payload() -> dict[str, Any]:
    return {"answer": "Refunds take five business days.", "grounded": True, "mode": "fallback",
            "citations": [{"filename": "refund-policy.pdf", "page_number": 4}],
            "evidence": [{"filename": "refund-policy.pdf", "page_number": 4, "text": "Five days."}],
            "usage": {"prompt_token_count": 20, "candidates_token_count": 8}, "latency_ms": 42.5}


def test_sourcepilot_adapter_normalizes_answer_and_evidence() -> None:
    def transport(path: str, request: dict[str, Any], headers: dict[str, str]) -> dict[str, Any]:
        assert path == "/answer"
        assert request["question"] == "How long do refunds take?"
        assert headers["Authorization"] == "Bearer test-token"
        return payload()

    result = SourcePilotAdapter(auth_token="test-token", transport=transport).run(
        EvaluationCase(case_id="refund-1", question="How long do refunds take?")
    )
    assert result.response.citations == ["refund-policy.pdf:4"]
    assert result.response.input_tokens == 20
    assert result.trace.events[0].event_type == TraceEventType.RETRIEVAL


def test_sourcepilot_adapter_passes_conversation_context() -> None:
    def transport(path: str, request: dict[str, Any], headers: dict[str, str]) -> dict[str, Any]:
        assert request["conversation_id"] == "conversation-1"
        return payload()

    from app.adapters import AdapterContext

    result = SourcePilotAdapter(transport=transport).run(
        EvaluationCase(case_id="case-1", question="Question"),
        context=AdapterContext(conversation_id="conversation-1"),
    )
    assert result.trace.application == "sourcepilot-ai"
