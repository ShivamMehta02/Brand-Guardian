import re

import pytest

pytestmark = pytest.mark.unit


class OCRParser:
    """Parse and validate OCR extracted text."""

    @staticmethod
    def parse(ocr_text):
        if not ocr_text or not ocr_text.strip():
            raise ValueError("OCR text cannot be empty")

        lines = [ln.strip() for ln in ocr_text.split("\n") if ln.strip()]

        return {
            "text": ocr_text,
            "lines": lines,
            "line_count": len(lines),
            "character_count": len(ocr_text),
        }

    @staticmethod
    def extract_certifications(ocr_text):
        """Extract certification mentions - parse individual certifications."""
        cert_patterns = [
            r"ISO\s+\d{5}(?::\d{4})?",
            r"SOC\s+\d+\s+Type\s+[IVX]+",
            r"GDPR\s+Compliant",
            r"HIPAA",
            r"PCI\s+DSS",
        ]
        certs = []
        for pattern in cert_patterns:
            matches = re.findall(pattern, ocr_text, re.IGNORECASE)
            certs.extend(matches)
        return certs

    @staticmethod
    def extract_dates(ocr_text):
        """Extract date references."""
        date_pattern = r"\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}"
        matches = re.findall(date_pattern, ocr_text)
        return matches


class TestOCRParser:
    def test_parse_valid_ocr(self, sample_ocr_text):
        """Test parsing valid OCR text."""
        result = OCRParser.parse(sample_ocr_text)
        assert result["line_count"] > 0
        assert result["character_count"] > 0

    def test_parse_empty_ocr_raises_error(self, sample_empty_input):
        """Test empty OCR text raises error."""
        with pytest.raises(ValueError, match="OCR text cannot be empty"):
            OCRParser.parse(sample_empty_input)

    def test_parse_whitespace_only(self):
        """Test whitespace-only OCR raises error."""
        with pytest.raises(ValueError, match="OCR text cannot be empty"):
            OCRParser.parse("   \n\t\n   ")

    def test_extract_certifications_found(self, sample_ocr_text):
        """Test certification extraction."""
        certs = OCRParser.extract_certifications(sample_ocr_text)
        assert len(certs) > 0
        assert any("ISO" in cert for cert in certs)
        assert any("SOC" in cert for cert in certs)
        assert any("GDPR" in cert for cert in certs)

    def test_extract_certifications_none(self):
        """Test certification extraction with no certifications."""
        text = "This document contains no certifications whatsoever."
        certs = OCRParser.extract_certifications(text)
        assert len(certs) == 0

    def test_extract_dates(self, sample_ocr_text):
        """Test date extraction."""
        dates = OCRParser.extract_dates(sample_ocr_text)
        assert len(dates) > 0

    def test_extract_dates_format_yyyy_mm_dd(self):
        """Test date extraction YYYY-MM-DD format."""
        text = "Last audit: 2026-03-15 and next: 2026-09-15"
        dates = OCRParser.extract_dates(text)
        assert len(dates) == 2
        assert "2026-03-15" in dates
        assert "2026-09-15" in dates

    def test_extract_dates_format_mm_dd_yyyy(self):
        """Test date extraction MM/DD/YYYY format."""
        text = "Report date: 03/15/2026 and review: 09/15/2026"
        dates = OCRParser.extract_dates(text)
        assert len(dates) == 2

    def test_extract_dates_none(self):
        """Test date extraction with no dates."""
        text = "This document has no dates in it."
        dates = OCRParser.extract_dates(text)
        assert len(dates) == 0

    @pytest.mark.parametrize(
        "cert_text,expected_count",
        [
            ("ISO 27001:2022", 1),
            ("ISO 27001:2022 and SOC 2 Type II", 2),
            ("No certifications here", 0),
        ],
    )
    def test_parse_certifications_count(self, cert_text, expected_count):
        """Test certification count detection."""
        certs = OCRParser.extract_certifications(cert_text)
        assert len(certs) == expected_count

    def test_parse_very_long_ocr_text(self, sample_very_long_text):
        """Test parsing very long OCR text."""
        result = OCRParser.parse(sample_very_long_text)
        assert result["character_count"] > 10000
