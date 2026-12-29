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


def test_review_works_when_gemini_is_unavailable(monkeypatch):

    def simulate_gemini_failure(code, findings):
        raise RuntimeError("Gemini temporarily unavailable")

    monkeypatch.setattr(
        "api.server.generate_ai_review",
        simulate_gemini_failure
    )

    response = client.post(
        "/review",
        json={
            "code": "print('Hello CodeLens')"
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert "findings" in result
    assert result["ai_review"] is None
    assert result["ai_review_status"] == "unavailable"
    assert result["ai_review_message"] is not None

def test_whitespace_only_code_submission():
    response = client.post(
        "/review",
        json={"code": "   \n\t  "}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Code cannot be empty."

def test_oversized_code_submission():
    response = client.post(
        "/review",
        json={"code": "a" * 100_001}
    )

    assert response.status_code == 422

def test_missing_code_field():
    response = client.post("/review", json={})

    assert response.status_code == 422
    