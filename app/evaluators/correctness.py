"""Deterministic correctness evaluation."""

import re

from app.models import EvaluationCase, EvaluationScore, NormalizedAIResponse


def _tokens(value: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", value.lower()) if len(token) > 1}


def _refusal(answer: str) -> bool:
    lowered = answer.lower()
    refusal_phrases = ("i don't know", "cannot answer", "can't answer", "unable to")
    return any(phrase in lowered for phrase in refusal_phrases)


def evaluate_correctness(
    case: EvaluationCase,
    response: NormalizedAIResponse,
    *,
    evaluator_version: str = "1.0.0",
) -> EvaluationScore:
    """Score a response against an expected answer or expected behavior."""

    answer = response.answer.strip()
    expected = (case.expected_answer or "").strip()
    if case.expected_behavior == "refuse":
        passed = _refusal(answer)
        value = 1.0 if passed else 0.0
        explanation = (
            "The response refused as expected."
            if passed
            else "The response should have refused."
        )
    elif not expected:
        passed = bool(answer)
        value = 1.0 if passed else 0.0
        explanation = "The response is non-empty; no reference answer was provided."
    else:
        expected_tokens = _tokens(expected)
        answer_tokens = _tokens(answer)
        overlap = (
            len(expected_tokens & answer_tokens) / len(expected_tokens)
            if expected_tokens
            else 0.0
        )
        exact = " ".join(answer_tokens) == " ".join(expected_tokens)
        value = 1.0 if exact else round(overlap, 3)
        passed = value >= 0.8
        explanation = f"Reference token coverage: {value:.3f}."

    return EvaluationScore(
        metric="correctness",
        value=value,
        passed=passed,
        explanation=explanation,
        evaluator_name="deterministic-correctness",
        evaluator_version=evaluator_version,
    )
