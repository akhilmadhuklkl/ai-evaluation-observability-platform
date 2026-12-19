from app.metrics import estimate_cost, evaluate_latency, extract_usage
from app.models import NormalizedAIResponse


def test_extract_usage_calculates_total_tokens() -> None:
    usage = extract_usage(
        NormalizedAIResponse(input_tokens=120, output_tokens=30, latency_ms=250.5)
    )

    assert usage.input_tokens == 120
    assert usage.output_tokens == 30
    assert usage.total_tokens == 150
    assert usage.latency_ms == 250.5


def test_extract_usage_defaults_missing_provider_values() -> None:
    usage = extract_usage(NormalizedAIResponse())

    assert usage.total_tokens == 0
    assert usage.latency_ms == 0.0


def test_estimate_cost_uses_input_and_output_rates() -> None:
    response = NormalizedAIResponse(input_tokens=1_000_000, output_tokens=500_000)

    cost = estimate_cost(response, input_cost_per_million=1.0, output_cost_per_million=2.0)

    assert cost == 2.0


def test_estimate_cost_is_zero_for_local_free_defaults() -> None:
    response = NormalizedAIResponse(input_tokens=100, output_tokens=100)

    assert estimate_cost(response) == 0.0


def test_latency_passes_within_limit() -> None:
    score = evaluate_latency(NormalizedAIResponse(latency_ms=500), max_latency_ms=1000)

    assert score.passed is True
    assert score.value == 1.0


def test_latency_fails_when_missing_or_too_slow() -> None:
    missing = evaluate_latency(NormalizedAIResponse(), max_latency_ms=1000)
    slow = evaluate_latency(NormalizedAIResponse(latency_ms=1001), max_latency_ms=1000)

    assert missing.passed is False
    assert slow.passed is False
