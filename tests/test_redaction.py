from app.observability.redaction import REDACTED, redact_text, redact_value


def test_redact_text_masks_sensitive_patterns() -> None:
    result = redact_text("api_key=abc123 me@example.com +1 (555) 123-4567 account_id=acct-42")
    assert REDACTED in result
    assert "abc123" not in result
    assert "me@example.com" not in result
    assert "acct-42" not in result


def test_redact_value_recurses_through_payloads() -> None:
    result = redact_value({"nested": ["password: secret", {"email": "person@example.com"}]})
    assert result["nested"][0] == "password: [REDACTED]"
    assert result["nested"][1]["email"] == REDACTED
