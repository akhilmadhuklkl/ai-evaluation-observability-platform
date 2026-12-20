from pathlib import Path

from fastapi.testclient import TestClient

from app.api import runs
from app.main import app
from app.models import EvaluationRun, EvaluationScore, Trace
from app.storage import SQLiteTraceStore


def make_run() -> EvaluationRun:
    trace = Trace(application="support", case_id="case-1", question="How?")
    return EvaluationRun(
        application="support",
        dataset_id="helpdesk",
        dataset_version="1.0",
        scores=[
            EvaluationScore(
                metric="correctness",
                value=0.9,
                passed=True,
                evaluator_name="test",
                evaluator_version="1",
            )
        ],
        traces=[trace],
    )


def test_catalog_and_run_detail_endpoints(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "catalog.db")
    run = make_run()
    store.save_run(run)
    monkeypatch.setattr(runs, "_store", lambda: store)

    client = TestClient(app)
    assert client.get("/api/applications").json()[0]["application"] == "support"
    assert client.get("/api/datasets").json()[0]["dataset_id"] == "helpdesk"
    assert len(client.get(f"/api/runs/{run.run_id}/scores").json()) == 1
    assert client.get(f"/api/runs/{run.run_id}/traces/{run.traces[0].trace_id}").status_code == 200


def test_missing_trace_is_not_found(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "catalog.db")
    run = make_run()
    store.save_run(run)
    monkeypatch.setattr(runs, "_store", lambda: store)
    response = TestClient(app).get(f"/api/runs/{run.run_id}/traces/missing")
    assert response.status_code == 404
