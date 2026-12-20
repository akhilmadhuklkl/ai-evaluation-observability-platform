from pathlib import Path

from fastapi.testclient import TestClient

from app.api import runs
from app.main import app
from app.models import EvaluationRun
from app.storage import SQLiteTraceStore


def test_run_store_supports_offset_pagination(tmp_path: Path) -> None:
    store = SQLiteTraceStore(tmp_path / "pagination.db")
    saved = [
        EvaluationRun(application="demo", dataset_id=f"data-{i}", dataset_version="1")
        for i in range(3)
    ]
    for run in saved:
        store.save_run(run)
    assert len(store.list_runs(limit=2, offset=0)) == 2
    assert len(store.list_runs(limit=2, offset=2)) == 1


def test_run_api_accepts_offset(tmp_path: Path, monkeypatch) -> None:
    store = SQLiteTraceStore(tmp_path / "pagination.db")
    for i in range(3):
        store.save_run(
            EvaluationRun(application="demo", dataset_id=f"data-{i}", dataset_version="1")
        )
    monkeypatch.setattr(runs, "_store", lambda: store)
    response = TestClient(app).get("/api/runs?limit=1&offset=1")
    assert response.status_code == 200
    assert len(response.json()) == 1
