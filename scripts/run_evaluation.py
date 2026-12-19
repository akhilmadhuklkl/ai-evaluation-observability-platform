"""Run an evaluation dataset from the command line."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.adapters.registry import create_adapter
from app.datasets import load_jsonl_dataset
from app.evaluation import EvaluationRunner


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run an AI application evaluation dataset")
    parser.add_argument("--adapter", default="fake", help="registered application adapter")
    parser.add_argument("--dataset", required=True, type=Path, help="path to a JSONL dataset")
    parser.add_argument("--dataset-id", required=True, help="stable dataset identifier")
    parser.add_argument("--version", required=True, help="dataset version")
    parser.add_argument("--description", default="", help="dataset description")
    parser.add_argument("--model-name", default=None)
    parser.add_argument("--prompt-version", default=None)
    parser.add_argument("--git-commit", default=None)
    parser.add_argument("--output", required=True, type=Path, help="JSON report output path")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    dataset = load_jsonl_dataset(
        args.dataset,
        dataset_id=args.dataset_id,
        version=args.version,
        description=args.description,
    )
    run = EvaluationRunner(create_adapter(args.adapter)).run(
        dataset,
        model_name=args.model_name,
        prompt_version=args.prompt_version,
        git_commit=args.git_commit,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(run.model_dump_json(indent=2), encoding="utf-8")
    print(f"Evaluation completed: {len(run.traces)} cases -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
