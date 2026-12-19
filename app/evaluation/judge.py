"""Optional LLM-as-a-judge boundary with strict, provider-neutral output."""

from typing import Any, Protocol

from app.models import EvaluationCase, EvaluationScore, NormalizedAIResponse


class JudgeProvider(Protocol):
    def __call__(self, prompt: str) -> dict[str, Any]: ...


class LLMJudgeError(RuntimeError):
    """Raised when a judge provider returns invalid or unusable output."""


class LLMJudge:
    """Turn a provider's structured judgment into the platform score format."""

    def __init__(
        self, provider: JudgeProvider, *, metric: str = "llm_judge", version: str = "1"
    ) -> None:
        self.provider = provider
        self.metric = metric
        self.version = version

    @staticmethod
    def build_prompt(case: EvaluationCase, response: NormalizedAIResponse) -> str:
        return (
            "Judge the AI response against the evaluation case. Return JSON only with "
            "value (number 0 to 1), passed (boolean), and explanation (string).\n"
            f"Question: {case.question}\n"
            f"Expected answer: {case.expected_answer or 'not provided'}\n"
            f"AI answer: {response.answer}"
        )

    def evaluate(self, case: EvaluationCase, response: NormalizedAIResponse) -> EvaluationScore:
        try:
            result = self.provider(self.build_prompt(case, response))
            value = float(result["value"])
            passed = bool(result["passed"])
            explanation = str(result.get("explanation", ""))
        except (KeyError, TypeError, ValueError) as exc:
            raise LLMJudgeError("judge provider returned invalid structured output") from exc
        if not 0 <= value <= 1:
            raise LLMJudgeError("judge score value must be between 0 and 1")
        return EvaluationScore(
            metric=self.metric,
            value=value,
            passed=passed,
            explanation=explanation,
            evaluator_name="llm_judge",
            evaluator_version=self.version,
            case_id=case.case_id,
        )


class DeterministicJudge:
    """Offline judge fixture for tests and local demos; no model or API is used."""

    def __init__(
        self, *, value: float = 1.0, passed: bool = True, explanation: str = "fixture judgment"
    ) -> None:
        self.value = value
        self.passed = passed
        self.explanation = explanation

    def __call__(self, prompt: str) -> dict[str, Any]:
        return {"value": self.value, "passed": self.passed, "explanation": self.explanation}
