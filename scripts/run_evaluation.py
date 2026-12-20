"""Run an evaluation dataset from the command line."""

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.adapters import AdapterContext
from app.adapters.registry import ADAPTER_FACTORIES, create_adapter
from app.datasets import load_jsonl_dataset
from app.evaluation import (
    EvaluationRunner,
    check_minimum_scores,
    check_regressions,
    compare_runs,
    load_baseline,
    save_baseline,
)
from app.observability import LangfuseExporter
from app.reports import write_markdown_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run an AI application evaluation dataset")
    parser.add_argument("--adapter", default="fake", help="registered application adapter")
    parser.add_argument("--list-adapters", action="store_true", help="list adapters and exit")
    parser.add_argument(
        "--ci", action="store_true", help="run in CI mode with a default JSON artifact"
    )
    parser.add_argument("--base-url", default=None, help="target application base URL")
    parser.add_argument("--auth-token", default=None, help="optional SourcePilot bearer token")
    parser.add_argument("--conversation-id", default=None, help="conversation ID for chat adapters")
    parser.add_argument("--dataset", type=Path, help="path to a JSONL dataset")
    parser.add_argument("--dataset-id", help="stable dataset identifier")
    parser.add_argument("--version", help="dataset version")
    parser.add_argument("--description", default="", help="dataset description")
    parser.add_argument("--model-name", default=None)
    parser.add_argument("--prompt-version", default=None)
    parser.add_argument("--git-commit", default=None)
    parser.add_argument("--output", type=Path, help="JSON report output path")
    parser.add_argument("--markdown-output", type=Path, help="optional Markdown report output path")
    parser.add_argument(
        "--save-baseline",
        type=Path,
        help="optional path to save this run as a baseline",
    )
    parser.add_argument("--baseline", type=Path, help="optional baseline to compare against")
    parser.add_argument("--regression-tolerance", type=float, default=0.0)
    parser.add_argument("--max-cost-usd", type=float, default=None)
    parser.add_argument("--input-cost-per-million", type=float, default=0.0)
    parser.add_argument("--output-cost-per-million", type=float, default=0.0)
    parser.add_argument("--fail-under", action="append", default=[], metavar="METRIC=VALUE")
    parser.add_argument("--langfuse", action="store_true", help="export traces to Langfuse")
    parser.add_argument("--langfuse-public-key", default=None)
    parser.add_argument("--langfuse-secret-key", default=None)
    parser.add_argument("--langfuse-endpoint", default="https://cloud.langfuse.com")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.list_adapters:
        for name in sorted(ADAPTER_FACTORIES):
            print(name)
        return 0
    if args.ci and args.output is None:
        args.output = Path("reports/ci-evaluation.json")
    missing = [
        name
        for name in ("dataset", "dataset_id", "version", "output")
        if getattr(args, name) is None
    ]
    if missing:
        formatted = ", ".join("--" + name.replace("_", "-") for name in missing)
        parser.error(f"missing required arguments: {formatted}")
    dataset = load_jsonl_dataset(
        args.dataset,
        dataset_id=args.dataset_id,
        version=args.version,
        description=args.description,
    )
    adapter_options = {}
    if args.base_url:
        adapter_options["base_url"] = args.base_url
    if args.auth_token and args.adapter == "sourcepilot":
        adapter_options["auth_token"] = args.auth_token
    elif args.adapter == "sourcepilot":
        adapter_options["auth_token"] = os.getenv("SOURCEPILOT_AUTH_TOKEN")
    exporters = []
    if args.langfuse:
        exporters.append(
            LangfuseExporter(
                endpoint=args.langfuse_endpoint,
                public_key=args.langfuse_public_key or os.getenv("LANGFUSE_PUBLIC_KEY", ""),
                secret_key=args.langfuse_secret_key or os.getenv("LANGFUSE_SECRET_KEY", ""),
                enabled=True,
            )
        )
    run = EvaluationRunner(
        create_adapter(args.adapter, **adapter_options), exporters=exporters
    ).run(
        dataset,
        context=AdapterContext(conversation_id=args.conversation_id),
        model_name=args.model_name,
        prompt_version=args.prompt_version,
        git_commit=args.git_commit,
        metadata={
            "cli": True,
            **({"adapter_base_url": args.base_url} if args.base_url else {}),
            **({"max_cost_usd": args.max_cost_usd} if args.max_cost_usd is not None else {}),
            "input_cost_per_million": args.input_cost_per_million,
            "output_cost_per_million": args.output_cost_per_million,
        },
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(run.model_dump_json(indent=2), encoding="utf-8")
    if args.markdown_output:
        write_markdown_report(run, args.markdown_output)
    if args.save_baseline:
        save_baseline(run, args.save_baseline)
    failures: list[str] = []
    thresholds: dict[str, float] = {}
    for item in args.fail_under:
        try:
            metric, value = item.split("=", 1)
            thresholds[metric] = float(value)
        except ValueError as exc:
            raise SystemExit(f"Invalid --fail-under value: {item}; expected METRIC=VALUE") from exc
    if thresholds:
        failures.extend(check_minimum_scores(run, thresholds).failures)
    if args.baseline:
        comparisons = compare_runs(
            load_baseline(args.baseline), run, tolerance=args.regression_tolerance
        )
        failures.extend(check_regressions(comparisons).failures)
    if failures:
        print("QUALITY GATE FAILED")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(f"Evaluation completed: {len(run.traces)} cases -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
