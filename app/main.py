"""FastAPI application for Brand Guardian compliance system."""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.models import AnalysisRequest, AnalysisResponse
from app.agents.compliance_agent import ComplianceAgent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Brand Guardian Compliance System",
    description="API for analyzing transcript and OCR content for brand compliance",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize compliance agent
compliance_agent = ComplianceAgent()


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "Brand Guardian Compliance System",
        "version": "1.0.0",
    }


@app.post("/analyze", response_model=AnalysisResponse, tags=["compliance"])
async def analyze(request: AnalysisRequest):
    """
    Analyze transcript or OCR text for brand compliance issues.

    Args:
        request: AnalysisRequest containing transcript and/or OCR data

    Returns:
        AnalysisResponse with compliance report or error
    """
    try:
        # Validate that at least one input is provided
        if not request.transcript and not request.ocr:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one of 'transcript' or 'ocr' must be provided",
            )

        # Process transcript if provided
        if request.transcript:
            logger.info(
                f"Analyzing transcript: {request.transcript.transcript_id or 'unnamed'}"
            )
            report = compliance_agent.analyze_sync(
                text=request.transcript.transcript_text,
                input_type="transcript",
                transcript_id=request.transcript.transcript_id,
            )

            return AnalysisResponse(
                success=True,
                report=report,
                error=None,
            )

        # Process OCR if provided (and transcript was not)
        if request.ocr:
            logger.info(f"Analyzing OCR: {request.ocr.document_id or 'unnamed'}")
            report = compliance_agent.analyze_sync(
                text=request.ocr.ocr_text,
                input_type="ocr",
                document_id=request.ocr.document_id,
            )

            return AnalysisResponse(
                success=True,
                report=report,
                error=None,
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during analysis: {str(e)}", exc_info=True)
        return AnalysisResponse(
            success=False,
            report=None,
            error=f"Analysis failed: {str(e)}",
        )


@app.get("/", tags=["info"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Brand Guardian Compliance System",
        "description": "API for analyzing transcript and OCR content for brand compliance",
        "endpoints": {
            "health": "/health",
            "analyze": "/analyze",
            "docs": "/docs",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
