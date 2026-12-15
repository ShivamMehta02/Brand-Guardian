import re

import pytest
from pydantic import ValidationError

from app.models import ComplianceReport
from app.utils.report_schema import (
    calculate_compliance_score,
    create_compliance_report,
    determine_compliance_status,
    generate_report_id,
)

pytestmark = pytest.mark.unit


class TestScore:
    def test_no_issues_scores_100(self):
        assert calculate_compliance_score([]) == 100.0

    @pytest.mark.parametrize(
        ("severity", "expected"),
        [("critical", 75), ("high", 85), ("medium", 92), ("low", 98), ("unknown", 100)],
    )
    def test_deduction_per_severity(self, make_issue, severity, expected):
        assert calculate_compliance_score([make_issue(severity)]) == expected

    def test_severity_is_case_insensitive(self, make_issue):
        assert calculate_compliance_score([make_issue("HIGH")]) == 85

    def test_deductions_add_up(self, make_issue):
        issues = [make_issue("high"), make_issue("medium"), make_issue("low")]
        assert calculate_compliance_score(issues) == 75

    def test_score_never_goes_below_zero(self, make_issue):
        assert calculate_compliance_score([make_issue("critical")] * 5) == 0


class TestStatus:
    @pytest.mark.parametrize(
        ("score", "expected"),
        [
            (100, "compliant"),
            (85, "compliant"),
            (84.9, "needs_review"),
            (70, "needs_review"),
            (69.9, "non_compliant"),
            (0, "non_compliant"),
        ],
    )
    def test_thresholds(self, score, expected):
        assert determine_compliance_status(score, []) == expected

    def test_any_critical_issue_is_non_compliant(self, make_issue):
        assert determine_compliance_status(100, [make_issue("critical")]) == "non_compliant"


class TestReport:
    def test_report_id_format_and_uniqueness(self):
        first, second = generate_report_id(), generate_report_id()
        assert re.fullmatch(r"report_\d{8}_[0-9a-f]{8}", first)
        assert first != second

    def test_report_fields(self, make_issue):
        issues = [make_issue("critical"), make_issue("medium")]
        report = create_compliance_report(transcript_id="tx_1", issues=issues)
        assert report.transcript_id == "tx_1"
        assert report.document_id is None
        assert report.overall_compliance_score == 67
        assert report.overall_status == "non_compliant"
        assert report.total_issues == 2
        assert report.critical_issues == 1
        assert set(report.analysis_metadata) == {"generated_at", "analysis_version"}

    def test_no_issues_argument(self):
        report = create_compliance_report()
        assert report.issues_found == []
        assert report.overall_status == "compliant"

    def test_report_model_requires_score(self):
        with pytest.raises(ValidationError):
            ComplianceReport(
                report_id="r",
                overall_status="compliant",
                total_issues=0,
                critical_issues=0,
            )

    def test_report_round_trips_through_json(self, make_issue):
        report = create_compliance_report(issues=[make_issue("low")])
        assert ComplianceReport.model_validate_json(report.model_dump_json()) == report
