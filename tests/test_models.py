"""Tests for Pydantic models."""

import pytest
from app.models import (
    TranscriptInput,
    OCRInput,
    ComplianceIssue,
    ComplianceReport,
    AnalysisRequest,
)


def test_transcript_input_creation():
    """Test TranscriptInput model creation."""
    transcript = TranscriptInput(
        transcript_text="This is a test transcript",
        transcript_id="tx_123",
        source="zoom",
    )
    assert transcript.transcript_text == "This is a test transcript"
    assert transcript.transcript_id == "tx_123"
    assert transcript.source == "zoom"


def test_ocr_input_creation():
    """Test OCRInput model creation."""
    ocr = OCRInput(
        ocr_text="Extracted OCR text",
        document_id="doc_456",
        source="screenshot",
    )
    assert ocr.ocr_text == "Extracted OCR text"
    assert ocr.document_id == "doc_456"


def test_compliance_issue_creation():
    """Test ComplianceIssue model creation."""
    issue = ComplianceIssue(
        issue_id="issue_001",
        category="claims_verification",
        severity="high",
        description="Unsubstantiated claim detected",
        recommendation="Add supporting evidence",
    )
    assert issue.issue_id == "issue_001"
    assert issue.severity == "high"
    assert issue.category == "claims_verification"


def test_compliance_report_creation():
    """Test ComplianceReport model creation."""
    issues = [
        ComplianceIssue(
            issue_id="issue_001",
            category="claims_verification",
            severity="high",
            description="Unsubstantiated claim",
        )
    ]
    report = ComplianceReport(
        report_id="report_001",
        overall_compliance_score=75.0,
        overall_status="needs_review",
        issues_found=issues,
        total_issues=1,
        critical_issues=0,
    )
    assert report.report_id == "report_001"
    assert report.overall_compliance_score == 75.0
    assert report.total_issues == 1


def test_analysis_request_with_transcript():
    """Test AnalysisRequest with transcript."""
    request = AnalysisRequest(
        transcript=TranscriptInput(
            transcript_text="Test transcript",
            transcript_id="tx_123",
        )
    )
    assert request.transcript is not None
    assert request.ocr is None


def test_analysis_request_with_ocr():
    """Test AnalysisRequest with OCR."""
    request = AnalysisRequest(
        ocr=OCRInput(
            ocr_text="Test OCR",
            document_id="doc_123",
        )
    )
    assert request.transcript is None
    assert request.ocr is not None


def test_compliance_report_default_values():
    """Test ComplianceReport with default values."""
    report = ComplianceReport(
        report_id="report_002",
        overall_compliance_score=95.0,
        overall_status="compliant",
        total_issues=0,
        critical_issues=0,
    )
    assert report.issues_found == []
    assert report.analysis_metadata == {}
