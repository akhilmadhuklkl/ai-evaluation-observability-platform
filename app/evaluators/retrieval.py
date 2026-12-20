"""Deterministic retrieval quality metrics."""

from app.models import EvaluationCase, EvaluationScore, NormalizedAIResponse


def _item_identifier(item: dict[str, object]) -> str:
    for key in ("source", "source_id", "filename", "id", "document"):
        if item.get(key):
            return str(item[key])
    return ""


def evaluate_retrieval(
    case: EvaluationCase,
    response: NormalizedAIResponse,
    *,
    evaluator_version: str = "1.0.0",
) -> EvaluationScore:
    """Score expected-source recall, precision, and reciprocal rank."""
    expected = [source.lower() for source in case.expected_sources]
    retrieved = [_item_identifier(item).lower() for item in response.retrieved_items]
    retrieved = [item for item in retrieved if item]
    if not expected:
        value = 1.0 if not retrieved else 0.0
        explanation = "No sources were expected; retrieval was empty." if value else "Unexpected sources were retrieved."  # noqa: E501
    else:
        hits = [index for index, item in enumerate(retrieved) if any(source in item or item in source for source in expected)]  # noqa: E501
        unique_hits = len(set(hits))
        recall = min(unique_hits, len(expected)) / len(expected)
        precision = unique_hits / len(retrieved) if retrieved else 0.0
        reciprocal_rank = 1 / (hits[0] + 1) if hits else 0.0
        value = round((recall + precision + reciprocal_rank) / 3, 3)
        explanation = f"Recall: {recall:.3f}; precision: {precision:.3f}; reciprocal rank: {reciprocal_rank:.3f}."  # noqa: E501
    return EvaluationScore(
        metric="retrieval", value=value, passed=value >= 0.8,
        explanation=explanation, evaluator_name="deterministic-retrieval",
        evaluator_version=evaluator_version,
    )
