import subprocess
import sys
from pathlib import Path


def run_gate(tmp_path: Path, threshold: str) -> subprocess.CompletedProcess[str]:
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
            str(tmp_path / "run.json"),
            "--fail-under",
            threshold,
        ],
        capture_output=True,
        text=True,
    )


def test_cli_quality_gate_exit_codes(tmp_path: Path) -> None:
    passing = run_gate(tmp_path / "passing", "tool_use=0.9")
    failing = run_gate(tmp_path / "failing", "correctness=0.9")

    assert passing.returncode == 0
    assert failing.returncode == 1
    assert "QUALITY GATE FAILED" in failing.stdout
