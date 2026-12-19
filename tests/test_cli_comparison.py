import subprocess
import sys
from pathlib import Path


def run_cli(output: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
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
            *extra,
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def test_cli_compares_candidate_to_baseline(tmp_path: Path) -> None:
    baseline = tmp_path / "baseline.json"
    baseline_output = tmp_path / "baseline-run.json"
    candidate_output = tmp_path / "candidate-run.json"
    run_cli(baseline_output, "--save-baseline", str(baseline))

    result = run_cli(candidate_output, "--baseline", str(baseline))

    assert "Evaluation completed" in result.stdout
