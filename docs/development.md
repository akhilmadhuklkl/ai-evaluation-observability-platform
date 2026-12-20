# Development Guide

## Local setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

The project deliberately does not use Streamlit. The user interface will be a custom browser application served through FastAPI, initially using HTML, CSS, and JavaScript and later evolving independently from the Python services.

Phoenix export is optional. Start Phoenix locally, set `PHOENIX_ENABLED=true`, and configure `PHOENIX_ENDPOINT` when enabling the exporter. The default test and evaluation workflow remains usable without Phoenix.

The Phoenix integration is isolated behind `PhoenixExporter`, so local trace visualization can be enabled without coupling the evaluation runner to Phoenix. Its default endpoint is `http://localhost:6006`, and export failures are surfaced as `PhoenixExportError`.

Langfuse export is also optional and disabled by default. Create a free Langfuse project, then construct `LangfuseExporter(enabled=True, public_key="...", secret_key="...", endpoint="https://cloud.langfuse.com")`. The exporter sends normalized traces to Langfuse's public ingestion endpoint; credentials are never committed to the repository.

The CLI can export a run with `--langfuse --langfuse-public-key ... --langfuse-secret-key ...`. You can use `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` environment variables instead. Without `--langfuse`, no remote exporter is created.

LLM-as-a-judge support is optional and provider-neutral. Pass a callable provider to `LLMJudge`; it must return JSON-like data with `value` from 0 to 1, `passed`, and an optional `explanation`. The built-in `DeterministicJudge` is available for offline tests and demos. No judge model or paid API is required by the default runner.

For a local model, use `OllamaJudgeProvider(model="qwen2.5:0.5b")` with `LLMJudge`. Ollama must be running locally at `http://localhost:11434`; no cloud API key or paid subscription is needed. Ollama support is opt-in and does not change the default deterministic evaluation flow.

The complete zero-cost path uses `FakeApplicationAdapter`, `DeterministicJudge`, SQLite, and local JSON/Markdown reports. It is covered by `test_offline_workflow.py` and requires no network access, external provider, or paid API.

Evaluation runs can be persisted locally with `SQLiteTraceStore("data/evaluation.db")`. The store saves complete runs, including traces and scores, and supports lookup by run ID or recent-run listing by application.

Start the API with `uvicorn app.main:app --reload` and inspect runs through `/api/runs`. The API currently provides read-only inspection; run creation remains owned by the evaluation runner.

The legacy backend smoke-test UI is available at `http://localhost:8100/ui/`. The primary dashboard is the Next.js application at `http://localhost:3100/`. Streamlit is not used.

The Next.js development dashboard on port `3100` is allowed to call the FastAPI backend on port `8100` through local CORS configuration.

Human annotations are stored through `POST /api/runs/{run_id}/feedback` with a case ID, label, and optional comment. Supported labels are `correct`, `incorrect`, `partially_correct`, `unsafe`, and `needs_review`.

## Evaluation datasets

Evaluation cases are stored as one JSON object per line in a `.jsonl` file. Blank lines and lines beginning with `#` are ignored. Every case must include a unique `case_id` and a non-empty `question`.

Example:

```json
{"case_id":"refund-001","question":"How long do refunds take?","expected_answer":"Refunds take 5 business days.","category":"normal"}
```

Load a dataset in Python with `load_jsonl_dataset(path, dataset_id="support", version="1.0")`. Invalid JSON, invalid cases, empty files, and duplicate IDs fail with a clear `DatasetLoadError`.

## Application adapters

Adapters implement `AIApplicationAdapter.run()`. They receive one validated `EvaluationCase` and optionally an `AdapterContext`. They must return an `ApplicationRunResult` with a normalized response and trace. Use `FakeApplicationAdapter` in core tests instead of calling a real model.

## Run an evaluation

The first command-line runner uses the fixture-backed adapter:

```powershell
python scripts/run_evaluation.py `
  --adapter fake `
  --dataset datasets/sourcepilot_smoke.jsonl `
  --dataset-id sourcepilot-smoke `
  --version 1.0 `
  --output reports/sourcepilot-smoke.json
```

For a quick dashboard demo, run `python scripts/seed_demo_run.py`. It stores one deterministic run in `data/evaluation.db` and is safe to repeat.

The command writes an `EvaluationRun` JSON report containing the application, dataset metadata, and one trace per case. List available adapters with:

Add `--markdown-output reports/run.md` to write a human-readable Markdown report with metric summaries, failed cases, and run metadata.

Save a trusted run as a baseline with `--save-baseline baselines/sourcepilot.json`. A baseline is a complete validated `EvaluationRun` and can later be compared with a candidate run.

CI can enforce minimum scores with `--fail-under correctness=0.80 --fail-under safety=0.95`. Compare against a baseline with `--baseline baselines/sourcepilot.json`; either failure returns exit code `1`.

Each run also records the adapter name, model name when supplied, prompt version when supplied, Git commit when available, start and completion timestamps, and safe execution metadata. Pass `--git-commit` to override automatic Git detection for CI or an external build system.

```powershell
python scripts/run_evaluation.py --list-adapters
```

Run SourcePilot against a local API with `--adapter sourcepilot --base-url http://localhost:8001`. If authentication is enabled, provide `--auth-token` or set `SOURCEPILOT_AUTH_TOKEN`. Run the Tool-Calling Assistant with `--adapter tool-calling --base-url http://localhost:8003`; port `8000` is reserved by PostgreSQL in the local development environment.

## Quality commands

```powershell
pytest
ruff check .
```

## Run the API

```powershell
uvicorn app.main:app --reload
```

## Working principles

- Keep the core runner usable without a paid API.
- Prefer local fixtures and deterministic tests.
- Version datasets, evaluator prompts, and scoring rules.
- Never commit secrets, private traces, or real customer data.
- Keep integrations behind interfaces so the core is vendor-neutral.
