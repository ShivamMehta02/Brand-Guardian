import pytest

from app.utils.ocr_parser import (
    OCRParser,
    calculate_text_density,
    detect_languages,
    extract_certifications,
    extract_dates,
    extract_visual_elements,
    parse_ocr_text,
)

pytestmark = pytest.mark.unit


class TestParseOCR:
    def test_keeps_stripped_non_empty_lines(self):
        result = parse_ocr_text("  FIRST  \n\n second ")
        assert result["lines"] == ["FIRST", "second"]
        assert result["total_lines"] == 2

    def test_sample_document(self, sample_ocr_text):
        result = parse_ocr_text(sample_ocr_text)
        assert result["total_lines"] == 10
        assert result["detected_languages"] == ["latin"]

    def test_class_parse_adds_character_count(self):
        assert OCRParser.parse("abc")["character_count"] == 3


class TestDensityAndLanguage:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [("", 0.0), ("abc", 1.0), ("ab  ", 0.5), ("a\nb\t", 0.5)],
    )
    def test_text_density(self, text, expected):
        assert calculate_text_density(text) == expected

    @pytest.mark.parametrize(
        ("text", "expected"),
        [("hello", ["latin"]), ("12345", ["unknown"]), ("café", ["non-ascii", "latin"])],
    )
    def test_detect_languages(self, text, expected):
        assert detect_languages(text) == expected


class TestVisualElements:
    def test_all_caps_lines_are_headings(self):
        elements = extract_visual_elements("OFFICIAL STORE\nregular text\nSALE 50%")
        assert elements["headings"] == ["OFFICIAL STORE", "SALE 50%"]

    def test_long_caps_lines_are_not_headings(self):
        assert extract_visual_elements("A" * 100)["headings"] == []

    def test_numbers_keep_percent_and_currency(self):
        elements = extract_visual_elements("Save 50% today\nOnly 20€ or 30$")
        assert elements["numerical_values"] == ["50%", "20€", "30$"]

    def test_sample_document_headings(self, sample_ocr_text):
        headings = extract_visual_elements(sample_ocr_text)["headings"]
        assert headings == ["COMPLIANCE REPORT - 2026", "CERTIFICATIONS:", "- ISO 27001:2022"]


class TestCertificationsAndDates:
    def test_sample_document_certifications(self, sample_ocr_text):
        assert extract_certifications(sample_ocr_text) == [
            "ISO 27001:2022",
            "SOC 2 Type II",
            "GDPR Compliant",
        ]

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("iso 27001", ["iso 27001"]),
            ("SOC 1 Type I", ["SOC 1 Type I"]),
            ("ISO 9001", []),
            ("no certificates here", []),
        ],
    )
    def test_certification_patterns(self, text, expected):
        assert extract_certifications(text) == expected

    def test_both_date_formats(self):
        assert extract_dates("From 2026-03-15 to 09/15/2026") == ["2026-03-15", "09/15/2026"]

    def test_no_dates(self):
        assert extract_dates("sometime next spring") == []

    def test_class_interface_delegates(self, sample_ocr_text):
        assert OCRParser.extract_dates(sample_ocr_text) == ["2026-03-15", "2026-09-15"]
        assert len(OCRParser.extract_certifications(sample_ocr_text)) == 3
