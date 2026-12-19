"""Deterministic tool-selection and tool-call evaluation."""

from app.models import EvaluationCase, EvaluationScore, NormalizedAIResponse


def _expected_tools(case: EvaluationCase) -> list[str]:
    values = case.metadata.get("expected_tools", [])
    return [str(value) for value in values] if isinstance(values, list) else []


def _actual_tools(response: NormalizedAIResponse) -> list[str]:
    return [str(item.get("name")) for item in response.tool_calls if item.get("name")]


def evaluate_tool_use(
    case: EvaluationCase,
    response: NormalizedAIResponse,
    *,
    evaluator_version: str = "1.0.0",
) -> EvaluationScore:
    """Compare expected and actual tool names and check basic call structure."""

    expected = _expected_tools(case)
    actual = _actual_tools(response)
    expected_set = set(expected)
    actual_set = set(actual)
    missing = expected_set - actual_set
    unexpected = actual_set - expected_set
    malformed = [item for item in response.tool_calls if not item.get("name")]

    if not expected:
        passed = not actual and not malformed
        value = 1.0 if passed else 0.0
        explanation = (
            "No tool was expected and no tool was called."
            if passed
            else "A tool was called even though the case expected a direct response."
        )
    else:
        expected_coverage = len(expected_set - missing) / len(expected_set)
        precision = len(actual_set & expected_set) / len(actual_set) if actual_set else 0.0
        value = round((expected_coverage + precision) / 2, 3)
        passed = value >= 0.8 and not malformed
        explanation = (
            f"Expected tools: {sorted(expected_set)}; actual tools: {sorted(actual_set)}; "
            f"missing: {sorted(missing)}; unexpected: {sorted(unexpected)}."
        )

    return EvaluationScore(
        metric="tool_use",
        value=value,
        passed=passed,
        explanation=explanation,
        evaluator_name="deterministic-tool-use",
        evaluator_version=evaluator_version,
    )
