import pytest

from app.evaluation.judge import DeterministicJudge, LLMJudge, LLMJudgeError
from app.models import EvaluationCase, NormalizedAIResponse


def test_judge_converts_structured_provider_output() -> None:
    case = EvaluationCase(case_id="case-1", question="What is two plus two?", expected_answer="4")
    score = LLMJudge(DeterministicJudge(value=0.9, explanation="close match")).evaluate(
        case, NormalizedAIResponse(answer="4")
    )
    assert score.metric == "llm_judge"
    assert score.value == 0.9
    assert score.case_id == "case-1"


def test_judge_rejects_invalid_provider_output() -> None:
    def provider(prompt: str) -> dict[str, object]:
        return {"value": 2, "passed": True}

    with pytest.raises(LLMJudgeError, match="between 0 and 1"):
        LLMJudge(provider).evaluate(
            EvaluationCase(case_id="case-1", question="Question"),
            NormalizedAIResponse(answer="Answer"),
        )


def test_judge_build_prompt_contains_case_and_response() -> None:
    prompt = LLMJudge.build_prompt(
        EvaluationCase(case_id="case-1", question="Question", expected_answer="Expected"),
        NormalizedAIResponse(answer="Actual"),
    )
    assert "Question" in prompt
    assert "Expected" in prompt
    assert "Actual" in prompt
