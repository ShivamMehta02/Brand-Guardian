"""OCR text parsing utilities."""

import re
from typing import Dict, List, Any


def parse_ocr_text(ocr_text: str) -> Dict[str, Any]:
    """
    Parse OCR-extracted text into structured format.

    Args:
        ocr_text: Raw OCR text from document/image

    Returns:
        Dictionary with parsed OCR data
    """
    lines = ocr_text.split("\n")
    cleaned_lines = [line.strip() for line in lines if line.strip()]

    return {
        "total_lines": len(cleaned_lines),
        "lines": cleaned_lines,
        "text_density": calculate_text_density(ocr_text),
        "detected_languages": detect_languages(ocr_text),
    }


def calculate_text_density(text: str) -> float:
    """
    Calculate text density (non-whitespace characters / total characters).

    Args:
        text: Input text

    Returns:
        Text density score 0-1
    """
    if not text:
        return 0.0
    non_whitespace = len(text.replace(" ", "").replace("\n", "").replace("\t", ""))
    return non_whitespace / len(text)


def detect_languages(text: str) -> List[str]:
    """
    Detect languages in text (placeholder implementation).

    Args:
        text: Input text

    Returns:
        List of detected language codes
    """
    # Placeholder: in production use langdetect or similar
    languages = []
    if any(ord(char) > 127 for char in text):
        languages.append("non-ascii")
    if re.search(r"[a-z]", text, re.IGNORECASE):
        languages.append("latin")
    return languages if languages else ["unknown"]


def extract_visual_elements(ocr_text: str) -> Dict[str, List[str]]:
    """
    Extract potential visual elements mentioned in OCR text.

    Args:
        ocr_text: Raw OCR text

    Returns:
        Dictionary with detected visual elements
    """
    elements = {
        "headings": [],
        "emphasized_text": [],
        "numerical_values": [],
    }

    lines = ocr_text.split("\n")
    for line in lines:
        line_stripped = line.strip()

        # Detect headings (all caps, short lines)
        if line_stripped.isupper() and len(line_stripped) < 100:
            elements["headings"].append(line_stripped)

        # Detect numerical values
        numbers = re.findall(r"\d+(?:%|€|\$)?", line_stripped)
        if numbers:
            elements["numerical_values"].extend(numbers)

    return elements


def extract_certifications(text: str) -> List[str]:
    """Extract ISO/SOC certifications from text."""
    cert_patterns = [
        r'ISO\s+\d{5}(?::\d{4})?',
        r'SOC\s+\d+\s+Type\s+[IVX]+',
        r'GDPR\s+Compliant',
    ]
    certs = []
    for pattern in cert_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        certs.extend(matches)
    return certs


def extract_dates(text: str) -> List[str]:
    """Extract dates from text."""
    date_patterns = [
        r'\d{4}-\d{2}-\d{2}',
        r'\d{2}/\d{2}/\d{4}',
    ]
    dates = []
    for pattern in date_patterns:
        matches = re.findall(pattern, text)
        dates.extend(matches)
    return dates


class OCRParser:
    """OCR parser class interface."""

    @staticmethod
    def parse(text: str) -> Dict[str, Any]:
        """Parse OCR text."""
        result = parse_ocr_text(text)
        result["character_count"] = len(text)
        return result

    @staticmethod
    def extract_certifications(text: str) -> List[str]:
        """Extract certifications from text."""
        return extract_certifications(text)

    @staticmethod
    def extract_dates(text: str) -> List[str]:
        """Extract dates from text."""
        return extract_dates(text)
