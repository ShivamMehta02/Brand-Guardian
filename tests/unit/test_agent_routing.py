import asyncio

import pytest

from app.agents.compliance_agent import (
    ComplianceAgent,
    analyze_claims,
    analyze_visual_elements,
    generate_report,
    parse_input,
)

pytestmark = pytest.mark.unit


def make_state(text, input_type="transcript", **ids):
    return {
        "input_text": text,
        "input_type": input_type,
        "parsed_data": dict(ids),
        "extracted_issues": [],
        "report": None,
    }


class TestParseInput:
    def test_transcript_goes_to_transcript_parser(self):
        parsed = parse_input(make_state("line one\nline two"))["parsed_data"]
        assert len(parsed["segments"]) == 2

    def test_ocr_goes_to_ocr_parser(self):
        parsed = parse_input(make_state("LINE ONE\nline two", "ocr"))["parsed_data"]
        assert parsed["lines"] == ["LINE ONE", "line two"]

    def test_unknown_type_parses_nothing(self):
        assert parse_input(make_state("text", "audio"))["parsed_data"] == {}

    def test_keeps_request_ids(self):
        state = parse_input(make_state("text", transcript_id="tx_1", document_id=None))
        assert state["parsed_data"]["transcript_id"] == "tx_1"


class TestClaimsStep:
    @pytest.mark.parametrize(
        "text",
        [
            "This cream is guaranteed to work.",
            "Our tea can cure all headaches.",
            "The spray is 100% effective.",
        ],
    )
    def test_risky_claims_are_flagged_high(self, text):
        [issue] = analyze_claims(make_state(text))["extracted_issues"]
        assert issue.category == "claims_verification"
        assert issue.severity == "high"
        assert issue.location == "claim_0"

    def test_claim_without_trigger_word_is_not_flagged(self):
        assert analyze_claims(make_state("The best coffee in town."))["extracted_issues"] == []

    def test_clean_text(self, sample_transcript):
        assert analyze_claims(make_state(sample_transcript))["extracted_issues"] == []


class TestVisualStep:
    @pytest.mark.parametrize("word", ["OFFICIAL", "EXCLUSIVE", "CERTIFIED"])
    def test_protected_term_in_heading_is_flagged(self, word):
        state = analyze_visual_elements(make_state(f"{word} PARTNER", "ocr"))
        [issue] = state["extracted_issues"]
        assert issue.category == "brand_guidelines"
        assert issue.severity == "medium"

    def test_lowercase_line_is_not_a_heading(self):
        state = analyze_visual_elements(make_state("official partner", "ocr"))
        assert state["extracted_issues"] == []

    def test_transcripts_skip_visual_checks(self):
        state = analyze_visual_elements(make_state("OFFICIAL PARTNER"))
        assert state["extracted_issues"] == []


class TestReportStep:
    def test_transcript_report_carries_transcript_id(self):
        state = make_state("text", transcript_id="tx_1", document_id="doc_1")
        report = generate_report(state)["report"]
        assert (report.transcript_id, report.document_id) == ("tx_1", None)

    def test_ocr_report_carries_document_id(self):
        state = make_state("text", "ocr", transcript_id="tx_1", document_id="doc_1")
        report = generate_report(state)["report"]
        assert (report.transcript_id, report.document_id) == (None, "doc_1")


class TestAgent:
    def test_sync_and_async_agree(self):
        agent = ComplianceAgent()
        text = "This cream is guaranteed to work."
        sync_report = agent.analyze_sync(text, transcript_id="tx_1")
        async_report = asyncio.run(agent.analyze(text, transcript_id="tx_1"))
        assert sync_report.overall_compliance_score == async_report.overall_compliance_score
        assert sync_report.transcript_id == async_report.transcript_id == "tx_1"
