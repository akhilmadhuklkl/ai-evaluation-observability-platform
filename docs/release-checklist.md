# Release checklist

Use this checklist before creating a stable local release or publishing the repository.

## Product readiness

- [x] Requirements, architecture, and sequential task plan are documented.
- [x] Backend evaluation, reports, baselines, regression gates, and API are tested.
- [x] Custom Next.js dashboard builds successfully without Streamlit.
- [x] Phoenix, Langfuse, Ollama, authentication, redaction, and retention guidance is documented.
- [ ] Expand the comprehensive synthetic dataset to at least 50 cases.
- [ ] Decide whether retrieval and cost should become first-class score entries before stable release.

## Quality gate

- [x] Run `python -m pytest -q`.
- [x] Run `ruff check .`.
- [x] Run `python -m compileall -q app scripts`.
- [x] Run the offline `--ci` evaluation smoke test.
- [x] Run `npm run lint` from `frontend`.
- [x] Run `npm run build` from `frontend`.
- [x] Confirm the quality-gate record in `docs/quality-gate.md`.

## Security and privacy

- [x] Confirm secrets are absent from tracked files.
- [x] Confirm API-key authentication tests pass when enabled.
- [x] Confirm disallowed CORS origins are not reflected.
- [x] Confirm trace redaction tests pass.
- [x] Confirm retention is disabled by default and destructive purges require an explicit positive window.
- [ ] Review any real integration data before sharing screenshots or examples publicly.

## Repository and release

- [x] README links to setup, adapter, dataset, metric, provider, and example guides.
- [x] Changelog records completed task milestones.
- [ ] Inspect `git status` and remove unintended generated files before tagging.
- [ ] Create and verify a stable local Git tag.
- [ ] Review the public repository contents and links after pushing.
