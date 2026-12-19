from pathlib import Path

from app.models import EvaluationRun, EvaluationScore, Trace
from app.storage import SQLiteTraceStore


def sample_run() -> EvaluationRun:
    return EvaluationRun(
        application="sourcepilot-ai",
        dataset_id="support",
        dataset_version="1.0",
        traces=[Trace(application="sourcepilot-ai", case_id="case-1", question="Refunds?")],
        scores=[
            EvaluationScore(
                case_id="case-1",
                metric="correctness",
                value=1.0,
                passed=True,
                evaluator_name="test",
                evaluator_version="1",
            )
        ],
    )


def test_sqlite_store_round_trips_complete_run(tmp_path: Path) -> None:
    store = SQLiteTraceStore(tmp_path / "evaluation.db")
    run = sample_run()

    store.save_run(run)
    loaded = store.get_run(str(run.run_id))

    assert loaded is not None
    assert loaded.application == "sourcepilot-ai"
    assert loaded.traces[0].case_id == "case-1"
    assert loaded.scores[0].metric == "correctness"


def test_sqlite_store_lists_recent_runs_and_filters_application(tmp_path: Path) -> None:
    store = SQLiteTraceStore(tmp_path / "evaluation.db")
    first = sample_run()
    second = sample_run().model_copy(update={"application": "tool-calling-assistant"})
    store.save_run(first)
    store.save_run(second)

    assert len(store.list_runs()) == 2
    assert len(store.list_runs(application="sourcepilot-ai")) == 1


def test_sqlite_store_returns_none_for_unknown_run(tmp_path: Path) -> None:
    store = SQLiteTraceStore(tmp_path / "evaluation.db")

    assert store.get_run("missing") is None
