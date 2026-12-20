# Phoenix integration guide

Phoenix is an optional local trace backend. The platform always keeps its normalized trace in SQLite and can export a redacted OTLP/HTTP representation to Phoenix when enabled. Evaluation scores do not depend on Phoenix being available.

## Configuration

The defaults target a local Phoenix instance:

```env
PHOENIX_ENABLED=false
PHOENIX_ENDPOINT=http://localhost:6006
```

Enable the exporter in the integration that constructs `PhoenixExporter`:

```python
from app.observability import PhoenixExporter

exporter = PhoenixExporter(
    endpoint="http://localhost:6006",
    enabled=True,
)
exporter.export(trace)
```

The exporter sends `POST /v1/traces` using an OTLP-style `resourceSpans` payload. The resource identifies the application, and the span includes the trace ID, correlation ID, case ID, question, timing, and a normalized trace event containing the response and event data.

## Privacy and failures

Redaction runs while building the normalized export payload, masking API keys, passwords, tokens, email addresses, phone numbers, account IDs, and private-document markers before export. Do not place secrets or real customer data in traces.

If Phoenix is disabled, `export()` returns `False` without making a request. HTTP failures raise `PhoenixExportError`; callers can wrap the exporter with `RetryingTraceExporter` when bounded retries are appropriate. A Phoenix outage must not change the local evaluation result.

## Verification

The Phoenix tests use an injected transport and never require a running Phoenix server:

```powershell
python -m pytest -q tests/test_phoenix.py
```

This validates disabled behavior, normalized payload structure, OTLP resource spans, trace IDs, and event export.
