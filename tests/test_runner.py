from pathlib import Path

import pytest

from app.adapters.fake import FakeApplicationAdapter
from app.datasets import load_jsonl_dataset
from app.evaluation import EvaluationRunner, EvaluationRunnerError
from app.models import EvaluationCase, EvaluationDataset


def test_runner_executes_all_dataset_cases() -> None:
    dataset = EvaluationDataset(
        dataset_id="runner-test",
        version="1",
        cases=[
            EvaluationCase(case_id="one", question="First question"),
            EvaluationCase(case_id="two", question="Second question"),
        ],
    )

    run = EvaluationRunner(FakeApplicationAdapter()).run(
        dataset,
        model_name="fake-model",
        prompt_version="prompt-1",
    )

    assert run.application == "fake-application"
    assert run.dataset_id == "runner-test"
    assert len(run.traces) == 2
    assert run.model_name == "fake-model"
    assert run.metadata["adapter"] == "fake-application"
    assert run.started_at is not None
    assert run.completed_at is not None
    assert run.completed_at >= run.started_at


def test_runner_wraps_adapter_failures() -> None:
    dataset = EvaluationDataset(
        dataset_id="runner-test",
        version="1",
        cases=[EvaluationCase(case_id="one", question="First question")],
    )

    class BrokenAdapter(FakeApplicationAdapter):
        def run(self, case, *, context=None):
            raise RuntimeError("model unavailable")

    with pytest.raises(EvaluationRunnerError, match="model unavailable"):
        EvaluationRunner(BrokenAdapter()).run(dataset)


def test_cli_style_dataset_can_be_loaded_and_run(tmp_path: Path) -> None:
    dataset_path = tmp_path / "cases.jsonl"
    dataset_path.write_text('{"case_id":"one","question":"Hello"}\n', encoding="utf-8")
    dataset = load_jsonl_dataset(dataset_path, dataset_id="cli", version="1")

    run = EvaluationRunner(FakeApplicationAdapter()).run(dataset)

    assert run.traces[0].response is not None


def test_runner_uses_explicit_git_commit_and_metadata() -> None:
    dataset = EvaluationDataset(
        dataset_id="metadata-test",
        version="1",
        cases=[EvaluationCase(case_id="one", question="Hello")],
    )

    run = EvaluationRunner(FakeApplicationAdapter()).run(
        dataset,
        git_commit="abc123",
        metadata={"source": "unit-test"},
    )

    assert run.git_commit == "abc123"
    assert run.metadata["adapter"] == "fake-application"
    assert run.metadata["source"] == "unit-test"
