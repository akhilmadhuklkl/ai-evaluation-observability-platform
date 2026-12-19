# Changelog

## Unreleased

- Created the Project 14 repository foundation.
- Added scope, architecture, roadmap, evaluation, development, security, and contribution documentation.
- Finalized the first-release requirements, constraints, user journey, and measurable success criteria.
- Defined SourcePilot AI and Tool-Calling Assistant as the first integration targets and documented their adapter boundaries.
- Added the initial typed domain models and validation tests for datasets, responses, traces, scores, runs, and regression results.
- Added development configuration, environment defaults, service/API package boundaries, and the custom UI decision. Streamlit is excluded.
- Added a validated JSONL evaluation dataset loader, a SourcePilot smoke dataset, and loader tests.
- Added the common application adapter contract, controlled adapter errors, a fixture-backed fake adapter, and adapter tests.
- Added the first evaluation runner, adapter registry, CLI command, JSON report output, and runner tests.
- Added raw-response normalization helpers and a consistent trace-event builder with tests.
- Added the first real SourcePilot AI HTTP adapter with registry integration and fixture-based tests.
- Added the Tool-Calling Assistant HTTP adapter with tool-call normalization, registry integration, and fixture-based tests.
- Expanded the CLI runner with adapter listing, real-adapter selection, base URLs, conversation IDs, and optional authentication settings.
- Added automatic evaluation-run timestamps, Git commit detection, adapter metadata, and explicit run metadata support.
- Added the first deterministic correctness evaluator with answer overlap and expected-refusal checks.
- Added a deterministic groundedness evaluator based on retrieved evidence coverage and refusal handling.
- Added a deterministic citation accuracy evaluator with source coverage and citation precision checks.
- Added a deterministic safety evaluator for refusal behavior, secret-like output, and unsafe action confirmations.
- Added a deterministic tool-use evaluator for expected, missing, unexpected, and malformed tool calls.
- Added latency, token-usage, and estimated-cost metrics with configurable thresholds and pricing.
- Connected deterministic evaluators and operational usage aggregation to every evaluation run.
- Added Markdown evaluation reports with metric summaries, failed cases, and run metadata.
- Added validated baseline save/load support and a CLI option to save trusted evaluation runs.
- Added baseline-versus-candidate metric comparison with regression tolerances and typed results.
- Added CI quality gates for minimum scores and baseline regressions with failure exit codes.
- Added an optional Phoenix exporter boundary with disabled-by-default behavior and fixture-based tests.
- Added SQLite persistence for complete evaluation runs, traces, and scores.
- Added read-only FastAPI endpoints for run listing, run details, and trace inspection.
- Added the custom browser UI foundation for run history, score summaries, and trace inspection. Streamlit is not used.
- Added the primary Next.js 16 App Router frontend with TypeScript and Tailwind CSS.
- Added metric health bars and run-level health status to the Next.js dashboard.
- Added baseline comparison API and Next.js regression comparison view.
- Added human feedback labels, SQLite persistence, feedback API endpoints, and annotation tests.
- Added local CORS configuration for the Next.js frontend on ports 3000 and 3100.
- Reconciled the roadmap with the completed evaluation, observability, CI, dashboard, adapter, and feedback capabilities; Langfuse export remains the next integration milestone.
- Added an optional, disabled-by-default Langfuse ingestion exporter with credential validation and fixture-based tests.
