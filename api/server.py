from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from api.analyzers.static_analyzer import analyze_file
from api.services.ai_service import generate_ai_review
from fastapi.middleware.cors import CORSMiddleware
import logging


app = FastAPI(
    title="CodeLens API",
    description="AI-powered code review backend",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CodeRequest(BaseModel):
    code: str = Field(max_length=100_000)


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
        try:
            ai_response = generate_ai_review(request.code, result["findings"])
            ai_review = ai_response["ai_review"]
            ai_findings = ai_response["ai_findings"]

            ai_review_status = "completed"
            ai_review_message = None

        except Exception:
            logging.exception("Gemini AI review unavailable")

            ai_review = None
            ai_findings = []
            ai_review_status = "unavailable"

            ai_review_message = (
                "Gemini is temporarily unavailable. "
                "Your static analysis results are still available. "
                "Please try again shortly."
            )

        # Add the AI review to the final report.
        result["filename"] = "submitted_code.py"
        result["ai_review"] = ai_review
        result["ai_findings"] = ai_findings
        result["ai_review_status"] = ai_review_status
        result["ai_review_message"] = ai_review_message

        return result


    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        logging.exception("CodeLens review failed")

        raise HTTPException(
            status_code=500,
            detail="Code analysis failed."
        )

    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
