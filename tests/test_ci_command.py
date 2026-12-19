import subprocess
import sys
from pathlib import Path


def test_ci_command_uses_default_json_artifact(tmp_path, monkeypatch) -> None:
    repo = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(tmp_path)
    result = subprocess.run(
        [
            sys.executable,
            str(repo / "scripts" / "run_evaluation.py"),
            "--ci",
            "--adapter",
            "fake",
            "--dataset",
            str(repo / "datasets" / "synthetic_comprehensive.jsonl"),
            "--dataset-id",
            "synthetic-comprehensive",
            "--version",
            "1.0",
        ],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert (tmp_path / "reports" / "ci-evaluation.json").exists()
