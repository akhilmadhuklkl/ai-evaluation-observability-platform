"""Read-only API endpoints for persisted evaluation runs and traces."""

from fastapi import APIRouter, HTTPException, Query

from app.evaluation import compare_runs
from app.models import EvaluationRun, EvaluationScore, HumanFeedback, RegressionResult
from app.storage import SQLiteTraceStore

router = APIRouter(prefix="/api/runs", tags=["evaluation-runs"])




def _store() -> SQLiteTraceStore:
    return SQLiteTraceStore("data/evaluation.db")


@router.post("/{run_id}/feedback", response_model=HumanFeedback, status_code=201)
def create_feedback(run_id: str, feedback: HumanFeedback) -> HumanFeedback:
    if str(feedback.run_id) != run_id:
        raise HTTPException(status_code=400, detail="Feedback run_id does not match URL")
    if _store().get_run(run_id) is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    _store().save_feedback(feedback)
    return feedback


@router.get("/{run_id}/feedback", response_model=list[HumanFeedback])
def list_feedback(run_id: str, case_id: str | None = None) -> list[HumanFeedback]:
    if _store().get_run(run_id) is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    return _store().list_feedback(run_id, case_id=case_id)


@router.get("/{run_id}/feedback/summary")
def feedback_summary(run_id: str) -> dict[str, object]:
    """Return aggregate human-feedback counts for one evaluation run."""

    if _store().get_run(run_id) is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    feedback = _store().list_feedback(run_id)
    by_label: dict[str, int] = {}
    by_case: dict[str, int] = {}
    for item in feedback:
        by_label[item.label.value] = by_label.get(item.label.value, 0) + 1
        by_case[item.case_id] = by_case.get(item.case_id, 0) + 1
    return {"run_id": run_id, "total": len(feedback), "by_label": by_label, "by_case": by_case}


@router.get("", response_model=list[EvaluationRun])
def list_runs(
    application: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[EvaluationRun]:
    return _store().list_runs(application=application, limit=limit, offset=offset)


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


@router.get("/{run_id}/scores", response_model=list[EvaluationScore])
def list_scores(run_id: str) -> list[EvaluationScore]:
    """Return the metric scores recorded for one evaluation run."""

    run = _store().get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    return run.scores


@router.get("/{run_id}/traces/{trace_id}")
def get_trace(run_id: str, trace_id: str) -> dict[str, object]:
    """Return one trace belonging to an evaluation run."""

    run = _store().get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    trace = next((item for item in run.traces if str(item.trace_id) == trace_id), None)
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace.model_dump(mode="json")


@router.get("/{candidate_id}/compare/{baseline_id}")
def compare_run_to_baseline(
    candidate_id: str,
    baseline_id: str,
    tolerance: float = Query(default=0.0, ge=0),
 ) -> list[RegressionResult]:
    candidate = _store().get_run(candidate_id)
    baseline = _store().get_run(baseline_id)
    if candidate is None or baseline is None:
        raise HTTPException(status_code=404, detail="Candidate or baseline run not found")
    try:
        results = compare_runs(baseline, candidate, tolerance=tolerance)
        return results
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
