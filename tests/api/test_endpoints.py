import pytest

from app import main

pytestmark = pytest.mark.api


def transcript(text, **extra):
    return {"transcript": {"transcript_text": text, **extra}}


def ocr(text, **extra):
    return {"ocr": {"ocr_text": text, **extra}}


class TestInfoEndpoints:
    def test_health(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {
            "status": "ok",
            "service": "Brand Guardian Compliance System",
            "version": "1.0.0",
        }

    def test_root_lists_endpoints(self, client):
        body = client.get("/").json()
        assert body["endpoints"] == {"health": "/health", "analyze": "/analyze", "docs": "/docs"}

    def test_openapi_schema_has_analyze(self, client):
        assert "/analyze" in client.get("/openapi.json").json()["paths"]


class TestAnalyze:
    def test_clean_transcript(self, client):
        body = client.post("/analyze", json=transcript("We sell shoes.", transcript_id="tx_1"))
        assert body.status_code == 200
        data = body.json()
        assert data["success"] is True
        assert data["error"] is None
        assert data["report"]["overall_compliance_score"] == 100
        assert data["report"]["overall_status"] == "compliant"
        assert data["report"]["transcript_id"] == "tx_1"

    @pytest.mark.parametrize(
        "text",
        [
            "This cream is guaranteed to work.",
            "Our tea can cure all headaches.",
            "The spray is 100% effective.",
        ],
    )
    def test_risky_claim_in_transcript(self, client, text):
        report = client.post("/analyze", json=transcript(text)).json()["report"]
        [issue] = report["issues_found"]
        assert issue["category"] == "claims_verification"
        assert issue["severity"] == "high"
        assert report["overall_compliance_score"] == 85

    def test_protected_heading_in_ocr(self, client):
        payload = ocr("OFFICIAL PARTNER\nnew flavours", document_id="doc_1")
        report = client.post("/analyze", json=payload).json()["report"]
        assert report["document_id"] == "doc_1"
        assert [i["category"] for i in report["issues_found"]] == ["brand_guidelines"]
        assert report["overall_compliance_score"] == 92

    def test_unicode_text(self, client):
        response = client.post("/analyze", json=transcript("Résumé, émojis 🔒 and ñ."))
        assert response.status_code == 200
        assert response.json()["success"] is True


class TestValidation:
    def test_no_input_is_400(self, client):
        response = client.post("/analyze", json={})
        assert response.status_code == 400
        assert response.json()["detail"] == (
            "At least one of 'transcript' or 'ocr' must be provided"
        )

    @pytest.mark.parametrize(
        "payload",
        [
            {"transcript": {}},
            {"ocr": {"document_id": "doc_1"}},
            {"transcript": {"transcript_text": 123}},
            {"transcript": "not an object"},
        ],
    )
    def test_bad_payload_is_422(self, client, payload):
        assert client.post("/analyze", json=payload).status_code == 422

    def test_invalid_json_is_422(self, client):
        response = client.post(
            "/analyze", content="{not json", headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

    def test_get_is_not_allowed(self, client):
        assert client.get("/analyze").status_code == 405


class TestErrors:
    def test_agent_failure_returns_error_body(self, client, monkeypatch):
        def boom(**_):
            raise RuntimeError("model unavailable")

        monkeypatch.setattr(main.compliance_agent, "analyze_sync", boom)
        response = client.post("/analyze", json=transcript("anything"))
        assert response.status_code == 200
        assert response.json() == {
            "success": False,
            "report": None,
            "error": "Analysis failed: model unavailable",
        }


class TestKnownIssues:
    @pytest.mark.xfail(strict=True, reason="Known issue: OCR is ignored when a transcript is sent")
    def test_both_inputs_are_analyzed(self, client):
        payload = {**transcript("We sell shoes."), **ocr("OFFICIAL PARTNER")}
        report = client.post("/analyze", json=payload).json()["report"]
        assert report["total_issues"] == 1
