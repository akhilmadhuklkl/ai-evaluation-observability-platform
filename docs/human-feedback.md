# Human feedback workflow

The dashboard provides a reviewer workflow for adding qualitative annotations to an evaluation run. Open a run from the dashboard, select an evaluation case, choose a label, optionally add a reviewer name and comment, and submit the review. Existing annotations are loaded from the backend and displayed below the form.

Feedback is persisted through the following API routes:

- `GET /api/feedback/labels` returns the canonical label values and display names.
- `POST /api/runs/{run_id}/feedback` creates one annotation.
- `GET /api/runs/{run_id}/feedback` lists annotations for a run.
- `GET /api/runs/{run_id}/feedback/summary` returns total, label, and case counts.
- `GET /api/runs/{run_id}/feedback?case_id={case_id}` filters annotations to one case.

The API validates that the feedback `run_id` matches the URL and rejects annotations for unknown runs. This keeps human review tied to a concrete evaluation run and case.
