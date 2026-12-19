from pathlib import Path

from fastapi.testclient import TestClient

from app.api import runs
from app.main import app
from app.models import EvaluationRun, HumanFeedback
from app.storage import SQLiteTraceStore


def test_feedback_round_trip_in_sqlite(tmp_path: Path) -> None:
    store = SQLiteTraceStore(tmp_path / "feedback.db")
    run = EvaluationRun(application="app", dataset_id="data", dataset_version="1")
    feedback = HumanFeedback(
        run_id=run.run_id,
        case_id="case-1",
        label="incorrect",
        comment="Wrong answer",
    )

    store.save_run(run)
    store.save_feedback(feedback)
    loaded = store.list_feedback(str(run.run_id))

    assert len(loaded) == 1
    assert loaded[0].label.value == "incorrect"
    assert loaded[0].comment == "Wrong answer"


def test_feedback_api_creates_and_lists_annotations(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "feedback.db")
    run = EvaluationRun(application="app", dataset_id="data", dataset_version="1")
    store.save_run(run)
    monkeypatch.setattr(runs, "_store", lambda: store)
    client = TestClient(app)

    payload = {
        "run_id": str(run.run_id),
        "case_id": "case-1",
        "label": "needs_review",
        "comment": "Check citation",
    }
    created = client.post(f"/api/runs/{run.run_id}/feedback", json=payload)
    listed = client.get(f"/api/runs/{run.run_id}/feedback", params={"case_id": "case-1"})

    assert created.status_code == 201
    assert created.json()["label"] == "needs_review"
    assert listed.status_code == 200
    assert listed.json()[0]["comment"] == "Check citation"


def test_feedback_api_rejects_mismatched_run_id(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "feedback.db")
    run = EvaluationRun(application="app", dataset_id="data", dataset_version="1")
    store.save_run(run)
    monkeypatch.setattr(runs, "_store", lambda: store)

    payload = {
        "run_id": "00000000-0000-0000-0000-000000000001",
        "case_id": "case-1",
        "label": "incorrect",
    }
    response = TestClient(app).post(f"/api/runs/{run.run_id}/feedback", json=payload)

    assert response.status_code == 400
    assert "does not match URL" in response.json()["detail"]


def test_feedback_api_rejects_unknown_run(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "feedback.db")
    monkeypatch.setattr(runs, "_store", lambda: store)
    run_id = "00000000-0000-0000-0000-000000000002"

    response = TestClient(app).post(
        f"/api/runs/{run_id}/feedback",
        json={"run_id": run_id, "case_id": "case-1", "label": "needs_review"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Evaluation run not found"


def test_feedback_api_lists_unknown_run_as_not_found(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "feedback.db")
    monkeypatch.setattr(runs, "_store", lambda: store)

    response = TestClient(app).get(
        "/api/runs/00000000-0000-0000-0000-000000000003/feedback"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Evaluation run not found"


def test_feedback_api_filters_annotations_by_case(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "feedback.db")
    run = EvaluationRun(application="app", dataset_id="data", dataset_version="1")
    store.save_run(run)
    store.save_feedback(HumanFeedback(run_id=run.run_id, case_id="case-1", label="correct"))
    store.save_feedback(HumanFeedback(run_id=run.run_id, case_id="case-2", label="incorrect"))
    monkeypatch.setattr(runs, "_store", lambda: store)

    response = TestClient(app).get(
        f"/api/runs/{run.run_id}/feedback", params={"case_id": "case-2"}
    )

    assert response.status_code == 200
    assert [item["case_id"] for item in response.json()] == ["case-2"]
