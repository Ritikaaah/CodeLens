from fastapi.testclient import TestClient

from api.server import app


client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "Backend is running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_review_endpoint():
    response = client.post(
        "/review",
        json={
            "code": "import os\nprint('Hello CodeLens')"
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert "filename" in result
    assert "total_issues" in result
    assert "findings" in result


def test_empty_code_submission():
    response = client.post(
        "/review",
        json={"code": ""}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Code cannot be empty."
