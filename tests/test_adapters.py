import pytest

from app.adapters import AdapterContext, AdapterExecutionError
from app.adapters.fake import FakeApplicationAdapter
from app.models import EvaluationCase


def test_fake_adapter_returns_normalized_result_and_trace() -> None:
    adapter = FakeApplicationAdapter(answer="A deterministic answer")
    case = EvaluationCase(case_id="case-1", question="What is the answer?")

    result = adapter.run(case, context=AdapterContext(request_id="request-1"))

    assert result.response.answer == "A deterministic answer"
    assert result.trace.application == "fake-application"
    assert result.trace.case_id == "case-1"
    assert result.trace.response == result.response


def test_adapter_context_accepts_application_metadata() -> None:
    context = AdapterContext(channel="test", metadata={"tenant": "local"})

    assert context.channel == "test"
    assert context.metadata["tenant"] == "local"


def test_adapter_rejects_blank_questions() -> None:
    adapter = FakeApplicationAdapter()
    case = EvaluationCase(case_id="case-blank", question="  ")

    with pytest.raises(AdapterExecutionError, match="cannot be empty"):
        adapter.run(case)
