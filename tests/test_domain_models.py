from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.models import (
    EvaluationCase,
    EvaluationDataset,
    EvaluationScore,
    NormalizedAIResponse,
    Trace,
    TraceEvent,
)
from app.models.domain import EvaluationCategory, TraceEventType


def test_dataset_accepts_valid_cases_and_unique_ids() -> None:
    dataset = EvaluationDataset(
        dataset_id="support-v1",
        version="1.0.0",
        cases=[EvaluationCase(case_id="case-1", question="What is the refund policy?")],
    )

    assert dataset.cases[0].category == EvaluationCategory.NORMAL
    assert dataset.created_at.tzinfo == UTC


def test_dataset_rejects_duplicate_case_ids() -> None:
    with pytest.raises(ValidationError, match="must be unique"):
        EvaluationDataset(
            dataset_id="duplicate",
            version="1",
            cases=[
                EvaluationCase(case_id="same", question="First"),
                EvaluationCase(case_id="same", question="Second"),
            ],
        )


def test_response_rejects_negative_token_count() -> None:
    with pytest.raises(ValidationError):
        NormalizedAIResponse(input_tokens=-1)


def test_trace_contains_events_and_normalized_response() -> None:
    trace = Trace(
        application="sourcepilot",
        case_id="case-1",
        question="What is the refund policy?",
        events=[
            TraceEvent(
                event_type=TraceEventType.RETRIEVAL,
                name="hybrid_search",
                duration_ms=12.5,
            )
        ],
        response=NormalizedAIResponse(answer="Refunds take five business days."),
    )
    assert trace.correlation_id

    assert trace.events[0].duration_ms == 12.5
    assert trace.response is not None


def test_score_is_bounded() -> None:
    with pytest.raises(ValidationError):
        EvaluationScore(
            metric="correctness",
            value=1.2,
            passed=True,
            evaluator_name="exact-match",
            evaluator_version="1.0",
        )


def test_explicit_utc_datetime_is_preserved() -> None:
    timestamp = datetime(2026, 1, 1, tzinfo=UTC)
    event = TraceEvent(
        event_type=TraceEventType.RESPONSE,
        name="final_response",
        started_at=timestamp,
    )

    assert event.started_at == timestamp
