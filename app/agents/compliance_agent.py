"""LangGraph compliance agent for Brand Guardian."""

from typing import List, Dict, Any, TypedDict, Optional
import uuid

from app.models import ComplianceIssue, ComplianceReport
from app.utils.transcript_parser import extract_claims, parse_transcript
from app.utils.ocr_parser import parse_ocr_text, extract_visual_elements
from app.utils.report_schema import (
    create_compliance_report,
    calculate_compliance_score,
    determine_compliance_status,
)


class ComplianceState(TypedDict):
    """State for compliance analysis workflow."""

    input_text: str
    input_type: str  # 'transcript' or 'ocr'
    parsed_data: Dict[str, Any]
    extracted_issues: List[ComplianceIssue]
    report: Optional[ComplianceReport]


def parse_input(state: ComplianceState) -> ComplianceState:
    """
    Parse input text based on type.

    Args:
        state: Current compliance state

    Returns:
        Updated state with parsed data
    """
    if state["input_type"] == "transcript":
        parsed = parse_transcript(state["input_text"])
    elif state["input_type"] == "ocr":
        parsed = parse_ocr_text(state["input_text"])
    else:
        parsed = {}

    state["parsed_data"] = parsed
    return state


def analyze_claims(state: ComplianceState) -> ComplianceState:
    """
    Analyze claims in the input.

    Args:
        state: Current compliance state

    Returns:
        Updated state with identified claims
    """
    claims = extract_claims(state["input_text"])
    issues = []

    for idx, claim in enumerate(claims):
        # Mock analysis: flag unsubstantiated claims
        if any(pattern in claim.lower() for pattern in ["guaranteed", "cure", "100%"]):
            issue = ComplianceIssue(
                issue_id=f"claim_{idx}_{uuid.uuid4().hex[:6]}",
                category="claims_verification",
                severity="high",
                description=f"Potentially unsubstantiated claim: {claim[:100]}",
                location=f"claim_{idx}",
                recommendation="Provide scientific evidence or use qualified language",
            )
            issues.append(issue)

    state["extracted_issues"].extend(issues)
    return state


def analyze_visual_elements(state: ComplianceState) -> ComplianceState:
    """
    Analyze visual elements (for OCR input).

    Args:
        state: Current compliance state

    Returns:
        Updated state with visual element issues
    """
    if state["input_type"] == "ocr":
        elements = extract_visual_elements(state["input_text"])

        # Mock analysis: check for potential trademark/branding violations
        for heading in elements.get("headings", []):
            if any(word in heading.lower() for word in ["exclusive", "official", "certified"]):
                issue = ComplianceIssue(
                    issue_id=f"visual_{uuid.uuid4().hex[:6]}",
                    category="brand_guidelines",
                    severity="medium",
                    description=f"Heading uses potentially protected term: {heading}",
                    recommendation="Verify trademark compliance for this language",
                )
                state["extracted_issues"].append(issue)

    return state


def generate_report(state: ComplianceState) -> ComplianceState:
    """
    Generate final compliance report.

    Args:
        state: Current compliance state

    Returns:
        Updated state with generated report
    """
    state["extracted_issues"] = state.get("extracted_issues", [])

    transcript_id = None
    document_id = None

    if state["input_type"] == "transcript":
        transcript_id = state["parsed_data"].get("transcript_id")
    elif state["input_type"] == "ocr":
        document_id = state["parsed_data"].get("document_id")

    report = create_compliance_report(
        transcript_id=transcript_id,
        document_id=document_id,
        issues=state["extracted_issues"],
    )

    state["report"] = report
    return state


class ComplianceAgent:
    """Mock LangGraph compliance agent."""

    def __init__(self):
        """Initialize the compliance agent."""
        self.name = "Brand Guardian Compliance Agent"

    async def analyze(
        self,
        text: str,
        input_type: str = "transcript",
        transcript_id: str = None,
        document_id: str = None,
    ) -> ComplianceReport:
        """
        Analyze text for compliance issues.

        Args:
            text: Input text to analyze
            input_type: Type of input ('transcript' or 'ocr')
            transcript_id: Optional transcript ID
            document_id: Optional document ID

        Returns:
            ComplianceReport with findings
        """
        # Initialize state
        state: ComplianceState = {
            "input_text": text,
            "input_type": input_type,
            "parsed_data": {},
            "extracted_issues": [],
            "report": None,
        }

        # Store IDs in parsed_data for later retrieval
        state["parsed_data"]["transcript_id"] = transcript_id
        state["parsed_data"]["document_id"] = document_id

        # Run analysis pipeline
        state = parse_input(state)
        state = analyze_claims(state)
        state = analyze_visual_elements(state)
        state = generate_report(state)

        return state["report"]

    def analyze_sync(
        self,
        text: str,
        input_type: str = "transcript",
        transcript_id: str = None,
        document_id: str = None,
    ) -> ComplianceReport:
        """
        Synchronous version of analyze (for FastAPI).

        Args:
            text: Input text to analyze
            input_type: Type of input ('transcript' or 'ocr')
            transcript_id: Optional transcript ID
            document_id: Optional document ID

        Returns:
            ComplianceReport with findings
        """
        # Initialize state
        state: ComplianceState = {
            "input_text": text,
            "input_type": input_type,
            "parsed_data": {},
            "extracted_issues": [],
            "report": None,
        }

        # Store IDs in parsed_data for later retrieval
        state["parsed_data"]["transcript_id"] = transcript_id
        state["parsed_data"]["document_id"] = document_id

        # Run analysis pipeline
        state = parse_input(state)
        state = analyze_claims(state)
        state = analyze_visual_elements(state)
        state = generate_report(state)

        return state["report"]
