# Architecture

```text
Evaluation dataset -> Application adapter -> AI application
                                           |        |
                                           v        v
                                      Trace events  Response
                                           \        /
                                            v      v
                                      Evaluators and metrics
                                                |
                                                v
                                  Results, reports, regression gate
                                                |
                                                v
                                  Phoenix / Langfuse exporters
```

## Main components

### Dataset layer

Loads versioned JSONL evaluation cases containing questions, expected behavior, reference answers, sources, categories, and risk levels.

### Adapter layer

Provides a stable interface for calling different applications. An adapter returns a normalized response containing the answer, citations, retrieved items, tool calls, timing, token usage, and metadata.

### Trace layer

Records the important steps of an execution: retrieval, model calls, tool calls, errors, and final response. Sensitive fields must be redacted before export.

### Evaluation layer

Runs deterministic checks first, then optional model-assisted evaluators. Each score includes a value, reason, evaluator version, and timestamp.

### Regression layer

Compares a new run with a baseline and applies configurable thresholds. It produces a human-readable report and a machine-readable exit code.

## Technology direction

Python, FastAPI, Pydantic, SQLite initially, Pytest, Docker Compose, OpenTelemetry-compatible data structures, Phoenix as the first local backend, and Ollama as the default optional local judge.

The interface is a custom web UI served through the FastAPI application. Streamlit is not part of the architecture.
