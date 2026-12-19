"""Persist and load trusted evaluation baselines."""

from pathlib import Path

from pydantic import ValidationError

from app.models import EvaluationRun


class BaselineLoadError(ValueError):
    """Raised when a baseline file is missing or invalid."""


def save_baseline(run: EvaluationRun, path: str | Path) -> Path:
    """Save a complete evaluation run as a JSON baseline."""

    baseline_path = Path(path)
    baseline_path.parent.mkdir(parents=True, exist_ok=True)
    baseline_path.write_text(run.model_dump_json(indent=2), encoding="utf-8")
    return baseline_path


def load_baseline(path: str | Path) -> EvaluationRun:
    """Load and validate a baseline evaluation run."""

    baseline_path = Path(path)
    if not baseline_path.exists():
        raise BaselineLoadError(f"baseline file does not exist: {baseline_path}")
    try:
        return EvaluationRun.model_validate_json(baseline_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, ValidationError) as exc:
        raise BaselineLoadError(f"invalid baseline file: {baseline_path}") from exc
