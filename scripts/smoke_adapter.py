"""Run one live adapter smoke test against a user-supplied local service."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.adapters.registry import create_adapter
from app.models import EvaluationCase


def main() -> int:
    parser = argparse.ArgumentParser(description="Smoke-test a live application adapter")
    parser.add_argument("--adapter", choices=("sourcepilot", "tool-calling"), required=True)
    parser.add_argument("--base-url", required=True, help="local or approved service URL")
    parser.add_argument("--question", default="What are the support hours?")
    parser.add_argument("--auth-token", default=None, help="optional SourcePilot token")
    args = parser.parse_args()
    options = {"base_url": args.base_url}
    if args.adapter == "sourcepilot":
        options["auth_token"] = args.auth_token
    adapter = create_adapter(args.adapter, **options)
    result = adapter.run(EvaluationCase(case_id="live-smoke-001", question=args.question))
    print(json.dumps({"adapter": args.adapter, "application": result.trace.application, "answer_present": bool(result.response.answer.strip()), "trace_id": str(result.trace.trace_id), "event_count": len(result.trace.events)}, indent=2))  # noqa: E501
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
