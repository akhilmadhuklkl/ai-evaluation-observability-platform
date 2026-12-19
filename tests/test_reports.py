import subprocess
import sys
from pathlib import Path

from app.models import EvaluationRun, EvaluationScore, Trace
from app.reports import render_markdown, write_markdown_report


def sample_run() -> EvaluationRun:
    return EvaluationRun(
        application="sourcepilot-ai",
        dataset_id="support",
        dataset_version="1.0",
        git_commit="abc123",
        traces=[Trace(application="sourcepilot-ai", case_id="case-1", question="Refunds?")],
        scores=[
            EvaluationScore(
                case_id="case-1",
                metric="correctness",
                value=1.0,
                passed=True,
                evaluator_name="test",
                evaluator_version="1",
            ),
            EvaluationScore(
                case_id="case-1",
                metric="groundedness",
                value=0.0,
                passed=False,
                explanation="No evidence.",
                evaluator_name="test",
                evaluator_version="1",
            ),
        ],
        metadata={"total_tokens": 42},
    )


def test_render_markdown_contains_summary_and_failures() -> None:
    report = render_markdown(sample_run())

    assert "# Evaluation Report: sourcepilot-ai" in report
    assert "| correctness | 1 | 1 | 100.0% | 1.000 |" in report
    assert "| case-1 | groundedness | 0.000 | No evidence. |" in report
    assert '"total_tokens": 42' in report


def test_write_markdown_report_creates_parent_directory(tmp_path: Path) -> None:
    output = tmp_path / "reports" / "run.md"

    path = write_markdown_report(sample_run(), output)

    assert path == output
    assert output.exists()
    assert "Evaluation Report" in output.read_text(encoding="utf-8")


def test_cli_writes_human_readable_markdown_report(tmp_path: Path) -> None:
    output = tmp_path / "reports" / "run.json"
    markdown = tmp_path / "reports" / "run.md"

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
            "--markdown-output",
            str(markdown),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    content = markdown.read_text(encoding="utf-8")
    assert content.startswith("# Evaluation Report:")
    assert "## Metric Summary" in content
    assert "## Failed Cases" in content
