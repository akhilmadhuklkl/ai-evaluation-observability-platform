# AI Evaluation & Observability Platform

[![CI](https://github.com/akhilmadhuklkl/ai-evaluation-observability-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/akhilmadhuklkl/ai-evaluation-observability-platform/actions/workflows/ci.yml)

A local-first, vendor-neutral platform for evaluating and observing AI applications. It connects to existing projects, collects traces, measures answer quality, detects regressions, and enforces quality gates in CI.

## Why this project exists

AI applications can produce plausible answers while still retrieving the wrong evidence, selecting the wrong tool, leaking information, or becoming slower and more expensive. This project makes those behaviors measurable.

## Included capabilities

- Common adapters for RAG, agent, and tool-calling applications
- Trace and span collection using OpenTelemetry/OpenInference-compatible concepts
- Correctness, groundedness, citation, safety, retrieval, and tool-use evaluations
- Latency, token, and estimated cost tracking
- Evaluation datasets and repeatable experiment runs
- Run-to-run regression comparison
- CI quality gates
- Phoenix and Langfuse export support
- Local-first operation with SQLite and Ollama; external APIs are optional
- Custom browser UI built with Next.js 16 App Router, TypeScript, Tailwind CSS, ESLint, and Turbopack; Streamlit is not used

## Project status

🚧 Local development phase — the evaluation, observability, regression, feedback, security, and dashboard foundations are implemented and tested. Deployment is intentionally out of scope for the current milestone. See the [success-criteria review](docs/success-criteria-review.md) for remaining release gaps.

## Documentation

- [Project scope](docs/project-scope.md)
- [Requirements and success definition](docs/requirements.md)
- [Initial integration targets](docs/integration-targets.md)
- [Architecture](docs/architecture.md)
- [Roadmap](docs/roadmap.md)
- [Original 74-task status](docs/original-task-status.md)
- [Evaluation strategy](docs/evaluation-strategy.md)
- [Development guide](docs/development.md)
- [Local setup guide](docs/setup.md)
- [Application adapter guide](docs/adapters.md)
- [Evaluation dataset guide](docs/datasets.md)
- [Evaluation metric guide](docs/metrics.md)
- [Phoenix integration guide](docs/phoenix.md)
- [Ollama local judge guide](docs/ollama.md)
- [External provider integration guide](docs/external-providers.md)
- [Practical examples](examples/README.md)
- [Success criteria review](docs/success-criteria-review.md)
- [Quality gate record](docs/quality-gate.md)
- [Release checklist](docs/release-checklist.md)
- [Repository review](docs/repository-review.md)
- [Public publication review](docs/publication-review.md)
- [Legacy backend UI notes](app/ui/README.md)
- [Frontend guide](docs/frontend.md)
- [Sample evaluation dataset](datasets/sourcepilot_smoke.jsonl)
- [Development guide](docs/development.md)
- [Security and privacy](docs/security.md)
- [Contributing](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

## Local quick start

From PowerShell, prepare the optional local configuration files:

```powershell
Copy-Item .env.example .env
Copy-Item frontend\.env.example frontend\.env.local
```

Start the backend in one terminal:

```powershell
cd "D:\My AI Engineering Projects\ai-evaluation-observability-platform"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8100
```

Start the Next.js dashboard in a second terminal:

```powershell
cd "D:\My AI Engineering Projects\ai-evaluation-observability-platform\frontend"
npm run dev -- --hostname 0.0.0.0 --port 3100
```

Open [http://localhost:3100](http://localhost:3100). The FastAPI health check is available at [http://localhost:8100/health](http://localhost:8100/health). Do not add trailing backslashes to PowerShell commands.

For prerequisites, environment variables, authentication, verification, and troubleshooting, read the [local setup guide](docs/setup.md).

## Automated quality checks

Every push to `master` and every pull request runs the backend test suite and Ruff checks, followed by the frontend ESLint and production build checks.

To populate a fresh local dashboard with a deterministic demo run, execute `python scripts/seed_demo_run.py` from the repository root and click **Refresh runs** in the dashboard. This uses the fixture adapter only; it does not call an external model or require an API key. Use `--database path/to/demo.db` or `--dataset path/to/cases.jsonl` to override the defaults.

## Design principle

Use an existing open-source observability backend for trace storage and visualization where practical. Build the reusable evaluation, adapter, regression, and CI layers ourselves.

## Core workflow

1. Create a versioned JSONL dataset.
2. Select an adapter and run the CLI evaluation.
3. Review JSON/Markdown reports and persist the run in SQLite.
4. Inspect scores and traces in the Next.js dashboard.
5. Compare a candidate with a baseline and enforce thresholds in CI.

The default path uses the fake adapter, deterministic evaluators, SQLite, and local reports. It requires no paid subscription, cloud model, or mandatory API key.

## API and dashboard

The FastAPI API exposes runs, scores, traces, applications, datasets, regression results, human feedback, authentication, and health checks. The custom Next.js dashboard provides overview metrics, charts, filters, run details, trace details, comparisons, exports, and human review. Streamlit is not used.

## License

MIT. See [LICENSE](LICENSE).
