"""Deterministic latency, token, and estimated-cost metrics."""

from pydantic import BaseModel, Field

from app.models import EvaluationScore, NormalizedAIResponse


class UsageMetrics(BaseModel):
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    total_tokens: int = Field(default=0, ge=0)
    latency_ms: float = Field(default=0.0, ge=0)


def extract_usage(response: NormalizedAIResponse) -> UsageMetrics:
    """Extract response usage, treating unavailable provider values as zero."""

    input_tokens = response.input_tokens or 0
    output_tokens = response.output_tokens or 0
    return UsageMetrics(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=input_tokens + output_tokens,
        latency_ms=response.latency_ms or 0.0,
    )


def estimate_cost(
    response: NormalizedAIResponse,
    *,
    input_cost_per_million: float = 0.0,
    output_cost_per_million: float = 0.0,
) -> float:
    """Estimate model cost from token counts and caller-supplied pricing."""

    usage = extract_usage(response)
    return round(
        (usage.input_tokens / 1_000_000) * input_cost_per_million
        + (usage.output_tokens / 1_000_000) * output_cost_per_million,
        8,
    )


def evaluate_latency(
    response: NormalizedAIResponse,
    *,
    max_latency_ms: float,
    evaluator_version: str = "1.0.0",
) -> EvaluationScore:
    """Create a pass/fail score against a maximum latency threshold."""

    latency_ms = response.latency_ms or 0.0
    available = response.latency_ms is not None
    passed = available and latency_ms <= max_latency_ms
    value = 1.0 if passed else 0.0
    explanation = (
        f"Latency {latency_ms:.2f} ms is within the {max_latency_ms:.2f} ms limit."
        if passed
        else "Latency is unavailable or exceeds the configured limit."
    )
    return EvaluationScore(
        metric="latency",
        value=value,
        passed=passed,
        explanation=explanation,
        evaluator_name="deterministic-latency",
        evaluator_version=evaluator_version,
    )


def evaluate_cost(
    response: NormalizedAIResponse,
    *,
    max_cost_usd: float,
    input_cost_per_million: float = 0.0,
    output_cost_per_million: float = 0.0,
    evaluator_version: str = "1.0.0",
) -> EvaluationScore:
    """Score estimated model cost against a caller-supplied budget."""
    cost = estimate_cost(
        response,
        input_cost_per_million=input_cost_per_million,
        output_cost_per_million=output_cost_per_million,
    )
    passed = cost <= max_cost_usd
    value = 1.0 if passed else max(0.0, round(max_cost_usd / cost, 3)) if cost else 1.0
    return EvaluationScore(
        metric="cost", value=value, passed=passed,
        explanation=f"Estimated cost ${cost:.8f}; budget ${max_cost_usd:.8f}.",
        evaluator_name="deterministic-cost", evaluator_version=evaluator_version,
    )
