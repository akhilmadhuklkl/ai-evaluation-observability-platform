# Project Scope

## Objective

Build a reusable, local-first quality-control layer for AI applications. A user should be able to run a versioned dataset against an application, inspect the complete execution trace, score the result, compare it with a baseline, and determine whether a new version is better or worse.

## Product requirements

### Functional requirements

1. The platform must load versioned evaluation cases from a human-readable format.
2. The platform must call applications through a common adapter interface.
3. An adapter must return a normalized answer, citations, retrieved evidence, tool calls, timing, token usage, and metadata where available.
4. The platform must record trace events for retrieval, model calls, tool calls, errors, and final responses.
5. The platform must support deterministic evaluators before optional model-assisted evaluators.
6. The first evaluator set must cover correctness, groundedness, citations, safety, tool use, latency, and estimated cost.
7. Every score must include its value, pass/fail status, explanation, evaluator name, and evaluator version.
8. The platform must persist evaluation runs and traces locally.
9. The platform must compare a new run with a selected baseline.
10. The platform must return a non-zero exit code when configured quality gates fail.
11. The platform must export traces to Phoenix without requiring a paid subscription.
12. The core workflow must work with local models and must not require a paid model API.

### Quality requirements

- Results must be reproducible when the same dataset, application version, evaluator version, and model configuration are used.
- Evaluation failures must be explainable through stored evidence and evaluator reasoning.
- Sensitive values must be redacted before traces leave the local application.
- A new application must be connectable without changing the evaluation runner.
- The project must have automated tests for the core workflow and each evaluator.

## Constraints

- The initial release is local-first and designed for one developer or a small team.
- SQLite is the first persistence layer; a production database is not required for the first release.
- Ollama is the default local judge option; external model APIs are optional.
- Phoenix is the first observability backend; the export boundary must allow Langfuse later.
- The project must avoid storing real customer data in examples or tests.

## Initial integrations

The first integrations are SourcePilot AI and Tool-Calling Assistant. Their adapter contracts and evaluation responsibilities are documented in [Initial Integration Targets](integration-targets.md). The core runner must remain independent of their internal implementation details.

## In scope

- Local evaluation runner
- Application adapter interface
- Structured traces and evaluation results
- Deterministic and model-assisted evaluators
- Regression detection
- Reports and CI exit codes
- Phoenix integration first, Langfuse integration later

## Out of scope for the first release

- Building a general-purpose hosted SaaS product
- Training a foundation model
- Replacing Phoenix or Langfuse completely
- Production multi-tenant billing
- Collecting private production data without explicit consent

## Success criteria

The first release is successful when:

- SourcePilot AI and Tool-Calling Assistant can be evaluated through the same adapter contract.
- A synthetic dataset can be executed from the command line and stored as a run.
- Each run produces trace events and a machine-readable report.
- The report contains correctness, groundedness, citation, safety, tool-use, latency, and cost results.
- A new run can be compared with a baseline run.
- A deliberately degraded application causes a CI quality gate to fail.
- The complete workflow works without a paid subscription or mandatory external API key.
- The documentation explains setup, adapter creation, dataset creation, metrics, privacy, and troubleshooting.
