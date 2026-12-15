import pytest
import json
from pydantic import ValidationError


pytestmark = pytest.mark.unit


class ComplianceReport:
    """Schema validator for compliance reports."""

    @staticmethod
    def validate(data):
        schema = {
            "compliance_status": str,
            "findings": list,
            "risk_score": (int, float),
            "recommendations": list,
            "report_id": str,
            "timestamp": str
        }

        for key, expected_type in schema.items():
            if key not in data:
                raise ValueError(f"Missing required field: {key}")
            if not isinstance(data[key], expected_type):
                raise TypeError(f"{key} must be {expected_type}, got {type(data[key])}")

        if data["risk_score"] < 0 or data["risk_score"] > 1:
            raise ValueError("risk_score must be between 0 and 1")

        return True


class TestReportSchema:

    def test_valid_report_schema(self, mock_llm_response):
        """Test valid compliance report passes schema validation."""
        assert ComplianceReport.validate(mock_llm_response) is True

    def test_missing_required_field(self, mock_llm_response):
        """Test report with missing required field raises error."""
        incomplete = {k: v for k, v in mock_llm_response.items() if k != "compliance_status"}
        with pytest.raises(ValueError, match="Missing required field"):
            ComplianceReport.validate(incomplete)

    def test_invalid_risk_score_negative(self, mock_llm_response):
        """Test invalid risk score (negative)."""
        mock_llm_response["risk_score"] = -0.5
        with pytest.raises(ValueError, match="risk_score must be between 0 and 1"):
            ComplianceReport.validate(mock_llm_response)

    def test_invalid_risk_score_above_one(self, mock_llm_response):
        """Test invalid risk score (> 1)."""
        mock_llm_response["risk_score"] = 1.5
        with pytest.raises(ValueError, match="risk_score must be between 0 and 1"):
            ComplianceReport.validate(mock_llm_response)

    def test_wrong_type_findings(self, mock_llm_response):
        """Test invalid findings type."""
        mock_llm_response["findings"] = "not a list"
        with pytest.raises(TypeError):
            ComplianceReport.validate(mock_llm_response)

    @pytest.mark.parametrize("status", ["COMPLIANT", "NON_COMPLIANT", "PARTIAL"])
    def test_compliance_statuses(self, mock_llm_response, status):
        """Test various compliance statuses."""
        mock_llm_response["compliance_status"] = status
        assert ComplianceReport.validate(mock_llm_response) is True

    def test_empty_findings_allowed(self, mock_llm_response):
        """Test report with empty findings list."""
        mock_llm_response["findings"] = []
        assert ComplianceReport.validate(mock_llm_response) is True

    def test_risk_score_boundaries(self, mock_llm_response):
        """Test risk score at boundaries."""
        mock_llm_response["risk_score"] = 0
        assert ComplianceReport.validate(mock_llm_response) is True

        mock_llm_response["risk_score"] = 1
        assert ComplianceReport.validate(mock_llm_response) is True
