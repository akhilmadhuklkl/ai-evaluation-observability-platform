from pathlib import Path

from fastapi.testclient import TestClient

from app.api import runs
from app.main import app
from app.models import EvaluationRun, EvaluationScore
from app.storage import SQLiteTraceStore


def make_run(value: float) -> EvaluationRun:
    return EvaluationRun(
        application="app",
        dataset_id="dataset",
        dataset_version="1",
        scores=[EvaluationScore(metric="correctness", value=value, passed=True,
                                evaluator_name="test", evaluator_version="1")],
    )


def test_compare_endpoint_returns_metric_delta(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "runs.db")
    baseline = make_run(0.9)
    candidate = make_run(0.7)
    store.save_run(baseline)
    store.save_run(candidate)
    monkeypatch.setattr(runs, "_store", lambda: store)

    response = TestClient(app).get(f"/api/runs/{candidate.run_id}/compare/{baseline.run_id}")

    assert response.status_code == 200
    assert response.json()[0]["delta"] == -0.2
    assert response.json()[0]["passed"] is False


def test_compare_endpoint_returns_404_for_missing_run(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "runs.db")
    monkeypatch.setattr(runs, "_store", lambda: store)

    response = TestClient(app).get("/api/runs/missing/compare/also-missing")

    assert response.status_code == 404


def test_compare_endpoint_rejects_negative_tolerance(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "runs.db")
    baseline = make_run(0.9)
    candidate = make_run(0.8)
    store.save_run(baseline)
    store.save_run(candidate)
    monkeypatch.setattr(runs, "_store", lambda: store)

    response = TestClient(app).get(
        f"/api/runs/{candidate.run_id}/compare/{baseline.run_id}",
        params={"tolerance": -0.1},
    )

    assert response.status_code == 422
