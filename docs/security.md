# Security and Privacy

- Never commit API keys, tokens, credentials, or `.env` files.
- Use synthetic or redacted datasets by default.
- Redact email addresses, phone numbers, account IDs, and secrets before trace export.
- Treat retrieved documents and model outputs as untrusted input.
- Require explicit approval for high-risk tool calls.
- Apply access controls before exposing traces in a shared environment.
- Keep local development data separate from production data.
- Document retention and deletion behavior before collecting real user traces.

## Configuration and secrets

Copy `.env.example` to `.env` for local backend configuration and copy `frontend/.env.example` to `frontend/.env.local` for the dashboard API URL. Both destination files are ignored by Git.

Never put Langfuse secret keys, API tokens, or other credentials in `NEXT_PUBLIC_*` variables because Next.js exposes those values to the browser. Langfuse credentials are only read by the CLI when the `--langfuse` option is explicitly enabled.

