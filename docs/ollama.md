# Ollama local judge guide

Ollama is an optional local provider for LLM-as-a-judge evaluations. It runs the judge model on the developer's machine, so the default deterministic workflow remains free, offline, and independent of cloud API keys.

## Install and run Ollama

Install Ollama from its official distribution, start the local service, and pull a model:

```powershell
ollama pull qwen2.5:0.5b
```

The provider expects Ollama at `http://localhost:11434` and calls `POST /api/generate`. The model, endpoint, and timeout are configurable:

```python
from app.evaluation.judge import LLMJudge
from app.evaluation.ollama import OllamaJudgeProvider

judge = LLMJudge(
    OllamaJudgeProvider(
        model="qwen2.5:0.5b",
        endpoint="http://localhost:11434",
    )
)
```

## Response contract

The provider requests `format=json` and `stream=false`. Ollama must return a JSON object containing `value` from `0` to `1`, `passed` as a boolean, and optionally `explanation`. Invalid JSON, missing fields, HTTP errors, and out-of-range values raise a controlled `OllamaProviderError` or `LLMJudgeError`.

Do not send private customer data or secrets to a local model without an appropriate privacy review. Ollama is optional: `DeterministicJudge` is the recommended fixture for tests and CI, and no model is contacted by the default offline workflow.

## Verification without Ollama

The provider accepts an injected transport for deterministic tests:

```powershell
python -m pytest -q tests/test_ollama.py tests/test_judge.py
```

These tests validate request formatting, JSON parsing, and malformed-response handling without requiring Ollama or a network connection.
