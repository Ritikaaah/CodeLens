from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from api.analyzers.static_analyzer import analyze_file
from api.services.ai_service import generate_ai_review


app = FastAPI(
    title="CodeLens API",
    description="AI-powered code review backend",
    version="1.0.0"
)


class CodeRequest(BaseModel):
    code: str


@app.get("/")
def home():
    return {
        "message": "Welcome to CodeLens!",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/review")
def review_code(request: CodeRequest):

    if not request.code.strip():
        raise HTTPException(
            status_code=400,
            detail="Code cannot be empty."
        )

    temp_path = None

    try:
        # Create a temporary Python file for analysis.
        with NamedTemporaryFile(
            mode="w",
            suffix=".py",
            encoding="utf-8",
            delete=False
        ) as temp_file:
            temp_file.write(request.code)
            temp_path = Path(temp_file.name)

        # Run the existing Ruff + Bandit analysis engine.
        result = analyze_file(temp_path)

        # Generate an AI explanation using Gemini.
        ai_review = generate_ai_review(
            request.code,
            result["findings"]
        )

        # Add the AI review to the final report.
        result["filename"] = "submitted_code.py"
        result["ai_review"] = ai_review

        return result

    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Code analysis failed."
        )

    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
