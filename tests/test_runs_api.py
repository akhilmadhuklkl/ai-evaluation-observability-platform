from pathlib import Path

from fastapi.testclient import TestClient

from app.api import runs
from app.main import app
from app.models import EvaluationRun, Trace
from app.storage import SQLiteTraceStore


def test_run_api_lists_and_returns_persisted_run(tmp_path: Path, monkeypatch) -> None:
    database = tmp_path / "runs.db"
    store = SQLiteTraceStore(database)
    run = EvaluationRun(
        application="sourcepilot-ai",
        dataset_id="support",
        dataset_version="1",
        traces=[Trace(application="sourcepilot-ai", case_id="case-1", question="Refunds?")],
    )
    store.save_run(run)
    monkeypatch.setattr(runs, "_store", lambda: store)
    client = TestClient(app)

    listing = client.get("/api/runs", params={"application": "sourcepilot-ai"})
    detail = client.get(f"/api/runs/{run.run_id}")

    assert listing.status_code == 200
    assert listing.json()[0]["dataset_id"] == "support"
    assert detail.status_code == 200
    assert detail.json()["run_id"] == str(run.run_id)


def test_run_api_lists_traces_and_returns_404(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "runs.db")
    run = EvaluationRun(
        application="app",
        dataset_id="dataset",
        dataset_version="1",
        traces=[Trace(application="app", case_id="case-1", question="Hello")],
    )
    store.save_run(run)
    monkeypatch.setattr(runs, "_store", lambda: store)
    client = TestClient(app)

    traces = client.get(f"/api/runs/{run.run_id}/traces")
    missing = client.get("/api/runs/missing")

    assert traces.status_code == 200
    assert traces.json()[0]["case_id"] == "case-1"
    assert missing.status_code == 404


def test_run_api_applies_application_filter_and_limit(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "runs.db")
    for application in ("alpha", "alpha", "beta"):
        store.save_run(
            EvaluationRun(application=application, dataset_id="demo", dataset_version="1")
        )
    monkeypatch.setattr(runs, "_store", lambda: store)

    response = TestClient(app).get("/api/runs", params={"application": "alpha", "limit": 1})

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["application"] == "alpha"


def test_run_api_rejects_invalid_limits() -> None:
    client = TestClient(app)

    for limit in (0, -1, 201):
        response = client.get("/api/runs", params={"limit": limit})
        assert response.status_code == 422
