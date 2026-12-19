# Security and Privacy

- Never commit API keys, tokens, credentials, or `.env` files.
- Use synthetic or redacted datasets by default.
- Redact email addresses, phone numbers, account IDs, and secrets before trace export.
- Treat retrieved documents and model outputs as untrusted input.
- Require explicit approval for high-risk tool calls.
- Apply access controls before exposing traces in a shared environment.
- Keep local development data separate from production data.
- Document retention and deletion behavior before collecting real user traces.
