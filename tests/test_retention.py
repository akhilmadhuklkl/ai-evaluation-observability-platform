from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from app.models import EvaluationRun, HumanFeedback
from app.storage import SQLiteTraceStore


def test_retention_purge_removes_old_runs_and_feedback(tmp_path: Path) -> None:
    store = SQLiteTraceStore(tmp_path / "retention.db")
    old = EvaluationRun(
        application="old", dataset_id="data", dataset_version="1",
        started_at=datetime.now(UTC) - timedelta(days=40),
    )
    fresh = EvaluationRun(application="fresh", dataset_id="data", dataset_version="1")
    store.save_run(old)
    store.save_run(fresh)
    store.save_feedback(HumanFeedback(run_id=old.run_id, case_id="one", label="correct"))

    assert store.purge_runs_older_than(retention_days=30) == 1
    assert store.get_run(str(old.run_id)) is None
    assert store.get_run(str(fresh.run_id)) is not None
    assert store.list_feedback(str(old.run_id)) == []


def test_retention_purge_rejects_zero_days(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="at least 1"):
        SQLiteTraceStore(tmp_path / "retention.db").purge_runs_older_than(retention_days=0)
