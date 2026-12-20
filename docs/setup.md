# Local setup guide

## Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer
- PowerShell on Windows, or an equivalent shell

## Backend

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env
python -m uvicorn app.main:app --host 0.0.0.0 --port 8100
```

The API is available at `http://localhost:8100`. Check it with `http://localhost:8100/health`.
The default setup uses SQLite and deterministic local fixtures; it does not require a cloud API key.

## Dashboard

In a second terminal:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env.local
npm run dev -- --hostname 0.0.0.0 --port 3100
```

Open `http://localhost:3100`. The browser API URL is configured in `frontend/.env.local` with `NEXT_PUBLIC_API_URL=http://localhost:8100`.

## Optional authentication

Set `AI_PLATFORM_API_KEY` in the root `.env` to protect `/api/*` routes. The frontend must then be extended to send `X-API-Key`; never put this secret in a `NEXT_PUBLIC_*` variable. `/health` remains unauthenticated for health checks.

## Verification

```powershell
python -m pytest -q
ruff check .
cd frontend
npm run lint
npm run build
```

For a deterministic dashboard record, run `python scripts/seed_demo_run.py` from the repository root and click **Refresh runs**.
