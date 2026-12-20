# External provider integration guide

External providers are optional integrations behind adapter and exporter boundaries. The core evaluation path can run with the fake adapter, SQLite, deterministic evaluators, and local reports without a cloud account or paid API.

## SourcePilot

Use the SourcePilot adapter for a local or remote HTTP answer service:

```powershell
python scripts/run_evaluation.py `
  --adapter sourcepilot `
  --base-url http://localhost:8001 `
  --auth-token $env:SOURCEPILOT_AUTH_TOKEN `
  --dataset datasets/sourcepilot_smoke.jsonl
```

The adapter sends `POST /answer` with `question`, `limit`, and optional conversation context. It normalizes the answer, citations, retrieved evidence, usage, model mode, and latency into platform models. Use `SOURCEPILOT_AUTH_TOKEN` instead of putting a token in a committed command or file.

## Tool-Calling Assistant

Use the tool-calling adapter against a local service:

```powershell
python scripts/run_evaluation.py `
  --adapter tool-calling `
  --base-url http://localhost:8003 `
  --dataset datasets/synthetic_comprehensive.jsonl
```

It sends `POST /chat` with a message and conversation ID, then normalizes the response text and tool metadata into response and tool-call trace events.

## Langfuse export

Langfuse export is opt-in. Pass `--langfuse` and provide `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY`, or pass the CLI flags directly. Credentials are used only by the CLI exporter and must never be placed in `frontend/.env.local` or any `NEXT_PUBLIC_*` variable.

## Operational rules

Use timeouts, keep integrations behind interfaces, and test HTTP adapters with injected transports. Provider errors should be visible as controlled failures and should not silently alter local evaluation scores. Redaction is applied at trace-export boundaries; nevertheless, avoid sending real customer data unless the provider and retention policy have been approved.

## Live smoke test

After starting an approved local service, run one case through the real adapter:

```powershell
python scripts/smoke_adapter.py --adapter sourcepilot --base-url http://localhost:8001 --auth-token $env:SOURCEPILOT_AUTH_TOKEN
python scripts/smoke_adapter.py --adapter tool-calling --base-url http://localhost:8003
```

The command prints only adapter identity, whether an answer exists, the trace ID, and event count. It does not print tokens or the full response. CI should continue using injected-transport tests because live services are intentionally optional. The Tool-Calling Assistant smoke test was verified successfully on `http://127.0.0.1:8003/chat`. SourcePilot was reachable on `http://127.0.0.1:8001`, but its `/answer` endpoint returned `503` because its Qdrant vector store was unavailable; start Qdrant before rerunning that smoke test. Port `8000` is reserved by the local PostgreSQL service and is not used for Tool-Calling verification.
