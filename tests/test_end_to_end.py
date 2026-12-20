from pathlib import Path

from fastapi.testclient import TestClient

from app.api import runs
from app.main import app, settings
from app.models import EvaluationRun, EvaluationScore, Trace
from app.storage import SQLiteTraceStore


def test_complete_run_inspection_and_feedback_workflow(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(settings, "api_key", "")
    store = SQLiteTraceStore(tmp_path / "e2e.db")
    trace = Trace(application="support", case_id="case-1", question="How long?")
    run = EvaluationRun(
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
    store.save_run(run)
    monkeypatch.setattr(runs, "_store", lambda: store)
    client = TestClient(app)

    assert client.get("/api/runs").json()[0]["run_id"] == str(run.run_id)
    assert client.get(f"/api/runs/{run.run_id}/scores").json()[0]["value"] == 0.9
    assert client.get(f"/api/runs/{run.run_id}/traces/{trace.trace_id}").status_code == 200

    feedback = client.post(
        f"/api/runs/{run.run_id}/feedback",
        json={"run_id": str(run.run_id), "case_id": "case-1", "label": "correct"},
    )
    assert feedback.status_code == 201
    summary = client.get(f"/api/runs/{run.run_id}/feedback/summary")
    assert summary.json()["total"] == 1
    assert summary.json()["by_label"] == {"correct": 1}
