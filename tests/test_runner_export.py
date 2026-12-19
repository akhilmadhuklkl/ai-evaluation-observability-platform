from app.adapters.fake import FakeApplicationAdapter
from app.datasets import load_jsonl_dataset
from app.evaluation import EvaluationRunner


class RecordingExporter:
    def __init__(self) -> None:
        self.traces = []

    def export(self, trace) -> bool:
        self.traces.append(trace)
        return True


def test_runner_exports_each_trace(tmp_path) -> None:
    dataset_path = tmp_path / "cases.jsonl"
    dataset_path.write_text('{"case_id":"one","question":"Hello?"}\n', encoding="utf-8")
    dataset = load_jsonl_dataset(dataset_path, dataset_id="demo", version="1")
    exporter = RecordingExporter()

    run = EvaluationRunner(FakeApplicationAdapter(), exporters=[exporter]).run(dataset)

    assert len(run.traces) == 1
    assert exporter.traces == run.traces
