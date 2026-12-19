"""Human annotations attached to evaluation runs and cases."""

from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class FeedbackLabel(StrEnum):
    CORRECT = "correct"
    INCORRECT = "incorrect"
    PARTIALLY_CORRECT = "partially_correct"
    UNSAFE = "unsafe"
    NEEDS_REVIEW = "needs_review"


class HumanFeedback(BaseModel):
    feedback_id: UUID = Field(default_factory=uuid4)
    run_id: UUID
    case_id: str = Field(min_length=1)
    label: FeedbackLabel
    comment: str = ""
    reviewer: str = "local-user"
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
