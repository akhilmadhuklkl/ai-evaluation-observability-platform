"""Compare candidate evaluation runs with trusted baselines."""

from app.models import EvaluationRun, RegressionResult


def _metric_average(run: EvaluationRun, metric: str) -> float:
    scores = [score.value for score in run.scores if score.metric == metric]
    return sum(scores) / len(scores) if scores else 0.0


def compare_runs(
    baseline: EvaluationRun,
    candidate: EvaluationRun,
    *,
    tolerance: float = 0.0,
) -> list[RegressionResult]:
    """Compare shared metrics and mark drops larger than tolerance as failures."""

    if baseline.application != candidate.application:
        raise ValueError("baseline and candidate applications must match")
    if baseline.dataset_id != candidate.dataset_id:
        raise ValueError("baseline and candidate datasets must match")
    if tolerance < 0:
        raise ValueError("regression tolerance cannot be negative")

    metrics = sorted(
        {score.metric for score in baseline.scores}
        | {score.metric for score in candidate.scores}
    )
    results = []
    for metric in metrics:
        baseline_value = _metric_average(baseline, metric)
        candidate_value = _metric_average(candidate, metric)
        delta = round(candidate_value - baseline_value, 6)
        passed = delta >= -tolerance
        results.append(
            RegressionResult(
                baseline_run_id=baseline.run_id,
                candidate_run_id=candidate.run_id,
                metric=metric,
                baseline_value=round(baseline_value, 6),
                candidate_value=round(candidate_value, 6),
                delta=delta,
                threshold=tolerance,
                passed=passed,
                explanation=(
                    f"{metric} changed by {delta:+.3f}; tolerance is {tolerance:.3f}."
                ),
            )
        )
    return results
