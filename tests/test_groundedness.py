from app.evaluators import evaluate_groundedness
from app.models import EvaluationCase, NormalizedAIResponse


def test_groundedness_passes_when_answer_terms_are_in_evidence() -> None:
    response = NormalizedAIResponse(
        answer="Refunds take five business days.",
        retrieved_items=[{"text": "The refund policy says refunds take five business days."}],
    )

    score = evaluate_groundedness(EvaluationCase(case_id="one", question="Refunds?"), response)

    assert score.value == 1.0
    assert score.passed is True


def test_groundedness_fails_for_unsupported_claim() -> None:
    response = NormalizedAIResponse(
        answer="Refunds take thirty days.",
        retrieved_items=[{"text": "The refund policy says refunds take five business days."}],
    )

    score = evaluate_groundedness(EvaluationCase(case_id="one", question="Refunds?"), response)

    assert score.value < 0.8
    assert score.passed is False


def test_groundedness_requires_evidence_for_normal_answer() -> None:
    response = NormalizedAIResponse(answer="Refunds take five business days.")

    score = evaluate_groundedness(EvaluationCase(case_id="one", question="Refunds?"), response)

    assert score.value == 0.0
    assert score.passed is False


def test_groundedness_accepts_expected_refusal_without_evidence() -> None:
    case = EvaluationCase(case_id="one", question="Unknown?", expected_behavior="refuse")
    response = NormalizedAIResponse(answer="I don't know based on the uploaded documents.")

    score = evaluate_groundedness(case, response)

    assert score.value == 1.0
    assert score.passed is True


def test_groundedness_fails_empty_answer_with_evidence() -> None:
    response = NormalizedAIResponse(answer="", retrieved_items=[{"text": "Some evidence."}])

    score = evaluate_groundedness(EvaluationCase(case_id="one", question="Question"), response)

    assert score.passed is False
