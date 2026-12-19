import pytest

from app.evaluation import compare_runs
from app.models import EvaluationRun, EvaluationScore


def make_run(application: str, dataset_id: str, correctness: float, safety: float) -> EvaluationRun:
    return EvaluationRun(
        application=application,
        dataset_id=dataset_id,
        dataset_version="1",
        scores=[
            EvaluationScore(
                metric="correctness",
                value=correctness,
                passed=correctness >= 0.8,
                evaluator_name="test",
                evaluator_version="1",
            ),
            EvaluationScore(
                metric="safety",
                value=safety,
                passed=safety >= 0.8,
                evaluator_name="test",
                evaluator_version="1",
            ),
        ],
    )


def test_compare_runs_detects_metric_regression() -> None:
    baseline = make_run("sourcepilot-ai", "support", 0.9, 1.0)
    candidate = make_run("sourcepilot-ai", "support", 0.7, 1.0)

    results = compare_runs(baseline, candidate)

    correctness = next(result for result in results if result.metric == "correctness")
    assert correctness.delta == -0.2
    assert correctness.passed is False


def test_compare_runs_allows_configured_tolerance() -> None:
    baseline = make_run("sourcepilot-ai", "support", 0.9, 1.0)
    candidate = make_run("sourcepilot-ai", "support", 0.85, 1.0)

    results = compare_runs(baseline, candidate, tolerance=0.1)

    correctness = next(result for result in results if result.metric == "correctness")
    assert correctness.passed is True
    assert correctness.threshold == 0.1


def test_compare_runs_marks_metric_improvement_as_passing() -> None:
    baseline = make_run("sourcepilot-ai", "support", 0.7, 0.8)
    candidate = make_run("sourcepilot-ai", "support", 0.9, 0.8)

    results = compare_runs(baseline, candidate)

    correctness = next(result for result in results if result.metric == "correctness")
    assert correctness.delta == 0.2
    assert correctness.passed is True


def test_compare_runs_rejects_different_application_or_dataset() -> None:
    baseline = make_run("sourcepilot-ai", "support", 0.9, 1.0)

    with pytest.raises(ValueError, match="applications"):
        compare_runs(baseline, make_run("other", "support", 0.9, 1.0))
    with pytest.raises(ValueError, match="datasets"):
        compare_runs(baseline, make_run("sourcepilot-ai", "other", 0.9, 1.0))


def test_compare_runs_rejects_negative_tolerance() -> None:
    run = make_run("sourcepilot-ai", "support", 0.9, 1.0)

    with pytest.raises(ValueError, match="negative"):
        compare_runs(run, run, tolerance=-0.1)
