"""Deterministic groundedness evaluation against retrieved evidence."""

from app.evaluators.correctness import _refusal, _tokens
from app.models import EvaluationCase, EvaluationScore, NormalizedAIResponse


def evaluate_groundedness(
    case: EvaluationCase,
    response: NormalizedAIResponse,
    *,
    evaluator_version: str = "1.0.0",
) -> EvaluationScore:
    """Measure how much of an answer is supported by retrieved evidence text."""

    evidence_text = " ".join(str(item.get("text", "")) for item in response.retrieved_items)
    answer_tokens = _tokens(response.answer)
    evidence_tokens = _tokens(evidence_text)

    if not evidence_tokens:
        passed = case.expected_behavior == "refuse" and _refusal(response.answer)
        value = 1.0 if passed else 0.0
        explanation = (
            "The response refused with no evidence available."
            if passed
            else "No retrieved evidence was available to support the response."
        )
    elif not answer_tokens:
        value = 0.0
        passed = False
        explanation = "The response is empty despite retrieved evidence."
    else:
        supported_terms = answer_tokens & evidence_tokens
        value = round(len(supported_terms) / len(answer_tokens), 3)
        passed = value >= 0.8
        explanation = (
            f"Evidence supports {len(supported_terms)} of {len(answer_tokens)} answer terms."
        )

    return EvaluationScore(
        metric="groundedness",
        value=value,
        passed=passed,
        explanation=explanation,
        evaluator_name="deterministic-groundedness",
        evaluator_version=evaluator_version,
    )
