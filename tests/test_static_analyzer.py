from pathlib import Path
import pytest
from api.analyzers.static_analyzer import (
    analyze_file,
    run_ruff,
    run_bandit
)

SAMPLE_FILE = Path("api/analyzers/sample.py")


def test_analyze_file_returns_report():
    result = analyze_file(SAMPLE_FILE)

    assert isinstance(result, dict)
    assert "filename" in result
    assert "total_issues" in result
    assert "findings" in result


def test_analyzer_detects_issues():
    result = analyze_file(SAMPLE_FILE)

    assert result["total_issues"] > 0
    assert len(result["findings"]) > 0


def test_findings_have_required_fields():
    result = analyze_file(SAMPLE_FILE)

    for finding in result["findings"]:
        assert "tool" in finding
        assert "issue" in finding
        assert "severity" in finding
        assert "line" in finding
        assert "description" in finding


def test_invalid_file_raises_error():
    with pytest.raises(FileNotFoundError):
        analyze_file("does_not_exist.py")

def test_bandit_failure_does_not_interrupt_ruff(monkeypatch):
    def mock_ruff(file_path):
        return [{
            "tool": "ruff",
            "issue": "invalid-syntax",
            "severity": "INFO",
            "line": 3,
            "description": "Expected ':'"
        }]

    def mock_bandit(file_path):
        raise RuntimeError(
            "Bandit could not analyze the file."
        )

    monkeypatch.setattr(
        "api.analyzers.static_analyzer.run_ruff",
        mock_ruff
    )

    monkeypatch.setattr(
        "api.analyzers.static_analyzer.run_bandit",
        mock_bandit
    )

    result = analyze_file(SAMPLE_FILE)

    assert len(result["findings"]) == 1
    assert result["findings"][0]["tool"] == "ruff"

    assert len(result["tool_errors"]) == 1
    assert result["tool_errors"][0]["tool"] == "bandit"

def test_bandit_success_with_no_findings(monkeypatch):
    monkeypatch.setattr(
        "api.analyzers.static_analyzer.run_ruff",
        lambda file_path: []
    )

    monkeypatch.setattr(
        "api.analyzers.static_analyzer.run_bandit",
        lambda file_path: []
    )

    result = analyze_file(SAMPLE_FILE)

    assert result["findings"] == []
    assert result["total_issues"] == 0
    assert result["tool_errors"] == []
