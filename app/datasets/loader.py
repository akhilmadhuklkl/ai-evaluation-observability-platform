"""Load versioned evaluation cases from JSONL files."""

import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from app.models import EvaluationCase, EvaluationDataset


class DatasetLoadError(ValueError):
    """Raised when a dataset cannot be parsed or validated."""


def _read_line(line: str, line_number: int, path: Path) -> dict[str, Any]:
    try:
        value = json.loads(line)
    except json.JSONDecodeError as exc:
        raise DatasetLoadError(f"{path}:{line_number}: invalid JSON: {exc.msg}") from exc

    if not isinstance(value, dict):
        raise DatasetLoadError(f"{path}:{line_number}: each JSONL record must be an object")
    return value


def load_jsonl_dataset(
    path: str | Path,
    *,
    dataset_id: str,
    version: str,
    description: str = "",
) -> EvaluationDataset:
    """Load and validate one evaluation case per non-empty line."""

    dataset_path = Path(path)
    if not dataset_path.exists():
        raise DatasetLoadError(f"dataset file does not exist: {dataset_path}")
    if not dataset_path.is_file():
        raise DatasetLoadError(f"dataset path is not a file: {dataset_path}")

    cases: list[EvaluationCase] = []
    with dataset_path.open("r", encoding="utf-8") as dataset_file:
        for line_number, raw_line in enumerate(dataset_file, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            record = _read_line(line, line_number, dataset_path)
            try:
                cases.append(EvaluationCase.model_validate(record))
            except ValidationError as exc:
                raise DatasetLoadError(
                    f"{dataset_path}:{line_number}: invalid evaluation case: {exc.errors()}"
                ) from exc

    if not cases:
        raise DatasetLoadError(f"dataset contains no evaluation cases: {dataset_path}")

    try:
        return EvaluationDataset(
            dataset_id=dataset_id,
            version=version,
            description=description,
            cases=cases,
        )
    except ValidationError as exc:
        message = f"invalid dataset metadata or duplicate cases: {exc.errors()}"
        raise DatasetLoadError(message) from exc
