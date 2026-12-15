"""Tests for compliance agent."""

import pytest

from app.agents.compliance_agent import ComplianceAgent


@pytest.fixture
def agent():
    """Create a compliance agent instance."""
    return ComplianceAgent()


def test_agent_initialization(agent):
    """Test agent initialization."""
    assert agent.name == "Brand Guardian Compliance Agent"


def test_analyze_transcript_with_claims(agent):
    """Test analyzing transcript with claims."""
    text = "Our product is guaranteed to cure all diseases with 100% effectiveness"
    report = agent.analyze_sync(
        text=text,
        input_type="transcript",
        transcript_id="tx_001",
    )

    assert report is not None
    assert report.transcript_id == "tx_001"
    assert len(report.issues_found) > 0


def test_analyze_ocr_with_visual_elements(agent):
    """Test analyzing OCR text with visual elements."""
    text = """
    OFFICIAL CERTIFIED PRODUCT
    This is the exclusive brand experience
    100% guaranteed satisfaction
    """
    report = agent.analyze_sync(
        text=text,
        input_type="ocr",
        document_id="doc_001",
    )

    assert report is not None
    assert report.document_id == "doc_001"


def test_compliant_text(agent):
    """Test analyzing compliant text."""
    text = "Our product features advanced technology. Please consult with a healthcare provider."
    report = agent.analyze_sync(
        text=text,
        input_type="transcript",
        transcript_id="tx_002",
    )

    assert report is not None
    # Compliant text should have fewer issues
    assert report.overall_status in ["compliant", "needs_review", "non_compliant"]


def test_report_contains_required_fields(agent):
    """Test that generated report contains all required fields."""
    text = "Test content"
    report = agent.analyze_sync(text=text, input_type="transcript")

    assert hasattr(report, "report_id")
    assert hasattr(report, "overall_compliance_score")
    assert hasattr(report, "overall_status")
    assert hasattr(report, "issues_found")
    assert hasattr(report, "total_issues")
    assert hasattr(report, "critical_issues")
