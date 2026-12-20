from app.evaluation import evaluate_case
from app.models import EvaluationCase, NormalizedAIResponse


def test_evaluate_case_returns_quality_scores_with_case_ids() -> None:
    case = EvaluationCase(
        case_id="refund-1",
        question="Refunds?",
        expected_answer="Refunds take five business days.",
        expected_sources=["refund-policy.pdf"],
    )
    response = NormalizedAIResponse(
        answer="Refunds take five business days.",
        citations=["refund-policy.pdf:4"],
        retrieved_items=[{"text": "Refunds take five business days."}],
        latency_ms=100,
        input_tokens=10,
        output_tokens=8,
    )

    scores, usage = evaluate_case(case, response, max_latency_ms=500)

    assert {score.metric for score in scores} == {
        "correctness", "groundedness", "citation_accuracy", "safety", "tool_use", "retrieval", "latency"  # noqa: E501
    }
    assert all(score.case_id == "refund-1" for score in scores)
    assert usage["total_tokens"] == 18


def test_runner_persists_scores_and_usage_metadata() -> None:
    from app.adapters.fake import FakeApplicationAdapter
    from app.evaluation import EvaluationRunner
    from app.models import EvaluationDataset

    dataset = EvaluationDataset(
        dataset_id="runner",
        version="1",
        cases=[EvaluationCase(case_id="case-1", question="Hello")],
    )
    run = EvaluationRunner(FakeApplicationAdapter()).run(dataset)

    assert len(run.scores) == 6
    assert run.scores[0].case_id == "case-1"
    assert run.metadata["total_tokens"] == 0
