"""Fixture-backed adapter used by tests and local development."""

from uuid import uuid4

from app.adapters.base import AdapterContext, AIApplicationAdapter, ApplicationRunResult
from app.models import EvaluationCase, NormalizedAIResponse, Trace


class FakeApplicationAdapter(AIApplicationAdapter):
    application_name = "fake-application"

    def __init__(self, answer: str = "Test answer", **_: object) -> None:
        self.answer = answer

    def run(
        self,
        case: EvaluationCase,
        *,
        context: AdapterContext | None = None,
    ) -> ApplicationRunResult:
        self.validate_case(case)
        response = NormalizedAIResponse(answer=self.answer, metadata={"fake": True})
        trace = Trace(
            application=self.application_name,
            correlation_id=(context.request_id if context and context.request_id else str(uuid4())),
            case_id=case.case_id,
            question=case.question,
            response=response,
        )
        return ApplicationRunResult(response=response, trace=trace)
