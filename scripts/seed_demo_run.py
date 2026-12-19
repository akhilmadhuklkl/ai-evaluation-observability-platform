"""Create a deterministic local run so the dashboard is immediately explorable."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.adapters.fake import FakeApplicationAdapter
from app.datasets import load_jsonl_dataset
from app.evaluation import EvaluationRunner
from app.storage import SQLiteTraceStore


def main() -> int:
    dataset = load_jsonl_dataset(
        "datasets/sourcepilot_smoke.jsonl",
        dataset_id="sourcepilot-smoke",
        version="1.0",
        description="Deterministic local dashboard demo",
    )
    run = EvaluationRunner(FakeApplicationAdapter(answer="This is a local demo response.")).run(
        dataset,
        model_name="local-demo",
        prompt_version="demo-1",
        metadata={"demo": True},
    )
    SQLiteTraceStore("data/evaluation.db").save_run(run)
    print(f"Demo run saved: {run.run_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
