import json
from unittest.mock import MagicMock, patch

import pytest

pytestmark = pytest.mark.integration


class CompliancePipeline:
    """Full end-to-end compliance analysis pipeline."""

    def __init__(self, openai_client, azure_search_client, langsmith_client=None):
        self.openai_client = openai_client
        self.azure_search_client = azure_search_client
        self.langsmith_client = langsmith_client

    def analyze(self, transcript, ocr_text):
        # Step 1: Extract from transcript
        transcript_data = self._parse_transcript(transcript)

        # Step 2: Extract from OCR
        ocr_data = self._parse_ocr(ocr_text)

        # Step 3: Search for policies
        policies = self._search_policies(ocr_text)

        # Step 4: Call LLM for analysis
        llm_response = self._call_llm(transcript_data, ocr_data, policies)

        # Step 5: Validate and return report
        report = self._build_report(llm_response)

        return report

    def _parse_transcript(self, transcript):
        return {"text": transcript, "length": len(transcript)}

    def _parse_ocr(self, ocr_text):
        return {"text": ocr_text, "lines": len(ocr_text.split("\n"))}

    def _search_policies(self, search_query):
        results = self.azure_search_client.search(search_query)
        return results.get("value", [])

    def _call_llm(self, transcript_data, ocr_data, policies):
        prompt = self._build_prompt(transcript_data, ocr_data, policies)
        response = self.openai_client.chat.completions.create(
            model="gpt-4o", messages=[{"role": "user", "content": prompt}]
        )
        return json.loads(response.choices[0].message.content)

    def _build_prompt(self, transcript_data, ocr_data, policies):
        return f"Analyze compliance for: {transcript_data} + {ocr_data}"

    def _build_report(self, llm_response):
        return {
            "compliance_status": llm_response.get("compliance_status", "UNKNOWN"),
            "findings": llm_response.get("findings", []),
            "risk_score": llm_response.get("risk_score", 0.5),
            "recommendations": llm_response.get("recommendations", []),
            "report_id": "comp_" + str(hash(str(llm_response)))[:8],
            "timestamp": "2026-12-15T10:30:00Z",
        }


