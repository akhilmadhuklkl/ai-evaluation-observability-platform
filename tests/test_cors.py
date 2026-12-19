from fastapi.testclient import TestClient

from app.main import app


def test_frontend_origin_is_allowed() -> None:
    response = TestClient(app).options(
        "/api/runs",
        headers={
            "Origin": "http://localhost:3100",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3100"


def test_loopback_frontend_origin_is_allowed() -> None:
    response = TestClient(app).options(
        "/api/runs",
        headers={
            "Origin": "http://127.0.0.1:3100",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:3100"
