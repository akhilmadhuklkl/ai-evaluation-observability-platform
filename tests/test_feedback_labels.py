from fastapi.testclient import TestClient

from app.main import app


def test_feedback_labels_endpoint_returns_canonical_values() -> None:
    response = TestClient(app).get("/api/feedback/labels")
    assert response.status_code == 200
    assert [item["value"] for item in response.json()] == [
        "correct", "incorrect", "partially_correct", "unsafe", "needs_review"
    ]
