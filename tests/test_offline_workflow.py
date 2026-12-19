import json

from app.adapters.fake import FakeApplicationAdapter
from app.datasets import load_jsonl_dataset
from app.evaluation import DeterministicJudge, EvaluationRunner, LLMJudge
from app.reports import write_markdown_report
from app.storage import SQLiteTraceStore


def test_complete_workflow_runs_without_external_api(tmp_path) -> None:
    dataset_path = tmp_path / "offline.jsonl"
    dataset_path.write_text(
        json.dumps({"case_id": "case-1", "question": "What is the answer?"}) + "\n",
        encoding="utf-8",
    )
    dataset = load_jsonl_dataset(dataset_path, dataset_id="offline", version="1")
    judge = LLMJudge(DeterministicJudge(value=1.0, explanation="offline fixture"))

    run = EvaluationRunner(FakeApplicationAdapter(answer="Local answer")).run(
        dataset, judge=judge, metadata={"offline": True}
    )
    database = tmp_path / "offline.db"
    SQLiteTraceStore(database).save_run(run)
    report_path = tmp_path / "offline.md"
    write_markdown_report(run, report_path)

    loaded = SQLiteTraceStore(database).get_run(str(run.run_id))
    assert loaded is not None
    assert loaded.metadata["offline"] is True
    assert any(score.metric == "llm_judge" for score in loaded.scores)
    assert "offline" in report_path.read_text(encoding="utf-8")
