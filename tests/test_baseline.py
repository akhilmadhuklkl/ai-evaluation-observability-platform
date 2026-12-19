import subprocess
import sys
from pathlib import Path

import pytest

from app.evaluation import BaselineLoadError, load_baseline, save_baseline
from app.models import EvaluationRun


def sample_run() -> EvaluationRun:
    return EvaluationRun(
        application="fake-application",
        dataset_id="support",
        dataset_version="1.0",
        git_commit="abc123",
        metadata={"baseline": True},
    )


def test_save_and_load_baseline(tmp_path: Path) -> None:
    path = save_baseline(sample_run(), tmp_path / "baselines" / "support.json")

    loaded = load_baseline(path)

    assert loaded.application == "fake-application"
    assert loaded.dataset_version == "1.0"
    assert loaded.metadata["baseline"] is True


def test_load_baseline_rejects_missing_file(tmp_path: Path) -> None:
    with pytest.raises(BaselineLoadError, match="does not exist"):
        load_baseline(tmp_path / "missing.json")


def test_load_baseline_rejects_invalid_json(tmp_path: Path) -> None:
    path = tmp_path / "invalid.json"
    path.write_text("not json", encoding="utf-8")

    with pytest.raises(BaselineLoadError, match="invalid baseline"):
        load_baseline(path)


def test_cli_saves_reloadable_baseline(tmp_path: Path) -> None:
    output = tmp_path / "run.json"
    baseline = tmp_path / "trusted.json"
    subprocess.run(
        [
            sys.executable,
            "scripts/run_evaluation.py",
            "--adapter",
            "fake",
            "--dataset",
            "datasets/synthetic_comprehensive.jsonl",
            "--dataset-id",
            "synthetic-comprehensive",
            "--version",
            "1.0",
            "--output",
            str(output),
            "--save-baseline",
            str(baseline),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    loaded = load_baseline(baseline)
    assert loaded.dataset_id == "synthetic-comprehensive"
    assert loaded.scores
    assert loaded.traces
