from fastapi.testclient import TestClient

from app.main import app, settings
from app.observability.redaction import REDACTED, redact_text


def test_disallowed_frontend_origin_is_not_reflected() -> None:
    response = TestClient(app).options(
        "/api/runs",
        headers={
            "Origin": "https://malicious.example",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.headers.get("access-control-allow-origin") != "https://malicious.example"


def test_authentication_does_not_echo_supplied_secret(monkeypatch) -> None:
    monkeypatch.setattr(settings, "api_key", "server-secret")
    response = TestClient(app).get("/api/runs", headers={"X-API-Key": "attacker-input"})
    assert response.status_code == 401
    assert "attacker-input" not in response.text
    assert "server-secret" not in response.text


def test_redaction_masks_secrets_in_nested_text() -> None:
    value = redact_text(
        "Authorization api_key=abc123, password=hunter2, email=person@example.com "
        "phone +1 (555) 123-4567"
    )
    assert value.count(REDACTED) >= 4
    for secret in ("abc123", "hunter2", "person@example.com", "123-4567"):
        assert secret not in value
