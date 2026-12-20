from pathlib import Path

from fastapi.testclient import TestClient

from app.api import runs
from app.main import app
from app.models import EvaluationRun, HumanFeedback
from app.storage import SQLiteTraceStore


def test_feedback_summary_aggregates_labels_and_cases(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "feedback-summary.db")
    run = EvaluationRun(application="demo", dataset_id="data", dataset_version="1")
    store.save_run(run)
    store.save_feedback(HumanFeedback(run_id=run.run_id, case_id="one", label="correct"))
    store.save_feedback(HumanFeedback(run_id=run.run_id, case_id="one", label="incorrect"))
    store.save_feedback(HumanFeedback(run_id=run.run_id, case_id="two", label="correct"))
    monkeypatch.setattr(runs, "_store", lambda: store)

    response = TestClient(app).get(f"/api/runs/{run.run_id}/feedback/summary")
    assert response.status_code == 200
    assert response.json()["total"] == 3
    assert response.json()["by_label"] == {"correct": 2, "incorrect": 1}
    assert response.json()["by_case"] == {"one": 2, "two": 1}
