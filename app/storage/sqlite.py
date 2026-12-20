"""SQLite persistence for evaluation runs, traces, and scores."""

import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

from app.models import EvaluationRun, HumanFeedback


class SQLiteTraceStore:
    """Persist complete evaluation runs in a local SQLite database."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS evaluation_runs (
                    run_id TEXT PRIMARY KEY,
                    application TEXT NOT NULL,
                    dataset_id TEXT NOT NULL,
                    dataset_version TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    payload TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_runs_application ON evaluation_runs(application);
                CREATE INDEX IF NOT EXISTS idx_runs_dataset ON evaluation_runs(dataset_id);
                CREATE INDEX IF NOT EXISTS idx_runs_started_at ON evaluation_runs(started_at DESC);
                CREATE TABLE IF NOT EXISTS human_feedback (
                    feedback_id TEXT PRIMARY KEY,
                    run_id TEXT NOT NULL,
                    case_id TEXT NOT NULL,
                    label TEXT NOT NULL,
                    reviewer TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    payload TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_feedback_run ON human_feedback(run_id);
                """
            )

    def save_run(self, run: EvaluationRun) -> None:
        """Insert or replace a complete evaluation run."""

        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO evaluation_runs
                    (run_id, application, dataset_id, dataset_version, started_at, payload)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    str(run.run_id),
                    run.application,
                    run.dataset_id,
                    run.dataset_version,
                    run.started_at.isoformat(),
                    run.model_dump_json(),
                ),
            )

    def get_run(self, run_id: str) -> EvaluationRun | None:
        """Load one run by ID, returning None when it is absent."""

        with self._connect() as connection:
            row = connection.execute(
                "SELECT payload FROM evaluation_runs WHERE run_id = ?", (run_id,)
            ).fetchone()
        return EvaluationRun.model_validate_json(row["payload"]) if row else None

    def list_runs(
        self, *, application: str | None = None, limit: int = 50, offset: int = 0
    ) -> list[EvaluationRun]:
        """List recent runs, optionally filtered by application."""

        query = "SELECT payload FROM evaluation_runs"
        parameters: tuple[object, ...] = ()
        if application:
            query += " WHERE application = ?"
            parameters = (application,)
        query += " ORDER BY started_at DESC LIMIT ? OFFSET ?"
        parameters += (limit, offset)
        with self._connect() as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [EvaluationRun.model_validate_json(row["payload"]) for row in rows]

    def save_feedback(self, feedback: HumanFeedback) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO human_feedback
                    (feedback_id, run_id, case_id, label, reviewer, created_at, payload)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(feedback.feedback_id), str(feedback.run_id), feedback.case_id,
                    feedback.label.value, feedback.reviewer, feedback.created_at.isoformat(),
                    feedback.model_dump_json(),
                ),
            )

    def list_feedback(self, run_id: str, *, case_id: str | None = None) -> list[HumanFeedback]:
        query = "SELECT payload FROM human_feedback WHERE run_id = ?"
        parameters: tuple[object, ...] = (run_id,)
        if case_id:
            query += " AND case_id = ?"
            parameters += (case_id,)
        query += " ORDER BY created_at DESC"
        with self._connect() as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [HumanFeedback.model_validate_json(row["payload"]) for row in rows]

    def purge_runs_older_than(self, *, retention_days: int, now: datetime | None = None) -> int:
        """Delete runs and feedback older than the retention window.

        A zero-day value is rejected so callers cannot accidentally purge all data.
        """

        if retention_days < 1:
            raise ValueError("retention_days must be at least 1 for a purge")
        reference = now or datetime.now(UTC)
        cutoff = (reference - timedelta(days=retention_days)).isoformat()
        with self._connect() as connection:
            run_ids = connection.execute(
                "SELECT run_id FROM evaluation_runs WHERE started_at < ?", (cutoff,)
            ).fetchall()
            ids = [row["run_id"] for row in run_ids]
            if ids:
                placeholders = ", ".join("?" for _ in ids)
                connection.execute(
                    f"DELETE FROM human_feedback WHERE run_id IN ({placeholders})", ids
                )
                connection.execute(
                    f"DELETE FROM evaluation_runs WHERE run_id IN ({placeholders})", ids
                )
            return len(ids)
