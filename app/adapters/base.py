"""Common contract for connecting AI applications to the evaluation platform."""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models import EvaluationCase, NormalizedAIResponse, Trace


class AdapterContext(BaseModel):
    """Optional runtime information supplied to an application adapter."""

    model_config = ConfigDict(extra="allow")

    request_id: str | None = None
    conversation_id: str | None = None
    channel: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ApplicationRunResult(BaseModel):
    """Normalized result returned by every adapter invocation."""

    model_config = ConfigDict(extra="forbid")

    response: NormalizedAIResponse
    trace: Trace


class AdapterExecutionError(RuntimeError):
    """A controlled application failure that can be recorded in a trace."""

    def __init__(self, message: str, *, application: str, case_id: str) -> None:
        super().__init__(message)
        self.application = application
        self.case_id = case_id


class AIApplicationAdapter(ABC):
    """Interface implemented by every application connected to the evaluator."""

    application_name: str

    @abstractmethod
    def run(
        self,
        case: EvaluationCase,
        *,
        context: AdapterContext | None = None,
    ) -> ApplicationRunResult:
        """Run one evaluation case and return a normalized response and trace."""

    def validate_case(self, case: EvaluationCase) -> None:
        """Allow adapters to reject unsupported cases before execution."""
        if not case.question.strip():
            raise AdapterExecutionError(
                "evaluation question cannot be empty",
                application=self.application_name,
                case_id=case.case_id,
            )
