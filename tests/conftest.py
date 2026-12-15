import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models import ComplianceIssue


@pytest.fixture
def sample_transcript():
    """Sample video transcript with no claim language."""
    return """
    Speaker 1: Good morning, let me explain our compliance procedures.
    We ensure all data encryption at rest and in transit using encryption standards.
    Our infrastructure runs on Azure with redundancy across multiple regions.

    Speaker 2: What about GDPR compliance?

    Speaker 1: We're fully compliant with GDPR. User data is retained for 90 days maximum.
    All processing logs are maintained for audit purposes.
    """


@pytest.fixture
def sample_ocr_text():
    """Sample OCR text from a compliance document."""
    return """
    COMPLIANCE REPORT - 2026
    Data Protection: Level A (Encrypted AES-256)
    Availability: 99.95% SLA
    Disaster Recovery: RTO 4 hours, RPO 1 hour

    CERTIFICATIONS:
    - ISO 27001:2022
    - SOC 2 Type II
    - GDPR Compliant

    Last Audit: 2026-03-15
    Next Audit: 2026-09-15
    """


@pytest.fixture
def sample_very_long_text():
    """About 16k characters with no claim language."""
    return "This is a compliance statement. " * 500


@pytest.fixture
def client():
    """FastAPI test client for the real app."""
    return TestClient(app)


@pytest.fixture
def make_issue():
    """Build a ComplianceIssue with only the fields a test cares about."""

    def _make(severity="high", category="claims_verification", **extra):
        return ComplianceIssue(
            issue_id=extra.pop("issue_id", f"test_{severity}"),
            category=category,
            severity=severity,
            description=extra.pop("description", f"A {severity} issue"),
            **extra,
        )

    return _make
