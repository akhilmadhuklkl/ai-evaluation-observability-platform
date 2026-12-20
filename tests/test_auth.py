from fastapi.testclient import TestClient

from app.main import app, settings


def test_api_is_open_when_no_key_is_configured(monkeypatch) -> None:
    monkeypatch.setattr(settings, "api_key", "")
    assert TestClient(app).get("/api/runs").status_code == 200


def test_api_rejects_missing_or_invalid_key(monkeypatch) -> None:
    monkeypatch.setattr(settings, "api_key", "test-secret")
    client = TestClient(app)
    assert client.get("/api/runs").status_code == 401
    assert client.get("/api/runs", headers={"X-API-Key": "wrong"}).status_code == 401


def test_api_accepts_configured_key(monkeypatch) -> None:
    monkeypatch.setattr(settings, "api_key", "test-secret")
    assert TestClient(app).get("/api/runs", headers={"X-API-Key": "test-secret"}).status_code == 200
