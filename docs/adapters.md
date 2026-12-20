# Application adapter guide

Adapters are the boundary between an AI application and the evaluation platform. They let the runner evaluate a RAG system, agent, or tool-calling service without embedding provider-specific logic in the scoring and reporting layers.

## Contract

Implement `AIApplicationAdapter` and provide an `application_name`. The `run()` method receives one validated `EvaluationCase` and an optional `AdapterContext`, then returns an `ApplicationRunResult` containing:

- `NormalizedAIResponse`: the answer, citations, retrieved items, tool calls, model name, token counts, latency, error, and application metadata.
- `Trace`: the case question, application name, correlation ID, response, and ordered `TraceEvent` records.

Call `validate_case()` before making a remote request. Raise `AdapterExecutionError` for a controlled application failure and include the application name and case ID. Do not return provider-specific payloads from an adapter.

## Example

```python
from app.adapters.base import AdapterContext, AIApplicationAdapter, ApplicationRunResult
from app.models import EvaluationCase, NormalizedAIResponse, Trace


class MyAdapter(AIApplicationAdapter):
    application_name = "my-assistant"

    def run(self, case: EvaluationCase, *, context: AdapterContext | None = None) -> ApplicationRunResult:
        self.validate_case(case)
        response = NormalizedAIResponse(answer="...", model_name="local-model")
        trace = Trace(
            application=self.application_name,
            case_id=case.case_id,
            question=case.question,
            response=response,
            correlation_id=context.request_id if context and context.request_id else "generated-id",
        )
        return ApplicationRunResult(response=response, trace=trace)
```

Register the adapter in `app/adapters/registry.py` so the CLI can create it by name. Add unit tests using a fake transport or fixture; the default `FakeApplicationAdapter` demonstrates the no-network pattern. Never commit tokens, private prompts, customer data, or real traces.

## Built-in adapters

- `fake`: deterministic offline fixture for tests and demos.
- `sourcepilot`: HTTP adapter for the SourcePilot integration.
- `tool-calling`: HTTP adapter for the Tool-Calling Assistant integration.

List registered adapters with `python scripts/run_evaluation.py --list-adapters`.
