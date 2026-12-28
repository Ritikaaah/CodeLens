from types import SimpleNamespace
from api.services import ai_service

def test_generate_ai_review_successfully(monkeypatch):

    # Simulate a successful Gemini response.
    expected_review = "The code looks good overall."

    fake_response = SimpleNamespace(
        text=expected_review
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
            def generate_content(model, contents):
                captured["model"] = model
                captured["contents"] = contents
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

    assert result == expected_review
    assert captured["model"] == ai_service.GEMINI_MODEL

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
            def generate_content(model, contents):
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
