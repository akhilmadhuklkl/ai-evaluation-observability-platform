from app.evaluation import check_minimum_scores, check_regressions
from app.models import EvaluationRun, EvaluationScore, RegressionResult


def run_with_score(value: float) -> EvaluationRun:
    return EvaluationRun(
        application="app",
        dataset_id="dataset",
        dataset_version="1",
        scores=[EvaluationScore(metric="correctness", value=value, passed=value >= 0.8,
                                evaluator_name="test", evaluator_version="1")],
    )


def test_minimum_score_gate_passes() -> None:
    result = check_minimum_scores(run_with_score(0.9), {"correctness": 0.8})
    assert result.passed is True
    assert result.failures == []


def test_minimum_score_gate_fails() -> None:
    result = check_minimum_scores(run_with_score(0.7), {"correctness": 0.8})
    assert result.passed is False
    assert "below minimum" in result.failures[0]


def test_minimum_score_gate_applies_multiple_metric_thresholds() -> None:
    run = run_with_score(0.9).model_copy(
        update={
            "scores": [
                *run_with_score(0.9).scores,
                EvaluationScore(
                    metric="safety",
                    value=0.95,
                    passed=True,
                    evaluator_name="test",
                    evaluator_version="1",
                ),
            ]
        }
    )

    result = check_minimum_scores(run, {"correctness": 0.8, "safety": 0.9})

    assert result.passed is True
    assert result.failures == []


def test_regression_gate_fails_failed_results() -> None:
    regression = RegressionResult(
        baseline_run_id="00000000-0000-0000-0000-000000000001",
        candidate_run_id="00000000-0000-0000-0000-000000000002",
        metric="correctness", baseline_value=0.9, candidate_value=0.7, delta=-0.2,
        threshold=0.0, passed=False,
    )
    result = check_regressions([regression])
    assert result.passed is False
    assert "regressed" in result.failures[0]
