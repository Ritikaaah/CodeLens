# CodeLens — AI-Powered Code Reviewer

CodeLens is a local AI-powered Python code review application that helps developers identify potential bugs, security vulnerabilities, and code quality issues.

It combines traditional static analysis tools with Google Gemini to provide structured findings, beginner-friendly explanations, and suggestions for improvement.

## Features

- **Code Analysis:** Submit Python code for automated review.
- **Code Quality Checks:** Detect style issues and potential problems using Ruff.
- **Security Analysis:** Identify potential security vulnerabilities using Bandit.
- **AI-Powered Reviews:** Get contextual explanations and improvement suggestions using Google Gemini.
- **Structured AI Observations:** Receive additional bug, edge-case, and optional improvement observations.
- **Graceful Error Handling:** Static analysis results remain available even when the AI service is temporarily unavailable.
- **Input Validation:** Reject empty submissions and code exceeding the 100,000-character limit.
- **Review Dashboard:** View analysis results through a web-based interface.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Code Quality | Ruff |
| Security Analysis | Bandit |
| AI Integration | Google Gemini |
| Data Validation | Pydantic |
| Testing | Pytest |

## How It Works

1. The user submits Python code through the frontend.
2. FastAPI receives and validates the submission.
3. Ruff and Bandit perform static analysis.
4. Google Gemini generates contextual explanations and additional observations.
5. The backend combines the results into a structured response.
6. The frontend displays the findings and AI review.

## Project Structure

```text
CodeLens/
├── api/
│   ├── analyzers/
│   │   └── static_analyzer.py
│   ├── services/
│   │   └── ai_service.py
│   └── server.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── tests/
├── requirements.txt
├── .env.example
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10 or later
- Git
- A Google Gemini API key

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd CodeLens
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

On Windows Git Bash:

```bash
source venv/Scripts/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=your_configured_gemini_model
```

Keep your `.env` file private. Never commit your API key.

### 5. Start the backend

```bash
uvicorn api.server:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Launch the frontend

- Open the project in Visual Studio Code.
- Install the **Live Server** extension if it isn't already installed.
- Open `frontend/index.html`.
- Right-click and select **Open with Live Server**, or click **Go Live**.

The frontend will open in your browser.

## Running Tests

Run the complete test suite:

```bash
pytest -v
```

The test suite covers API endpoints, input validation, static analysis, and AI service behavior.

## Current Limitations

- Currently focused on Python code.
- Requires an internet connection and a valid Gemini API key for AI-powered reviews.
- Static analysis can still run when Gemini is unavailable.
- Designed for local development rather than production deployment.

## Project Status

Core functionality implemented; automated test suite passing.

## Vision

To build an accessible code review assistant that not only identifies problems but also helps developers understand and improve their code.

## Author

Developed as a learning project while exploring Artificial Intelligence, Software Development, and Cybersecurity.