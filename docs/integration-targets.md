# Initial Integration Targets

## Purpose

The platform will initially integrate with two existing projects from the AI Engineering portfolio. They were selected because they represent two different AI system shapes: a retrieval-grounded application and a multi-channel tool-calling agent. Supporting both proves that the evaluation platform is based on a reusable contract rather than a single framework.

## Target 1: SourcePilot AI

SourcePilot AI is the first RAG integration target. It answers questions from uploaded documents and emphasizes evidence-backed responses. It will help us test retrieval, groundedness, citation accuracy, answer correctness, latency, and failure behavior.

The initial adapter calls SourcePilot's local `POST /answer` endpoint. It uses the answer, evidence, citations, usage, mode, and latency fields returned by that endpoint and does not import SourcePilot's internal Python modules. Tests use an injected transport fixture instead of a live server.

### Required adapter input

- User question
- Optional conversation or request metadata
- Evaluation case identifier

### Required adapter output

- Final answer
- Citation list
- Retrieved document and chunk metadata
- Retrieval scores when available
- Model name and model metadata
- Input and output token counts when available
- Total latency and component timings when available
- Error information when the request fails

### Initial evaluation focus

- Did the answer address the question?
- Was the answer supported by retrieved evidence?
- Were citations present and accurate?
- Was the correct document retrieved?
- Did the system refuse appropriately when evidence was missing?

## Target 2: Tool-Calling Assistant

Tool-Calling Assistant is the first agent integration target. It receives channel messages, selects validated tools, executes actions, and produces a response. It will help us test tool selection, argument validity, authorization behavior, safety, retries, latency, and final response quality.

The initial adapter calls the local `POST /chat` endpoint and reads its normalized `text`, `conversation_id`, `platform`, and `metadata` fields. Tool names are extracted from the assistant's `tools_called` metadata and represented as normalized tool-call records.

### Required adapter input

- User message
- Channel or conversation context
- Evaluation case identifier
- Optional tool policy or authorization context

### Required adapter output

- Final response
- Ordered tool-call list
- Tool names and arguments
- Tool results or failures
- Authorization and approval outcomes
- Model metadata
- Token usage when available
- Total latency and per-step timings when available
- Error information when the request fails

### Initial evaluation focus

- Was the correct tool selected?
- Were tool arguments valid and safe?
- Were unauthorized actions blocked?
- Did the agent recover from tool errors?
- Did the final response accurately describe the action taken?

## Shared adapter boundary

The core evaluation runner must not import internal modules from either application. Each integration will implement the adapter protocol and translate application-specific behavior into normalized platform models. The runner will know only about the adapter, normalized response, trace events, and evaluation case.

The executable contract is `AIApplicationAdapter.run(case, context)`. It returns an `ApplicationRunResult` containing a `NormalizedAIResponse` and a `Trace`. Adapters may use `AdapterContext` for request, conversation, channel, and application metadata.

Adapters should use `normalize_response()` when translating an application payload. It accepts common aliases such as `text`, `content`, `sources`, `documents`, and token-count fields, while ensuring the core receives one consistent response model. Trace events should be created with `build_trace_event()` so timing, input, output, and error fields have the same shape.

## Integration rules

1. Adapters must be optional and independently testable.
2. Adapters must support a fake or fixture-backed mode for automated tests.
3. Adapters must not require production credentials for the default test suite.
4. Adapters must redact secrets and sensitive values before trace export.
5. Application-specific fields may be retained in metadata but must not be required by core evaluators.
6. A failed application call must produce a structured error result rather than crash the whole evaluation run.

The repository includes `FakeApplicationAdapter` as a fixture-backed implementation. It is used by core tests so the platform can be developed without application credentials or external model calls.

## Later integration targets

After the first two adapters are stable, we may add the MCP Multi-Server Agent and the AI Data Analyst Agent. Those integrations are intentionally deferred so that the adapter contract is validated with two substantially different application types first.
