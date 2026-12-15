"""Tests for FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models import TranscriptInput, OCRInput


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "service" in data


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "endpoints" in data


def test_analyze_with_transcript(client):
    """Test analyze endpoint with transcript."""
    payload = {
        "transcript": {
            "transcript_text": "This product guarantees a cure for all diseases",
            "transcript_id": "tx_123",
        },
        "ocr": None,
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["report"] is not None
    assert data["report"]["transcript_id"] == "tx_123"


def test_analyze_with_ocr(client):
    """Test analyze endpoint with OCR."""
    payload = {
        "transcript": None,
        "ocr": {
            "ocr_text": "OFFICIAL CERTIFIED PRODUCT GUARANTEE",
            "document_id": "doc_456",
        },
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["report"] is not None
    assert data["report"]["document_id"] == "doc_456"


def test_analyze_without_input(client):
    """Test analyze endpoint without input data."""
    payload = {"transcript": None, "ocr": None}
    response = client.post("/analyze", json=payload)
    assert response.status_code == 400


def test_analyze_response_structure(client):
    """Test that analyze response has correct structure."""
    payload = {
        "transcript": {
            "transcript_text": "Test content for analysis",
            "transcript_id": "tx_789",
        },
        "ocr": None,
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()

    # Check response structure
    assert "success" in data
    assert "report" in data
    assert "error" in data

    report = data["report"]
    assert "report_id" in report
    assert "overall_compliance_score" in report
    assert "overall_status" in report
    assert "issues_found" in report
    assert "total_issues" in report
    assert "critical_issues" in report


def test_analyze_compliance_scores(client):
    """Test that compliance scores are within valid range."""
    payload = {
        "transcript": {
            "transcript_text": "Any product content to analyze",
        },
        "ocr": None,
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    report = response.json()["report"]

    score = report["overall_compliance_score"]
    assert 0 <= score <= 100


def test_analyze_valid_status(client):
    """Test that compliance status is valid."""
    payload = {
        "transcript": {
            "transcript_text": "Product information for review",
        },
        "ocr": None,
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    report = response.json()["report"]

    status = report["overall_status"]
    assert status in ["compliant", "needs_review", "non_compliant"]
