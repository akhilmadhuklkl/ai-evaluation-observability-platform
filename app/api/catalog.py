"""Read-only catalog endpoints derived from persisted evaluation runs."""

from collections import defaultdict
from typing import Any

from fastapi import APIRouter, Query

from app.api import runs as runs_api
from app.models import FeedbackLabel

router = APIRouter(prefix="/api", tags=["catalog"])


@router.get("/feedback/labels")
def list_feedback_labels() -> list[dict[str, str]]:
    """Return the canonical labels accepted by the human feedback API."""

    return [
        {"value": label.value, "label": label.value.replace("_", " ").title()}
        for label in FeedbackLabel
    ]


@router.get("/applications")
def list_applications(limit: int = Query(default=50, ge=1, le=200)) -> list[dict[str, Any]]:
    """List applications that have at least one persisted evaluation run."""

    runs = runs_api._store().list_runs(limit=200)
    grouped: dict[str, list] = defaultdict(list)
    for run in runs:
        grouped[run.application].append(run)
    return [
        {"application": name, "run_count": len(items), "latest_run_id": str(items[0].run_id)}
        for name, items in list(sorted(grouped.items()))[:limit]
    ]


@router.get("/datasets")
def list_datasets(limit: int = Query(default=50, ge=1, le=200)) -> list[dict[str, Any]]:
    """List dataset/version combinations observed in persisted evaluation runs."""

    runs = runs_api._store().list_runs(limit=200)
    grouped: dict[tuple[str, str], list] = defaultdict(list)
    for run in runs:
        grouped[(run.dataset_id, run.dataset_version)].append(run)
    return [
        {
            "dataset_id": dataset_id,
            "version": version,
            "run_count": len(items),
            "latest_run_id": str(items[0].run_id),
        }
        for (dataset_id, version), items in list(sorted(grouped.items()))[:limit]
    ]


@router.get("/regressions/{candidate_id}/{baseline_id}")
def list_regressions(
    candidate_id: str,
    baseline_id: str,
    tolerance: float = Query(default=0.0, ge=0),
) -> list[dict[str, Any]]:
    """Return regression results for a candidate versus a baseline run."""

    from app.api.runs import compare_run_to_baseline

    return [result.model_dump(mode="json") for result in compare_run_to_baseline(
        candidate_id, baseline_id, tolerance
    )]
