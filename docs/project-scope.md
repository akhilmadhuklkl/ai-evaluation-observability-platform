# Project Scope

## Objective

Build a reusable quality-control layer for AI applications. A user should be able to run a dataset against an application, inspect what happened, score the result, and determine whether a new version is better or worse.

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

The first release is successful when two existing AI projects can be evaluated through the same interface, produce comparable reports, and fail a CI quality gate when a quality metric falls below its threshold.
