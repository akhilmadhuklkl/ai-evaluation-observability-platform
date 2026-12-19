from app.evaluation import evaluate_case
from app.models import EvaluationCase, NormalizedAIResponse


def test_all_case_scores_use_unified_score_contract() -> None:
    case = EvaluationCase(
        case_id="contract-1",
        question="What is the answer?",
        expected_answer="The answer",
        expected_sources=["policy.md"],
    )
    response = NormalizedAIResponse(answer="The answer", citations=["policy.md"])

    scores, _ = evaluate_case(case, response)

    assert scores
    for score in scores:
        assert score.case_id == "contract-1"
        assert 0 <= score.value <= 1
        assert isinstance(score.passed, bool)
        assert isinstance(score.explanation, str)
        assert score.evaluator_name
        assert score.evaluator_version
