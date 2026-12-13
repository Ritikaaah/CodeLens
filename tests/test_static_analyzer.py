from pathlib import Path
import pytest
from api.analyzers.static_analyzer import analyze_file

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
