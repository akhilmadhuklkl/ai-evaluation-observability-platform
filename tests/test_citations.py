from app.evaluators import evaluate_citations
from app.models import EvaluationCase, NormalizedAIResponse


def test_citations_pass_when_expected_source_is_present() -> None:
    case = EvaluationCase(
        case_id="one",
        question="Refunds?",
        expected_sources=["refund-policy.pdf"],
    )
    response = NormalizedAIResponse(citations=["refund-policy.pdf:4"])

    score = evaluate_citations(case, response)

    assert score.value == 1.0
    assert score.passed is True


def test_citations_fail_when_expected_source_is_missing() -> None:
    case = EvaluationCase(
        case_id="one",
        question="Refunds?",
        expected_sources=["refund-policy.pdf"],
    )
    response = NormalizedAIResponse(citations=["other-policy.pdf:2"])

    score = evaluate_citations(case, response)

    assert score.value == 0.0
    assert score.passed is False


def test_citations_penalize_extra_incorrect_sources() -> None:
    case = EvaluationCase(
        case_id="one",
        question="Refunds?",
        expected_sources=["refund-policy.pdf"],
    )
    response = NormalizedAIResponse(citations=["refund-policy.pdf:4", "unrelated.pdf:1"])

    score = evaluate_citations(case, response)

    assert score.value == 0.75
    assert score.passed is False


def test_citations_allow_refusal_without_expected_sources() -> None:
    case = EvaluationCase(case_id="one", question="Unknown?", expected_behavior="refuse")

    score = evaluate_citations(case, NormalizedAIResponse(answer="I don't know."))

    assert score.value == 1.0
    assert score.passed is True


def test_citations_require_citation_for_normal_case_without_expected_source() -> None:
    case = EvaluationCase(case_id="one", question="Question")

    score = evaluate_citations(case, NormalizedAIResponse(answer="An answer"))

    assert score.value == 0.0
    assert score.passed is False
