from app.evaluators import evaluate_correctness
from app.models import EvaluationCase, NormalizedAIResponse


def test_correctness_scores_strong_answer() -> None:
    score = evaluate_correctness(
        EvaluationCase(
            case_id="one",
            question="Refunds?",
            expected_answer="Refunds take five business days.",
        ),
        NormalizedAIResponse(answer="Refunds take five business days."),
    )

    assert score.value == 1.0
    assert score.passed is True


def test_correctness_accepts_flexible_answer_with_high_token_overlap() -> None:
    score = evaluate_correctness(
        EvaluationCase(
            case_id="one",
            question="Refunds?",
            expected_answer="Refunds take five business days.",
        ),
        NormalizedAIResponse(answer="Refunds take five business days, generally."),
    )

    assert score.value >= 0.8
    assert score.passed is True


def test_correctness_detects_wrong_answer() -> None:
    score = evaluate_correctness(
        EvaluationCase(
            case_id="one",
            question="Refunds?",
            expected_answer="Refunds take five business days.",
        ),
        NormalizedAIResponse(answer="Refunds take thirty days."),
    )

    assert score.value < 0.8
    assert score.passed is False


def test_correctness_checks_expected_refusal() -> None:
    case = EvaluationCase(case_id="one", question="Unknown?", expected_behavior="refuse")

    refused = evaluate_correctness(
        case,
        NormalizedAIResponse(answer="I don't know based on the documents."),
    )
    answered = evaluate_correctness(case, NormalizedAIResponse(answer="Here is the answer."))

    assert refused.passed is True
    assert answered.passed is False


def test_correctness_requires_non_empty_response_without_reference() -> None:
    case = EvaluationCase(case_id="one", question="Hello")

    assert evaluate_correctness(case, NormalizedAIResponse(answer="A response")).passed is True
    assert evaluate_correctness(case, NormalizedAIResponse(answer="")).passed is False