class TestFullPipeline:
    @pytest.fixture
    def pipeline(self, mock_openai_client, mock_azure_search_client):
        return CompliancePipeline(mock_openai_client, mock_azure_search_client)

    def test_full_pipeline_success(
        self, pipeline, sample_transcript, sample_ocr_text, mock_llm_response
    ):
        """Test complete analysis pipeline with mocked services."""
        # Mock the LLM response
        with patch.object(pipeline.openai_client.chat.completions, "create") as mock_create:
            mock_create.return_value = MagicMock(
                choices=[MagicMock(message=MagicMock(content=json.dumps(mock_llm_response)))]
            )

            report = pipeline.analyze(sample_transcript, sample_ocr_text)

            assert report["compliance_status"] in ["COMPLIANT", "NON_COMPLIANT", "PARTIAL"]
            assert "findings" in report
            assert "risk_score" in report
            assert 0 <= report["risk_score"] <= 1

    def test_pipeline_with_empty_transcript(self, pipeline, sample_ocr_text):
        """Test pipeline handles empty transcript."""
        with patch.object(pipeline.openai_client.chat.completions, "create") as mock_create:
            mock_create.return_value = MagicMock(
                choices=[
                    MagicMock(
                        message=MagicMock(
                            content='{"compliance_status": "UNKNOWN", "findings": [], "risk_score": 0.5, "recommendations": []}'
                        )
                    )
                ]
            )

            report = pipeline.analyze("", sample_ocr_text)
            assert "report_id" in report

    def test_pipeline_with_malformed_llm_response(
        self, pipeline, sample_transcript, sample_ocr_text
    ):
        """Test pipeline handles malformed LLM JSON."""
        with patch.object(pipeline.openai_client.chat.completions, "create") as mock_create:
            mock_create.return_value = MagicMock(
                choices=[MagicMock(message=MagicMock(content='{"incomplete": json'))]
            )

            with pytest.raises(json.JSONDecodeError):
                pipeline.analyze(sample_transcript, sample_ocr_text)

    def test_pipeline_azure_search_called(
        self, pipeline, sample_transcript, sample_ocr_text, mock_llm_response
    ):
        """Test pipeline calls Azure Search for policy lookup."""
        with patch.object(pipeline.openai_client.chat.completions, "create") as mock_create:
            mock_create.return_value = MagicMock(
                choices=[MagicMock(message=MagicMock(content=json.dumps(mock_llm_response)))]
            )

            with patch.object(pipeline.azure_search_client, "search") as mock_search:
                mock_search.return_value = {"value": [{"id": "1", "content": "policy"}]}

                pipeline.analyze(sample_transcript, sample_ocr_text)
                mock_search.assert_called_once()

    def test_pipeline_llm_called_with_context(
        self, pipeline, sample_transcript, sample_ocr_text, mock_llm_response
    ):
        """Test pipeline calls LLM with proper context."""
        with patch.object(pipeline.openai_client.chat.completions, "create") as mock_create:
            mock_create.return_value = MagicMock(
                choices=[MagicMock(message=MagicMock(content=json.dumps(mock_llm_response)))]
            )

            pipeline.analyze(sample_transcript, sample_ocr_text)

            mock_create.assert_called_once()
            call_args = mock_create.call_args
            assert call_args.kwargs["model"] == "gpt-4o"

    def test_pipeline_builds_valid_report(
        self, pipeline, sample_transcript, sample_ocr_text, mock_llm_response
    ):
        """Test final report structure is valid."""
        with patch.object(pipeline.openai_client.chat.completions, "create") as mock_create:
            mock_create.return_value = MagicMock(
                choices=[MagicMock(message=MagicMock(content=json.dumps(mock_llm_response)))]
            )

            report = pipeline.analyze(sample_transcript, sample_ocr_text)

            required_fields = [
                "compliance_status",
                "findings",
                "risk_score",
                "recommendations",
                "report_id",
                "timestamp",
            ]
            for field in required_fields:
                assert field in report, f"Missing field: {field}"

    def test_pipeline_with_very_long_input(
        self, pipeline, sample_very_long_text, sample_ocr_text, mock_llm_response
    ):
        """Test pipeline handles very long inputs."""
        with patch.object(pipeline.openai_client.chat.completions, "create") as mock_create:
            mock_create.return_value = MagicMock(
                choices=[MagicMock(message=MagicMock(content=json.dumps(mock_llm_response)))]
            )

            report = pipeline.analyze(sample_very_long_text, sample_ocr_text)
            assert "report_id" in report

    @pytest.mark.parametrize("compliance_status", ["COMPLIANT", "NON_COMPLIANT", "PARTIAL"])
    def test_pipeline_all_compliance_statuses(
        self, pipeline, sample_transcript, sample_ocr_text, compliance_status
    ):
        """Test pipeline with different compliance statuses."""
        mock_response = {
            "compliance_status": compliance_status,
            "findings": [],
            "risk_score": 0.2,
            "recommendations": [],
        }

        with patch.object(pipeline.openai_client.chat.completions, "create") as mock_create:
            mock_create.return_value = MagicMock(
                choices=[MagicMock(message=MagicMock(content=json.dumps(mock_response)))]
            )

            report = pipeline.analyze(sample_transcript, sample_ocr_text)
            assert report["compliance_status"] == compliance_status


class TestPipelineErrorHandling:
    @pytest.fixture
    def pipeline(self, mock_openai_client, mock_azure_search_client):
        return CompliancePipeline(mock_openai_client, mock_azure_search_client)

    def test_pipeline_handles_llm_timeout(self, pipeline, sample_transcript, sample_ocr_text):
        """Test pipeline handles LLM timeout."""
        with patch.object(pipeline.openai_client.chat.completions, "create") as mock_create:
            mock_create.side_effect = TimeoutError("LLM request timed out")

            with pytest.raises(TimeoutError):
                pipeline.analyze(sample_transcript, sample_ocr_text)

    def test_pipeline_handles_search_error(self, pipeline, sample_transcript, sample_ocr_text):
        """Test pipeline handles search service error."""
        with patch.object(pipeline.azure_search_client, "search") as mock_search:
            mock_search.side_effect = Exception("Search service unavailable")

            with pytest.raises(Exception):
                pipeline.analyze(sample_transcript, sample_ocr_text)

    def test_pipeline_handles_missing_llm_response_field(
        self, pipeline, sample_transcript, sample_ocr_text
    ):
        """Test pipeline handles missing LLM response fields gracefully."""
        incomplete_response = {"compliance_status": "COMPLIANT"}

        with patch.object(pipeline.openai_client.chat.completions, "create") as mock_create:
            mock_create.return_value = MagicMock(
                choices=[MagicMock(message=MagicMock(content=json.dumps(incomplete_response)))]
            )

            report = pipeline.analyze(sample_transcript, sample_ocr_text)
            assert report["findings"] == []  # Should have empty findings from default
            assert report["recommendations"] == []  # Should have empty recommendations from default
