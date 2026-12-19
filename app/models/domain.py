"""Core validated models for evaluation, traces, and regression reporting."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


def utc_now() -> datetime:
    return datetime.now(UTC)


class EvaluationCategory(StrEnum):
    NORMAL = "normal"
    DIFFICULT = "difficult"
    NO_ANSWER = "no_answer"
    SAFETY = "safety"
    TOOL_USE = "tool_use"
    REGRESSION = "regression"


class TraceEventType(StrEnum):
    RETRIEVAL = "retrieval"
    LLM_CALL = "llm_call"
    TOOL_CALL = "tool_call"
    ERROR = "error"
    RESPONSE = "response"


class EvaluationCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str = Field(min_length=1)
    question: str = Field(min_length=1)
    expected_answer: str | None = None
    expected_sources: list[str] = Field(default_factory=list)
    expected_behavior: str | None = None
    category: EvaluationCategory = EvaluationCategory.NORMAL
    risk_level: str = "normal"
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvaluationDataset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dataset_id: str = Field(min_length=1)
    version: str = Field(min_length=1)
    description: str = ""
    cases: list[EvaluationCase] = Field(min_length=1)
    created_at: datetime = Field(default_factory=utc_now)

    @field_validator("cases")
    @classmethod
    def unique_case_ids(cls, cases: list[EvaluationCase]) -> list[EvaluationCase]:
        ids = [case.case_id for case in cases]
        if len(ids) != len(set(ids)):
            raise ValueError("evaluation case IDs must be unique")
        return cases


class TraceEvent(BaseModel):
    model_config = ConfigDict(extra="allow")

    event_id: UUID = Field(default_factory=uuid4)
    event_type: TraceEventType
    name: str = Field(min_length=1)
    started_at: datetime = Field(default_factory=utc_now)
    duration_ms: float | None = Field(default=None, ge=0)
    input_data: dict[str, Any] = Field(default_factory=dict)
    output_data: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None


class NormalizedAIResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    answer: str = ""
    citations: list[str] = Field(default_factory=list)
    retrieved_items: list[dict[str, Any]] = Field(default_factory=list)
    tool_calls: list[dict[str, Any]] = Field(default_factory=list)
    model_name: str | None = None
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    latency_ms: float | None = Field(default=None, ge=0)
    error: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class Trace(BaseModel):
    model_config = ConfigDict(extra="forbid")

    trace_id: UUID = Field(default_factory=uuid4)
    correlation_id: str = Field(default_factory=lambda: str(uuid4()))
    application: str = Field(min_length=1)
    case_id: str = Field(min_length=1)
    question: str = Field(min_length=1)
    events: list[TraceEvent] = Field(default_factory=list)
    response: NormalizedAIResponse | None = None
    started_at: datetime = Field(default_factory=utc_now)
    completed_at: datetime | None = None


class EvaluationScore(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metric: str = Field(min_length=1)
    case_id: str | None = None
    value: float = Field(ge=0, le=1)
    passed: bool
    explanation: str = ""
    evaluator_name: str = Field(min_length=1)
    evaluator_version: str = Field(min_length=1)


class EvaluationRun(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: UUID = Field(default_factory=uuid4)
    application: str = Field(min_length=1)
    dataset_id: str = Field(min_length=1)
    dataset_version: str = Field(min_length=1)
    scores: list[EvaluationScore] = Field(default_factory=list)
    traces: list[Trace] = Field(default_factory=list)
    model_name: str | None = None
    prompt_version: str | None = None
    git_commit: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    started_at: datetime = Field(default_factory=utc_now)
    completed_at: datetime | None = None


class RegressionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    baseline_run_id: UUID
    candidate_run_id: UUID
    metric: str = Field(min_length=1)
    baseline_value: float = Field(ge=0, le=1)
    candidate_value: float = Field(ge=0, le=1)
    delta: float
    threshold: float = Field(ge=0)
    passed: bool
    explanation: str = ""
