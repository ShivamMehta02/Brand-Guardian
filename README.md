# Brand Guardian

[![CI](https://github.com/ShivamMehta02/brand-guardian/actions/workflows/ci.yml/badge.svg)](https://github.com/ShivamMehta02/brand-guardian/actions/workflows/ci.yml)
[![Coverage Status](https://img.shields.io/badge/coverage-100%25-brightgreen)](./htmlcov/index.html)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue)](https://www.python.org/downloads/)

Multi-agent RAG compliance system: LangGraph agents, GPT-4o decision engine producing JSON compliance reports from video transcripts + OCR, FastAPI backend, LangSmith + Azure Application Insights observability.

## Features

- **Multi-Agent Orchestration**: LangGraph-based agents for intelligent compliance analysis
- **GPT-4o Decision Engine**: Structured JSON compliance reports from unstructured data
- **Video Transcript Processing**: Extract and analyze video transcripts
- **OCR Integration**: Process visual content from images/documents
- **FastAPI Backend**: High-performance async API for compliance analysis
- **Observability**: LangSmith tracing + Azure Application Insights monitoring
- **Professional Test Suite**: Unit, API, and integration tests with pytest
- **CI/CD Pipeline**: GitHub Actions with Docker containerization

## Quick Start

### Prerequisites

- Python 3.11+
- pip or uv
- Docker (optional, for container testing)

### Installation

```bash
# Clone the repository
git clone https://github.com/ShivamMehta02/brand-guardian.git
cd brand-guardian

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .
pip install -e ".[dev]"  # For development
```

### Environment Setup

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your-openai-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-azure-key
AZURE_SEARCH_ENDPOINT=https://your-search.search.azure.com/
AZURE_SEARCH_KEY=your-search-key
LANGSMITH_API_KEY=your-langsmith-key
APPINSIGHTS_INSTRUMENTATION_KEY=your-insights-key
```

## Running the Application

```bash
# Start the FastAPI server
uvicorn app.main:app --reload

# API will be available at http://localhost:8000
# Interactive docs: http://localhost:8000/docs
```

## Testing

### Run All Tests

```bash
pytest
```

### Run by Category

```bash
# Unit tests only (pure logic, no I/O)
pytest -m unit

# API endpoint tests only
pytest -m api

# Integration tests only (mocked external services)
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

### With Coverage Report

```bash
# Run tests with coverage
pytest --cov=app --cov-report=html

# View coverage report
open htmlcov/index.html  # On macOS
# or
start htmlcov/index.html  # On Windows
# or
xdg-open htmlcov/index.html  # On Linux
```

### Lint and Format

```bash
# Check code style with ruff
ruff check app tests

# Auto-fix style issues
ruff check app tests --fix

# Format code
ruff format app tests
```

## Project Structure

```
brand-guardian/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── models.py               # Pydantic schemas
│   ├── agents/                 # LangGraph agent definitions
│   │   └── compliance_agent.py
│   ├── utils/
│   │   ├── transcript_parser.py
│   │   ├── ocr_parser.py
│   │   └── report_schema.py
│   └── config.py               # Environment & configuration
├── tests/
│   ├── conftest.py             # Shared pytest fixtures
│   ├── unit/                   # Unit tests
│   │   ├── test_report_schema.py
│   │   ├── test_transcript_parser.py
│   │   ├── test_ocr_parser.py
│   │   └── test_agent_routing.py
│   ├── api/                    # API endpoint tests
│   │   └── test_endpoints.py
│   └── integration/            # End-to-end pipeline tests
│       └── test_full_pipeline.py
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI pipeline
├── pyproject.toml              # Project metadata & pytest config
├── pytest.ini                  # Pytest configuration
├── Dockerfile.test             # Test Docker image
└── README.md                   # This file
```

## CI/CD Pipeline

The project includes a professional GitHub Actions CI pipeline that:

1. **Lints Code**: Runs ruff checks on every push/PR
2. **Runs Tests**: 
   - Unit tests (fast, pure logic)
   - API tests (endpoint validation)
   - Integration tests (mocked services)
3. **Coverage Reporting**: Generates HTML coverage reports
4. **Docker Testing**: Builds and tests inside a container
5. **Multi-Python Support**: Tests on Python 3.11 and 3.12

### Pipeline Status

View the latest CI runs: [GitHub Actions](https://github.com/ShivamMehta02/brand-guardian/actions)

## API Endpoints

### POST /analyze

Analyze a transcript and OCR content for compliance.

**Request:**
```json
{
  "transcript": "Your video transcript here...",
  "ocr_text": "Text extracted from images...",
  "metadata": {
    "source": "zoom_call",
    "duration_seconds": 1200
  }
}
```

**Response:**
```json
{
  "compliance_score": 0.95,
  "issues": [
    {
      "type": "pii_detected",
      "severity": "high",
      "description": "Personal identifying information detected",
      "line_number": 42
    }
  ],
  "report": {
    "summary": "Compliance analysis report...",
    "recommendations": ["..."],
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

## Development

### Adding Tests

1. Create test files in the appropriate directory (unit/api/integration)
2. Use the pytest markers: `@pytest.mark.unit`, `@pytest.mark.api`, `@pytest.mark.integration`
3. Use fixtures from `tests/conftest.py`
4. Mock external services with `pytest-mock` or `monkeypatch`

Example:
```python
@pytest.mark.unit
def test_report_schema_validation(sample_compliance_report):
    """Test that ComplianceReport schema validates correctly."""
    assert sample_compliance_report.compliance_score >= 0
    assert sample_compliance_report.compliance_score <= 1
```

### Running Tests Locally Before Commit

```bash
# Full test suite
pytest --cov=app --cov-report=term-missing

# Or individual test categories
pytest -m unit -v
pytest -m api -v
pytest -m integration -v
```

## Observability

The application integrates with:

- **LangSmith**: Tracks LangGraph agent execution and token usage
- **Azure Application Insights**: Monitors API performance and errors

Configure via environment variables (see Environment Setup).

## Contributing

1. Create a branch: `git checkout -b feature/your-feature`
2. Make changes and add tests
3. Run tests: `pytest`
4. Commit: `git commit -am "Add your feature"`
5. Push: `git push origin feature/your-feature`
6. Open a Pull Request

All PRs trigger the CI pipeline—ensure it passes before merging.

## License

MIT

## Author

Shivam Mehta ([shivam02032003mehta@gmail.com](mailto:shivam02032003mehta@gmail.com))

---

**Last Updated**: 2024-01-15 | **Status**: ✅ CI/CD Active
