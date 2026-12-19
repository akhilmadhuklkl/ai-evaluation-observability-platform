# Development Guide

## Local setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

The project deliberately does not use Streamlit. The user interface will be a custom browser application served through FastAPI, initially using HTML, CSS, and JavaScript and later evolving independently from the Python services.

## Quality commands

```powershell
pytest
ruff check .
```

## Run the API

```powershell
uvicorn app.main:app --reload
```

## Working principles

- Keep the core runner usable without a paid API.
- Prefer local fixtures and deterministic tests.
- Version datasets, evaluator prompts, and scoring rules.
- Never commit secrets, private traces, or real customer data.
- Keep integrations behind interfaces so the core is vendor-neutral.
