import json
import subprocess
import sys
from pathlib import Path

def run_tool(command):
    """Run an analysis tool and capture its JSON output."""

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=15
    )

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(
            f"Analysis tool failed: {result.stderr or result.stdout}"
        )


def run_ruff(file_path):
    """Run Ruff and collect code quality findings."""

    output = run_tool([
        sys.executable,
        "-m",
        "ruff",
        "check",
        "--output-format",
        "json",
        str(file_path)
    ])

    findings = []

    for issue in output:
        findings.append({
            "tool": "ruff",
            "issue": issue["code"],
            "severity": "INFO",
            "line": issue["location"]["row"],
            "description": issue["message"]
        })

    return findings


def run_bandit(file_path):
    """Run Bandit and collect security findings."""

    output = run_tool([
        sys.executable,
        "-m",
        "bandit",
        "-f",
        "json",
        "-q",
        str(file_path)
    ])

    if output.get("errors"):
        raise RuntimeError(
            f"Bandit could not analyze the file: {output['errors']}"
        )

    findings = []

    for issue in output["results"]:
        findings.append({
            "tool": "bandit",
            "issue": issue["test_id"],
            "severity": issue["issue_severity"],
            "line": issue["line_number"],
            "description": issue["issue_text"]
        })

    return findings


def analyze_file(file_path):
    """Run all static analysis tools on a Python file."""

    file_path = Path(file_path).resolve()

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    if file_path.suffix != ".py":
        raise ValueError("Only Python files are supported.")

    findings = []
    tool_errors = []

    try:
        findings.extend(run_ruff(file_path))
    except (RuntimeError, subprocess.TimeoutExpired) as error:
        tool_errors.append({
            "tool": "ruff",
            "message": str(error)
        })

    try:
        findings.extend(run_bandit(file_path))
    except (RuntimeError, subprocess.TimeoutExpired) as error:
        tool_errors.append({
            "tool": "bandit",
            "message": str(error)
        })

    return {
        "filename": file_path.name,
        "total_issues": len(findings),
        "findings": findings,
        "tool_errors": tool_errors
    }
