"""Pydantic models for Brand Guardian compliance system."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class TranscriptInput(BaseModel):
    """Input schema for transcript data."""

    transcript_text: str = Field(..., description="Raw transcript text from call or meeting")
    transcript_id: str | None = Field(None, description="Unique identifier for the transcript")
    source: str | None = Field(
        None, description="Source of transcript (e.g., 'zoom', 'phone_call')"
    )
    timestamp: str | None = Field(None, description="ISO format timestamp")


class OCRInput(BaseModel):
    """Input schema for OCR text extraction."""

    ocr_text: str = Field(..., description="Raw OCR-extracted text from images/documents")
    document_id: str | None = Field(None, description="Unique identifier for the document")
    source: str | None = Field(
        None, description="Source of OCR (e.g., 'screenshot', 'document_scan')"
    )


class ComplianceIssue(BaseModel):
    """Individual compliance issue found."""

    issue_id: str = Field(..., description="Unique identifier for the issue")
    category: str = Field(
        ...,
        description="Category of violation (e.g., 'trademark_misuse', 'brand_guidelines', 'claims_verification')",
    )
    severity: str = Field(..., description="Severity level (critical, high, medium, low)")
    description: str = Field(..., description="Detailed description of the issue")
    location: str | None = Field(None, description="Where the issue was found (line/timestamp)")
    recommendation: str | None = Field(None, description="Suggested corrective action")


class ComplianceReport(BaseModel):
    """Complete compliance analysis report."""

    report_id: str = Field(..., description="Unique identifier for the report")
    transcript_id: str | None = Field(None, description="ID of analyzed transcript")
    document_id: str | None = Field(None, description="ID of analyzed document")
    overall_compliance_score: float = Field(..., description="Compliance score 0-100")
    overall_status: str = Field(
        ...,
        description="Overall status: 'compliant', 'needs_review', 'non_compliant'",
    )
    issues_found: list[ComplianceIssue] = Field(
        default_factory=list, description="List of compliance issues"
    )
    total_issues: int = Field(..., description="Total number of issues found")
    critical_issues: int = Field(..., description="Count of critical issues")
    analysis_metadata: dict[str, Any] = Field(
        default_factory=dict, description="Additional analysis metadata"
    )


class AnalysisRequest(BaseModel):
    """Request schema for /analyze endpoint."""

    transcript: TranscriptInput | None = Field(None, description="Transcript data for analysis")
    ocr: OCRInput | None = Field(None, description="OCR data for analysis")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "transcript": {
                    "transcript_text": "Our new product is 100% guaranteed to cure all diseases...",
                    "source": "zoom",
                },
                "ocr": None,
            }
        }
    )


class AnalysisResponse(BaseModel):
    """Response schema for /analyze endpoint."""

    success: bool = Field(..., description="Whether analysis was successful")
    report: ComplianceReport | None = Field(None, description="Compliance report if successful")
    error: str | None = Field(None, description="Error message if unsuccessful")
