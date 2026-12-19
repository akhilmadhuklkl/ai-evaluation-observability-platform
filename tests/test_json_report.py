import json
import subprocess
import sys
from pathlib import Path


def test_cli_writes_valid_json_evaluation_report(tmp_path: Path) -> None:
    output = tmp_path / "reports" / "run.json"
    result = subprocess.run(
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
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    report = json.loads(output.read_text(encoding="utf-8"))
    assert "Evaluation completed" in result.stdout
    assert report["dataset_id"] == "synthetic-comprehensive"
    assert report["scores"]
    assert report["traces"]
    assert report["metadata"]["adapter"] == "fake-application"
