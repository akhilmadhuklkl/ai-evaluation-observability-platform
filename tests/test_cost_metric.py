from app.metrics import evaluate_cost
from app.models import NormalizedAIResponse


def test_cost_metric_passes_within_budget() -> None:
    score = evaluate_cost(
        NormalizedAIResponse(input_tokens=1000, output_tokens=500),
        max_cost_usd=0.02,
        input_cost_per_million=10,
        output_cost_per_million=20,
    )
    assert score.metric == "cost"
    assert score.value == 1.0
    assert score.passed is True


def test_cost_metric_fails_over_budget() -> None:
    score = evaluate_cost(
        NormalizedAIResponse(input_tokens=1000, output_tokens=500),
        max_cost_usd=0.001,
        input_cost_per_million=10,
        output_cost_per_million=20,
    )
    assert score.value == 0.05
    assert score.passed is False
