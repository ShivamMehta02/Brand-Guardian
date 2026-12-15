import pytest
from unittest.mock import MagicMock, patch
import json


@pytest.fixture
def sample_transcript():
    """Sample video transcript for compliance testing."""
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
    """Sample OCR extracted text from document."""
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
def mock_llm_response():
    """Mock GPT-4o compliance report output."""
    return {
        "compliance_status": "COMPLIANT",
        "findings": [
            {
                "category": "data_protection",
                "status": "PASS",
                "evidence": "AES-256 encryption confirmed in transcript"
            },
            {
                "category": "gdpr_compliance",
                "status": "PASS",
                "evidence": "90-day retention policy mentioned"
            }
        ],
        "risk_score": 0.15,
        "recommendations": [
            "Implement automated compliance monitoring",
            "Schedule quarterly audit reviews"
        ],
        "report_id": "comp_2026_001",
        "timestamp": "2026-12-15T10:30:00Z"
    }


@pytest.fixture
def mock_azure_config():
    """Mock Azure and OpenAI configuration."""
    return {
        "azure_endpoint": "https://test.openai.azure.com/",
        "azure_api_key": "test-key-12345",
        "azure_deployment": "gpt-4o",
        "azure_api_version": "2024-08-01-preview",
        "azure_search_endpoint": "https://test-search.search.windows.net/",
        "azure_search_key": "search-key-12345",
        "langsmith_api_key": "test-langsmith-key"
    }


@pytest.fixture
def mock_openai_client():
    """Mock OpenAI/Azure OpenAI client."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content='{"status": "compliant"}'))]
    )
    return mock_client


@pytest.fixture
def mock_azure_search_client():
    """Mock Azure AI Search client."""
    mock_client = MagicMock()
    mock_client.search.return_value = {
        "value": [
            {"id": "1", "content": "Policy document", "@search.score": 0.95}
        ]
    }
    return mock_client


@pytest.fixture
def sample_malformed_json():
    """Test data: malformed JSON response from LLM."""
    return '{"status": "compliant", "findings": [incomplete'


@pytest.fixture
def sample_empty_input():
    """Test data: empty transcript."""
    return ""


@pytest.fixture
def sample_very_long_text():
    """Test data: very long text (10k+ characters)."""
    return "This is a compliance statement. " * 500


pytest_plugins = []
