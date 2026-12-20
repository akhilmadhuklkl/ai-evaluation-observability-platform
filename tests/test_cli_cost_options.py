import subprocess
import sys


def test_cli_cost_options_emit_cost_scores(tmp_path) -> None:
    output = tmp_path / "cost.json"
    result = subprocess.run(
        [
            sys.executable,
            "scripts/run_evaluation.py",
            "--adapter",
            "fake",
            "--dataset",
            "datasets/sourcepilot_smoke.jsonl",
            "--dataset-id",
            "cost-smoke",
            "--version",
            "1",
            "--output",
            str(output),
            "--max-cost-usd",
            "0.01",
            "--input-cost-per-million",
            "1",
            "--output-cost-per-million",
            "1",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    import json

    report = json.loads(output.read_text(encoding="utf-8"))
    assert any(score["metric"] == "cost" for score in report["scores"])
