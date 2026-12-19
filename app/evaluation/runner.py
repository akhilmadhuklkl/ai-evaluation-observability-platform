"""Execute evaluation datasets against application adapters."""

from app.adapters import AdapterContext, AIApplicationAdapter
from app.models import EvaluationDataset, EvaluationRun


class EvaluationRunnerError(RuntimeError):
    """Raised when an evaluation run cannot be completed."""


class EvaluationRunner:
    """Run every case in a dataset and collect normalized traces."""

    def __init__(self, adapter: AIApplicationAdapter) -> None:
        self.adapter = adapter

    def run(
        self,
        dataset: EvaluationDataset,
        *,
        context: AdapterContext | None = None,
        model_name: str | None = None,
        prompt_version: str | None = None,
        git_commit: str | None = None,
    ) -> EvaluationRun:
        traces = []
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

        return EvaluationRun(
            application=self.adapter.application_name,
            dataset_id=dataset.dataset_id,
            dataset_version=dataset.version,
            traces=traces,
            model_name=model_name,
            prompt_version=prompt_version,
            git_commit=git_commit,
        )
