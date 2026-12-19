from fastapi.testclient import TestClient

from app.main import app


def test_custom_ui_is_served_by_fastapi() -> None:
    response = TestClient(app).get("/ui/")

    assert response.status_code == 200
    assert "AI Evaluation Observatory" in response.text
    assert "streamlit" not in response.text.lower()


def test_custom_ui_assets_are_served() -> None:
    client = TestClient(app)

    styles = client.get("/ui/styles.css")
    script = client.get("/ui/app.js")

    assert styles.status_code == 200
    assert script.status_code == 200
    assert "/api/runs" in script.text
