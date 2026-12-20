"""Execute evaluation datasets against application adapters."""

import subprocess
from datetime import UTC, datetime

from app.adapters import AdapterContext, AIApplicationAdapter
from app.evaluation.judge import LLMJudge
from app.evaluation.scoring import evaluate_case
from app.models import EvaluationDataset, EvaluationRun, Trace


class TraceExporter:
    def export(self, trace: Trace) -> bool:
        raise NotImplementedError


class EvaluationRunnerError(RuntimeError):
    """Raised when an evaluation run cannot be completed."""


class EvaluationRunner:
    """Run every case in a dataset and collect normalized traces."""

    def __init__(
        self, adapter: AIApplicationAdapter, *, exporters: list[TraceExporter] | None = None
    ) -> None:
        self.adapter = adapter
        self.exporters = exporters or []

    def run(
        self,
        dataset: EvaluationDataset,
        *,
        context: AdapterContext | None = None,
        model_name: str | None = None,
        prompt_version: str | None = None,
        git_commit: str | None = None,
        metadata: dict[str, object] | None = None,
        judge: LLMJudge | None = None,
    ) -> EvaluationRun:
        started_at = datetime.now(UTC)
        resolved_git_commit = git_commit or self._current_git_commit()
        traces = []
        scores = []
        total_input_tokens = 0
        total_output_tokens = 0
        total_latency_ms = 0.0
        for case in dataset.cases:
            try:
                result = self.adapter.run(case, context=context)
            except Exception as exc:
                message = (
                    f"adapter '{self.adapter.application_name}' failed for case "
                    f"'{case.case_id}': {exc}"
                )
                raise EvaluationRunnerError(message) from exc
            traces.append(result.trace)
            for exporter in self.exporters:
                try:
                    exporter.export(result.trace)
                except Exception as exc:
                    raise EvaluationRunnerError(
                        f"trace exporter failed for case '{case.case_id}': {exc}"
                    ) from exc
            case_scores, usage = evaluate_case(
                case,
                result.response,
                max_latency_ms=(metadata or {}).get("max_latency_ms"),
                max_cost_usd=(metadata or {}).get("max_cost_usd"),
                input_cost_per_million=float((metadata or {}).get("input_cost_per_million", 0.0)),
                output_cost_per_million=float((metadata or {}).get("output_cost_per_million", 0.0)),
            )
            if judge is not None:
                case_scores.append(judge.evaluate(case, result.response))
            scores.extend(case_scores)
            total_input_tokens += int(usage["input_tokens"])
            total_output_tokens += int(usage["output_tokens"])
            total_latency_ms += float(usage["latency_ms"])

        return EvaluationRun(
            application=self.adapter.application_name,
            dataset_id=dataset.dataset_id,
            dataset_version=dataset.version,
            scores=scores,
            traces=traces,
            model_name=model_name,
            prompt_version=prompt_version,
            git_commit=resolved_git_commit,
            metadata={
                "adapter": self.adapter.application_name,
                "total_input_tokens": total_input_tokens,
                "total_output_tokens": total_output_tokens,
                "total_tokens": total_input_tokens + total_output_tokens,
                "total_latency_ms": round(total_latency_ms, 2),
                **(metadata or {}),
            },
            started_at=started_at,
            completed_at=datetime.now(UTC),
        )

    @staticmethod
    def _current_git_commit() -> str | None:
        try:
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                capture_output=True,
                check=True,
                text=True,
                timeout=2,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        commit = result.stdout.strip()
        return commit or None
