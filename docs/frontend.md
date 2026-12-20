# Frontend

The primary user interface is a Next.js 16 App Router application in `frontend/`. It uses TypeScript, Tailwind CSS v4, ESLint, and Turbopack. FastAPI remains the backend API and persistence boundary. Run the backend on port `8100` and the dashboard on port `3100` during local development.

## Local setup

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:3100`. Set `NEXT_PUBLIC_API_URL` when the FastAPI API is not running at `http://localhost:8100`.

The Next.js application is the primary interface. The old `/ui/` static page remains only as a temporary backend smoke-test fallback during migration. Streamlit is not used.

The dashboard is branded **TraceLens**. It provides run search, score and trace inspection, baseline comparison, JSON export, backend connectivity status, and human review annotations. Use `python scripts/seed_demo_run.py` to populate a fresh local database with a deterministic run for exploration.

If `NEXT_PUBLIC_API_URL` is not set, the dashboard defaults to `http://localhost:8100`, matching the documented FastAPI development port.

The dashboard displays metric health bars and an attention indicator when any score in the selected run fails. A later iteration will compare a selected candidate directly with a saved baseline through a dedicated comparison endpoint.

The baseline comparison panel is now available from each selected run. It compares metric averages, shows candidate deltas, and marks regressions using the backend regression tolerance rules.
