"""Run the configured deterministic evaluators for one case."""

from app.evaluators import (
    evaluate_citations,
    evaluate_correctness,
    evaluate_groundedness,
    evaluate_retrieval,
    evaluate_safety,
    evaluate_tool_use,
)
from app.metrics import evaluate_cost, evaluate_latency, extract_usage
from app.models import EvaluationCase, EvaluationScore, NormalizedAIResponse


def evaluate_case(
    case: EvaluationCase,
    response: NormalizedAIResponse,
    *,
    max_latency_ms: float | None = None,
    max_cost_usd: float | None = None,
    input_cost_per_million: float = 0.0,
    output_cost_per_million: float = 0.0,
) -> tuple[list[EvaluationScore], dict[str, float | int]]:
    scores = [
        evaluate_correctness(case, response),
        evaluate_groundedness(case, response),
        evaluate_citations(case, response),
        evaluate_safety(case, response),
        evaluate_tool_use(case, response),
        evaluate_retrieval(case, response),
    ]
    if max_latency_ms is not None:
        scores.append(evaluate_latency(response, max_latency_ms=max_latency_ms))
    if max_cost_usd is not None:
        scores.append(evaluate_cost(response, max_cost_usd=max_cost_usd, input_cost_per_million=input_cost_per_million, output_cost_per_million=output_cost_per_million))  # noqa: E501
    scores = [score.model_copy(update={"case_id": case.case_id}) for score in scores]
    usage = extract_usage(response)
    return scores, {
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "total_tokens": usage.total_tokens,
        "latency_ms": usage.latency_ms,
    }
