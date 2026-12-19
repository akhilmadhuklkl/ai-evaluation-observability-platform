"""Deterministic citation accuracy evaluation."""

from app.models import EvaluationCase, EvaluationScore, NormalizedAIResponse


def _matches_expected(citation: str, expected_source: str) -> bool:
    return (
        expected_source.lower() in citation.lower()
        or citation.lower() in expected_source.lower()
    )


def evaluate_citations(
    case: EvaluationCase,
    response: NormalizedAIResponse,
    *,
    evaluator_version: str = "1.0.0",
) -> EvaluationScore:
    """Score citation presence and expected-source coverage."""

    citations = response.citations
    expected_sources = case.expected_sources
    if not expected_sources:
        passed = bool(citations) or case.expected_behavior == "refuse"
        value = 1.0 if passed else 0.0
        explanation = (
            "Citations are present or a refusal was expected."
            if passed
            else "No citations were provided for a case without an expected refusal."
        )
    else:
        matched_sources = [
            source for source in expected_sources
            if any(_matches_expected(citation, source) for citation in citations)
        ]
        expected_coverage = len(matched_sources) / len(expected_sources)
        citation_precision = len(matched_sources) / len(citations) if citations else 0.0
        value = round((expected_coverage + citation_precision) / 2, 3)
        passed = value >= 0.8
        explanation = (
            f"Matched {len(matched_sources)} of {len(expected_sources)} expected sources; "
            f"citation precision: {citation_precision:.3f}."
        )

    return EvaluationScore(
        metric="citation_accuracy",
        value=value,
        passed=passed,
        explanation=explanation,
        evaluator_name="deterministic-citations",
        evaluator_version=evaluator_version,
    )
