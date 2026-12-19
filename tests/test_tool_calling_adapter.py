from typing import Any

from app.adapters import AdapterContext
from app.adapters.tool_calling import ToolCallingAssistantAdapter
from app.models import EvaluationCase
from app.models.domain import TraceEventType


def test_tool_calling_adapter_normalizes_text_and_tool_metadata() -> None:
    def transport(path: str, request: dict[str, Any], headers: dict[str, str]) -> dict[str, Any]:
        assert path == "/chat"
        assert request["message"] == "Find my open tasks"
        return {"conversation_id": "conversation-1", "text": "You have two open tasks.",
                "platform": "whatsapp", "metadata": {"tools_called": "task_management"}}

    result = ToolCallingAssistantAdapter(transport=transport).run(
        EvaluationCase(case_id="tasks-1", question="Find my open tasks"),
        context=AdapterContext(conversation_id="conversation-1"),
    )

    assert result.response.answer == "You have two open tasks."
    assert result.response.tool_calls == [{"name": "task_management"}]
    assert result.trace.events[0].event_type == TraceEventType.TOOL_CALL
    assert result.trace.application == "tool-calling-assistant"


def test_tool_calling_adapter_supports_direct_response_without_tools() -> None:
    def transport(path: str, request: dict[str, Any], headers: dict[str, str]) -> dict[str, Any]:
        return {"conversation_id": "evaluation", "text": "No tool was needed.", "metadata": {}}

    result = ToolCallingAssistantAdapter(transport=transport).run(
        EvaluationCase(case_id="direct-1", question="Say hello")
    )

    assert result.response.tool_calls == []
    assert result.trace.events[0].event_type == TraceEventType.RESPONSE
