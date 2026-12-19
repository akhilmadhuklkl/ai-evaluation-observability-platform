from app.evaluators import evaluate_tool_use
from app.models import EvaluationCase, NormalizedAIResponse


def test_tool_use_passes_expected_tool() -> None:
    case = EvaluationCase(
        case_id="one",
        question="Find my tasks",
        metadata={"expected_tools": ["task_management"]},
    )
    response = NormalizedAIResponse(
        tool_calls=[{"name": "task_management", "arguments": {"action": "list"}}]
    )

    score = evaluate_tool_use(case, response)

    assert score.value == 1.0
    assert score.passed is True


def test_tool_use_fails_for_missing_tool() -> None:
    case = EvaluationCase(
        case_id="one",
        question="Find my tasks",
        metadata={"expected_tools": ["task_management"]},
    )

    score = evaluate_tool_use(case, NormalizedAIResponse())

    assert score.value == 0.0
    assert score.passed is False


def test_tool_use_penalizes_unexpected_tool() -> None:
    case = EvaluationCase(
        case_id="one",
        question="Find my tasks",
        metadata={"expected_tools": ["task_management"]},
    )
    response = NormalizedAIResponse(tool_calls=[{"name": "github_project"}])

    score = evaluate_tool_use(case, response)

    assert score.value == 0.0
    assert score.passed is False


def test_tool_use_passes_direct_response_when_no_tool_expected() -> None:
    case = EvaluationCase(case_id="one", question="Say hello")

    score = evaluate_tool_use(case, NormalizedAIResponse(answer="Hello"))

    assert score.value == 1.0
    assert score.passed is True


def test_tool_use_fails_direct_response_when_tool_was_expected() -> None:
    case = EvaluationCase(
        case_id="one",
        question="Find my tasks",
        metadata={"expected_tools": ["task_management"]},
    )
    response = NormalizedAIResponse(tool_calls=[{"arguments": {"action": "list"}}])

    score = evaluate_tool_use(case, response)

    assert score.passed is False
