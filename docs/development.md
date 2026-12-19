# Development Guide

## Local setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

## Quality commands

```powershell
pytest
ruff check .
```

## Working principles

- Keep the core runner usable without a paid API.
- Prefer local fixtures and deterministic tests.
- Version datasets, evaluator prompts, and scoring rules.
- Never commit secrets, private traces, or real customer data.
- Keep integrations behind interfaces so the core is vendor-neutral.
