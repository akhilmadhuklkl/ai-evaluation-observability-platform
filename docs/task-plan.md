# Sequential Task Plan

This is the reconstructed source of truth for the implementation sequence. The original numbered chat list was not stored in the repository, so this plan is reconstructed from the changelog, roadmap, tests, and Git history.

## Completed implementation sequence

1. Create repository foundation and project documentation.
2. Define requirements, scope, constraints, and success criteria.
3. Define architecture, service boundaries, and integration targets.
4. Add typed domain models and validation tests.
5. Add project configuration, quality tooling, and environment defaults.
6. Implement the JSONL dataset loader and smoke dataset.
7. Define the application adapter protocol and fake adapter.
8. Implement the evaluation runner, registry, CLI, and JSON reports.
9. Add response normalization and trace-event construction.
10. Implement the SourcePilot HTTP adapter.
11. Implement the Tool-Calling Assistant adapter.
12. Expand CLI adapter, URL, conversation, and authentication options.
13. Add run metadata, timestamps, Git commit capture, and execution metadata.
14. Implement the correctness evaluator.
15. Implement the groundedness evaluator.
16. Implement the citation evaluator.
17. Implement the safety evaluator.
18. Implement the tool-use evaluator.
19. Add latency, token, and estimated-cost metrics.
20. Connect evaluators and operational metrics to every run.
21. Add Markdown reports and failed-case summaries.
22. Add baseline save/load and trusted-run support.
23. Add baseline comparison, regression tolerances, and quality gates.
24. Add the optional Phoenix exporter.
25. Add SQLite persistence for runs, traces, and scores.
26. Add the FastAPI run, trace, comparison, health, and feedback APIs.
27. Add the custom UI foundation and migrate the primary UI to Next.js 16.
28. Add dashboard metrics, comparison views, human feedback, CORS, and local run tooling.
29. Add the optional Langfuse exporter and integrate it with the evaluation runner.
30. Add dashboard polish, JSON export, search, CI, environment documentation, and regression coverage.

## Current synchronization point

Tasks 1–30 are complete in the repository. Deployment remains explicitly out of scope. The next work should be a deliberately chosen post-MVP enhancement, not another ad-hoc task or duplicate roadmap item.

## Recommended next milestone

31. Refactor the compressed dashboard page into maintainable components, then add richer run-health badges and a proper overview screen.
