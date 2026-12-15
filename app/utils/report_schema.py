"""Report generation utilities."""

import uuid
from datetime import datetime
from typing import List, Dict, Any
from app.models import ComplianceReport, ComplianceIssue


def generate_report_id() -> str:
    """Generate a unique report ID."""
    return f"report_{datetime.now().strftime('%Y%m%d')}_{uuid.uuid4().hex[:8]}"


def calculate_compliance_score(issues: List[ComplianceIssue]) -> float:
    """
    Calculate overall compliance score based on issues found.

    Args:
        issues: List of compliance issues

    Returns:
        Score 0-100
    """
    if not issues:
        return 100.0

    severity_weights = {
        "critical": 25,
        "high": 15,
        "medium": 8,
        "low": 2,
    }

    total_deduction = 0
    for issue in issues:
        severity = issue.severity.lower()
        total_deduction += severity_weights.get(severity, 0)

    # Cap at 0, floor at 0
    score = max(0, min(100, 100 - total_deduction))
    return score


def determine_compliance_status(score: float, issues: List[ComplianceIssue]) -> str:
    """
    Determine overall compliance status.

    Args:
        score: Compliance score 0-100
        issues: List of compliance issues

    Returns:
        Status string: 'compliant', 'needs_review', 'non_compliant'
    """
    critical_issues = sum(1 for i in issues if i.severity == "critical")

    if critical_issues > 0:
        return "non_compliant"
    elif score < 70:
        return "non_compliant"
    elif score < 85:
        return "needs_review"
    else:
        return "compliant"


def create_compliance_report(
    transcript_id: str = None,
    document_id: str = None,
    issues: List[ComplianceIssue] = None,
) -> ComplianceReport:
    """
    Create a compliance report from issues.

    Args:
        transcript_id: ID of analyzed transcript
        document_id: ID of analyzed document
        issues: List of compliance issues

    Returns:
        ComplianceReport instance
    """
    if issues is None:
        issues = []

    score = calculate_compliance_score(issues)
    status = determine_compliance_status(score, issues)
    critical_count = sum(1 for i in issues if i.severity == "critical")

    return ComplianceReport(
        report_id=generate_report_id(),
        transcript_id=transcript_id,
        document_id=document_id,
        overall_compliance_score=score,
        overall_status=status,
        issues_found=issues,
        total_issues=len(issues),
        critical_issues=critical_count,
        analysis_metadata={
            "generated_at": datetime.now().isoformat(),
            "analysis_version": "1.0",
        },
    )
