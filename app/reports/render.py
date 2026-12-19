"""Render evaluation runs as human-readable Markdown reports."""

from pathlib import Path

from app.models import EvaluationRun


def render_markdown(run: EvaluationRun) -> str:
    """Render a compact report suitable for a pull request or CI artifact."""

    lines = [
        f"# Evaluation Report: {run.application}",
        "",
        f"- Run ID: `{run.run_id}`",
        f"- Dataset: `{run.dataset_id}` (`{run.dataset_version}`)",
        f"- Git commit: `{run.git_commit or 'unknown'}`",
        f"- Model: `{run.model_name or 'unknown'}`",
        f"- Prompt version: `{run.prompt_version or 'unknown'}`",
        f"- Cases: `{len(run.traces)}`",
        "",
        "## Metrics",
        "",
        "| Metric | Cases | Passed | Pass rate | Average score |",
        "|---|---:|---:|---:|---:|",
    ]
    metric_names = sorted({score.metric for score in run.scores})
    for metric in metric_names:
        scores = [score for score in run.scores if score.metric == metric]
        passed = sum(score.passed for score in scores)
        average = sum(score.value for score in scores) / len(scores)
        pass_rate = passed / len(scores)
        lines.append(f"| {metric} | {len(scores)} | {passed} | {pass_rate:.1%} | {average:.3f} |")

    lines.extend(["", "## Failed cases", ""])
    failures = [score for score in run.scores if not score.passed]
    if not failures:
        lines.append("No failed evaluations.")
    else:
        lines.extend(["| Case | Metric | Score | Explanation |", "|---|---|---:|---|"])
        for score in failures:
            explanation = score.explanation.replace("|", "\\|")
            lines.append(
                f"| {score.case_id or 'unknown'} | {score.metric} | "
                f"{score.value:.3f} | {explanation} |"
            )

    lines.extend(["", "## Run metadata", "", "```json"])
    import json

    lines.append(json.dumps(run.metadata, indent=2, sort_keys=True))
    lines.extend(["```", ""])
    return "\n".join(lines)


def write_markdown_report(run: EvaluationRun, path: str | Path) -> Path:
    """Write a Markdown report and return its resolved path."""

    report_path = Path(path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_markdown(run), encoding="utf-8")
    return report_path
