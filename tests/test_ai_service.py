from types import SimpleNamespace
from api.services import ai_service

def test_generate_ai_review_successfully(monkeypatch):

    # Simulate a successful Gemini response.
    expected_review = {
        "ai_review": "The code looks good overall.",
        "ai_findings": [
            {
                "title": "Variable scope issue",
                "category": "additional_bug",
                "description": "The variable is not accessible outside its function."
            }
        ]
    }

    fake_response = SimpleNamespace(
        text=ai_service.AIReviewResponse(**expected_review).model_dump_json()
    )

    captured = {}

    # Simulate Gemini's client.
    class FakeClient:

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        class models:

            @staticmethod
            def generate_content(model, contents, config):
                captured["model"] = model
                captured["contents"] = contents
                captured["config"] = config
                return fake_response

    # Replace the API key and Gemini client.
    monkeypatch.setattr(
        ai_service,
        "GEMINI_API_KEY",
        "fake-api-key"
    )

    monkeypatch.setattr(
        ai_service.genai,
        "Client",
        lambda api_key: FakeClient()
    )

    # Call the actual function.
    result = ai_service.generate_ai_review(
        "print('Hello CodeLens')",
        []
    )

    assert result["ai_review"] == expected_review["ai_review"]
    assert result["ai_findings"] == expected_review["ai_findings"]
    assert captured["model"] == ai_service.GEMINI_MODEL
    assert captured["config"].response_mime_type == "application/json"
    assert captured["config"].response_schema == ai_service.AIReviewResponse

    assert "Overall Assessment" in captured["contents"]
    assert "Explanation of Findings" in captured["contents"]
    assert "Suggested Improvements" in captured["contents"]
    assert "Additional Observations" in captured["contents"]


def test_generate_ai_review_without_api_key(monkeypatch):

    monkeypatch.setattr(
        ai_service,
        "GEMINI_API_KEY",
        None
    )

    try:
        ai_service.generate_ai_review(
            "print('Hello CodeLens')",
            []
        )
        assert False, "Expected RuntimeError"

    except RuntimeError as error:
        assert str(error) == "GEMINI_API_KEY is missing from .env"


def test_generate_ai_review_with_empty_response(monkeypatch):

    fake_response = SimpleNamespace(text=None)

    class FakeClient:

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        class models:

            @staticmethod
            def generate_content(model, contents, config):
                return fake_response

    monkeypatch.setattr(
        ai_service,
        "GEMINI_API_KEY",
        "fake-api-key"
    )

    monkeypatch.setattr(
        ai_service.genai,
        "Client",
        lambda api_key: FakeClient()
    )

    try:
        ai_service.generate_ai_review(
            "print('Hello CodeLens')",
            []
        )
        assert False, "Expected RuntimeError"

    except RuntimeError as error:
        assert str(error) == "Gemini returned an empty response."

def test_generate_ai_review_retries_after_server_error(monkeypatch):

    expected_review = {
        "ai_review": "The code looks good overall.",
        "ai_findings": []
    }

    fake_response = SimpleNamespace(
        text=ai_service.AIReviewResponse(**expected_review).model_dump_json()
    )

    attempts = {"count": 0}

    class FakeClient:

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        class models:

            @staticmethod
            def generate_content(model, contents, config):
                attempts["count"] += 1

                if attempts["count"] == 1:
                    raise ai_service.ServerError(
                        503,
                        {"message": "Service temporarily unavailable"}
                    )

                return fake_response

    monkeypatch.setattr(
        ai_service,
        "GEMINI_API_KEY",
        "fake-api-key"
    )

    monkeypatch.setattr(
        ai_service.genai,
        "Client",
        lambda api_key: FakeClient()
    )

    monkeypatch.setattr(
        ai_service.time,
        "sleep",
        lambda seconds: None
    )

    result = ai_service.generate_ai_review(
        "print('Hello CodeLens')",
        []
    )

    assert attempts["count"] == 2
    assert result["ai_review"] == expected_review["ai_review"]
    assert result["ai_findings"] == []

def test_generate_ai_review_fails_after_max_retries(monkeypatch):

    attempts = {"count": 0}

    class FakeClient:

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        class models:

            @staticmethod
            def generate_content(model, contents, config):
                attempts["count"] += 1

                raise ai_service.ServerError(
                    503,
                    {"message": "Service temporarily unavailable"}
                )

    monkeypatch.setattr(
        ai_service,
        "GEMINI_API_KEY",
        "fake-api-key"
    )

    monkeypatch.setattr(
        ai_service.genai,
        "Client",
        lambda api_key: FakeClient()
    )

    monkeypatch.setattr(
        ai_service.time,
        "sleep",
        lambda seconds: None
    )

    try:
        ai_service.generate_ai_review(
            "print('Hello CodeLens')",
            []
        )
        assert False, "Expected ServerError"

    except ai_service.ServerError:
        assert attempts["count"] == 3
