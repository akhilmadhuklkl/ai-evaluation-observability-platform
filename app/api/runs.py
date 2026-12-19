"""Read-only API endpoints for persisted evaluation runs and traces."""

from fastapi import APIRouter, HTTPException, Query

from app.models import EvaluationRun
from app.storage import SQLiteTraceStore

router = APIRouter(prefix="/api/runs", tags=["evaluation-runs"])


def _store() -> SQLiteTraceStore:
    return SQLiteTraceStore("data/evaluation.db")


@router.get("", response_model=list[EvaluationRun])
def list_runs(
    application: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
) -> list[EvaluationRun]:
    return _store().list_runs(application=application, limit=limit)


@router.get("/{run_id}", response_model=EvaluationRun)
def get_run(run_id: str) -> EvaluationRun:
    run = _store().get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    return run


@router.get("/{run_id}/traces")
def list_traces(run_id: str) -> list[dict[str, object]]:
    run = _store().get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    return [trace.model_dump(mode="json") for trace in run.traces]
