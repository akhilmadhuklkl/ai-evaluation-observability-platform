"""SQLite persistence for evaluation runs, traces, and scores."""

import sqlite3
from pathlib import Path

from app.models import EvaluationRun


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

    def list_runs(self, *, application: str | None = None, limit: int = 50) -> list[EvaluationRun]:
        """List recent runs, optionally filtered by application."""

        query = "SELECT payload FROM evaluation_runs"
        parameters: tuple[object, ...] = ()
        if application:
            query += " WHERE application = ?"
            parameters = (application,)
        query += " ORDER BY started_at DESC LIMIT ?"
        parameters += (limit,)
        with self._connect() as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [EvaluationRun.model_validate_json(row["payload"]) for row in rows]
