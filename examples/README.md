# Practical examples

These examples are intentionally small and reproducible. Run the offline examples first; they use the fake adapter and do not require a cloud API, model key, or observability service.

## 1. Run an offline evaluation

```powershell
python scripts/run_evaluation.py `
  --adapter fake `
  --dataset datasets/synthetic_comprehensive.jsonl `
  --dataset-id synthetic-comprehensive `
  --version 1.0 `
  --output reports/synthetic.json `
  --markdown-output reports/synthetic.md
```

## 2. Seed the dashboard

```powershell
python scripts/seed_demo_run.py
```

Start the backend and frontend from the setup guide, then click **Refresh runs** at `http://localhost:3100`.

## 3. Save and compare a baseline

```powershell
python scripts/run_evaluation.py --adapter fake --dataset datasets/sourcepilot_smoke.jsonl --dataset-id smoke --version 1.0 --save-baseline baselines/smoke.json
python scripts/run_evaluation.py --adapter fake --dataset datasets/sourcepilot_smoke.jsonl --dataset-id smoke --version 1.0 --baseline baselines/smoke.json --ci
```

Add `--fail-under correctness=0.80` to enforce a minimum score in CI.

## 4. Use the local Ollama judge

Start Ollama and pull a local model as described in [the Ollama guide](../docs/ollama.md), then construct `OllamaJudgeProvider` and pass it to `LLMJudge`. This is optional and remains local; the deterministic judge is preferred for stable CI.

## 5. Connect an application adapter

Use `--adapter sourcepilot --base-url http://localhost:8001` or `--adapter tool-calling --base-url http://localhost:8000`. See [the external provider guide](../docs/external-providers.md) for authentication and privacy rules.

## 6. Export traces

Construct a `CompositeTraceExporter` with `PhoenixExporter` and/or `LangfuseExporter`. Wrap a remote exporter in `RetryingTraceExporter` when bounded retries are appropriate. Exported traces are redacted at the boundary.
