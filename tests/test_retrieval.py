from app.evaluators import evaluate_retrieval
from app.models import EvaluationCase, NormalizedAIResponse


def test_retrieval_scores_relevant_sources_and_rank() -> None:
    score = evaluate_retrieval(EvaluationCase(case_id="one", question="Q", expected_sources=["policy.pdf"]), NormalizedAIResponse(retrieved_items=[{"source": "policy.pdf"}, {"source": "other.md"}]))  # noqa: E501
    assert score.metric == "retrieval" and score.value == 0.833

def test_retrieval_fails_when_expected_source_is_missing() -> None:
    score = evaluate_retrieval(EvaluationCase(case_id="one", question="Q", expected_sources=["policy.pdf"]), NormalizedAIResponse(retrieved_items=[{"source": "other.md"}]))  # noqa: E501
    assert score.value == 0.0 and score.passed is False

def test_retrieval_requires_empty_results_when_no_source_is_expected() -> None:
    assert evaluate_retrieval(EvaluationCase(case_id="one", question="Q"), NormalizedAIResponse()).value == 1.0  # noqa: E501
