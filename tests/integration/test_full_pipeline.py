import pytest

from app.utils.report_schema import calculate_compliance_score, determine_compliance_status

pytestmark = pytest.mark.integration

FILLER = " filler" * 20


def analyze(client, payload):
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True, body["error"]
    return body["report"]


def assert_consistent(report):
    """Every report must agree with itself and with the scoring rules."""
    issues = report["issues_found"]
    severities = [i["severity"] for i in issues]
    weights = {"critical": 25, "high": 15, "medium": 8, "low": 2}
    assert report["total_issues"] == len(issues)
    assert report["critical_issues"] == severities.count("critical")
    expected = max(0, 100 - sum(weights[s] for s in severities))
    assert report["overall_compliance_score"] == expected
    has_critical = "critical" in severities
    assert report["overall_status"] == (
        "non_compliant"
        if has_critical or expected < 70
        else "needs_review"
        if expected < 85
        else "compliant"
    )
    assert len({i["issue_id"] for i in issues}) == len(issues)


class TestEndToEnd:
    def test_sample_transcript_is_compliant(self, client, sample_transcript):
        report = analyze(
            client, {"transcript": {"transcript_text": sample_transcript, "transcript_id": "t1"}}
        )
        assert_consistent(report)
        assert report["overall_status"] == "compliant"
        assert report["transcript_id"] == "t1"

    def test_sample_document_is_compliant(self, client, sample_ocr_text):
        report = analyze(client, {"ocr": {"ocr_text": sample_ocr_text, "document_id": "d1"}})
        assert_consistent(report)
        assert report["total_issues"] == 0
        assert report["document_id"] == "d1"

    def test_billboard_with_claim_and_protected_heading(self, client):
        text = "OFFICIAL PARTNER OF THE CITY MARATHON\n100% GUARANTEED RESULTS\nNew flavours"
        report = analyze(client, {"ocr": {"ocr_text": text}})
        assert_consistent(report)
        assert sorted(i["severity"] for i in report["issues_found"]) == ["high", "medium"]
        assert report["overall_compliance_score"] == 77
        assert report["overall_status"] == "needs_review"

    def test_ad_with_several_claims(self, client):
        text = (
            "Dermatologists say our serum is clinically tested. It is proven to treat every "
            "type of acne. The only cream you will ever need, 100% effective in four weeks."
        )
        report = analyze(client, {"transcript": {"transcript_text": text}})
        assert_consistent(report)
        assert report["overall_compliance_score"] == 70
        assert report["overall_status"] == "needs_review"

    def test_many_claims_floor_the_score_at_zero(self, client):
        text = FILLER.join(f"Kit {i} is guaranteed to work." for i in range(8))
        report = analyze(client, {"transcript": {"transcript_text": text}})
        assert_consistent(report)
        assert report["total_issues"] == 8
        assert report["overall_compliance_score"] == 0
        assert report["overall_status"] == "non_compliant"

    def test_very_long_input(self, client, sample_very_long_text):
        report = analyze(client, {"transcript": {"transcript_text": sample_very_long_text}})
        assert_consistent(report)
        assert report["overall_status"] == "compliant"

    @pytest.mark.parametrize(
        ("issue_count", "status"),
        [(0, "compliant"), (1, "compliant"), (2, "needs_review"), (3, "non_compliant")],
    )
    def test_status_follows_number_of_claims(self, client, issue_count, status):
        text = FILLER.join(f"Kit {i} is guaranteed to work." for i in range(issue_count))
        report = analyze(client, {"transcript": {"transcript_text": text or "Plain text."}})
        assert report["total_issues"] == issue_count
        assert report["overall_status"] == status

    def test_reports_get_unique_ids(self, client):
        payload = {"transcript": {"transcript_text": "Plain text."}}
        ids = {analyze(client, payload)["report_id"] for _ in range(5)}
        assert len(ids) == 5

    def test_scoring_helpers_match_the_api(self, client, make_issue):
        report = analyze(client, {"transcript": {"transcript_text": "It is guaranteed."}})
        issues = [make_issue("high")]
        assert report["overall_compliance_score"] == calculate_compliance_score(issues)
        assert report["overall_status"] == determine_compliance_status(85, issues)


class TestKnownIssues:
    @pytest.mark.xfail(
        strict=True, reason="Known issue: one high-severity claim still scores as compliant"
    )
    def test_high_severity_claim_needs_review(self, client):
        text = "Our new product is 100% guaranteed to cure all diseases."
        report = analyze(client, {"transcript": {"transcript_text": text}})
        assert report["overall_status"] != "compliant"
