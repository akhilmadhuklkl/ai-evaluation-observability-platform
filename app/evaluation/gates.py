"""Quality gates for CI and automated evaluation workflows."""

from dataclasses import dataclass

from app.models import EvaluationRun, RegressionResult


@dataclass(frozen=True)
class QualityGateResult:
    passed: bool
    failures: list[str]


def check_minimum_scores(run: EvaluationRun, thresholds: dict[str, float]) -> QualityGateResult:
    """Check that every configured metric average meets its minimum score."""

    failures: list[str] = []
    for metric, minimum in thresholds.items():
        scores = [score.value for score in run.scores if score.metric == metric]
        average = sum(scores) / len(scores) if scores else 0.0
        if average < minimum:
            failures.append(f"{metric} average {average:.3f} is below minimum {minimum:.3f}")
    return QualityGateResult(passed=not failures, failures=failures)


def check_regressions(results: list[RegressionResult]) -> QualityGateResult:
    """Fail when any baseline comparison result failed."""

    failures = [
        f"{result.metric} regressed by {result.delta:.3f}"
        for result in results
        if not result.passed
    ]
    return QualityGateResult(passed=not failures, failures=failures)
