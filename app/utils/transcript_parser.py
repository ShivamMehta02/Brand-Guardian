"""Transcript parsing utilities."""

import re
from typing import List, Dict, Any


def parse_transcript(transcript_text: str) -> Dict[str, Any]:
    """
    Parse transcript text into structured format.

    Args:
        transcript_text: Raw transcript text

    Returns:
        Dictionary with parsed transcript data
    """
    segments = []
    lines = transcript_text.split("\n")

    for i, line in enumerate(lines):
        if line.strip():
            segments.append({"index": i, "text": line.strip()})

    return {
        "total_lines": len(lines),
        "segments": segments,
        "word_count": len(transcript_text.split()),
    }


def extract_claims(transcript_text: str) -> List[str]:
    """
    Extract potential brand claims from transcript.

    Args:
        transcript_text: Raw transcript text

    Returns:
        List of potential claims
    """
    # Simple heuristic: sentences with common claim patterns
    claim_patterns = [
        r"(?:is|are|will)\s+(?:guaranteed|proven|certified|awarded|clinically tested)",
        r"(?:best|fastest|most|only|unique)",
        r"\d+%\s+(?:guaranteed|effective|proven)",
        r"(?:cure|treat|heal|prevent)\s+(?:all|any|every)",
    ]

    claims = []
    for pattern in claim_patterns:
        matches = re.finditer(pattern, transcript_text, re.IGNORECASE)
        for match in matches:
            # Extract surrounding context
            start = max(0, match.start() - 50)
            end = min(len(transcript_text), match.end() + 50)
            context = transcript_text[start:end].strip()
            claims.append(context)

    return list(set(claims))  # Remove duplicates


def identify_brand_mentions(transcript_text: str) -> Dict[str, List[str]]:
    """
    Identify brand mentions and context in transcript.

    Args:
        transcript_text: Raw transcript text

    Returns:
        Dictionary with brand mentions and their contexts
    """
    mentions = {
        "competitor_mentions": [],
        "product_mentions": [],
        "generic_references": [],
    }

    # Placeholder implementation
    # In production, this would use more sophisticated NLP

    return mentions


def extract_keywords(text: str, keywords: List[str]) -> List[str]:
    """Extract lines containing specific keywords."""
    matches = []
    for line in text.split('\n'):
        line_stripped = line.strip()
        if not line_stripped:
            continue
        line_lower = line_stripped.lower()
        for kw in keywords:
            if kw.lower() in line_lower:
                matches.append(line_stripped)
                break
    return matches


def count_speakers(transcript_text: str) -> int:
    """Count unique speakers in transcript."""
    speaker_pattern = r'^Speaker\s+[A-Z]:|^[A-Z][a-z]+\s*:'
    speakers = set()
    for line in transcript_text.split('\n'):
        match = re.match(speaker_pattern, line)
        if match:
            speakers.add(match.group(0))
    return len(speakers)


class TranscriptParser:
    """Transcript parser class interface."""

    @staticmethod
    def parse(text: str) -> Dict[str, Any]:
        """Parse transcript text."""
        return parse_transcript(text)

    @staticmethod
    def extract_keywords(text: str, keywords: List[str]) -> List[str]:
        """Extract keywords from transcript."""
        return extract_keywords(text, keywords)

    @staticmethod
    def extract_claims(text: str) -> List[str]:
        """Extract claims from transcript."""
        return extract_claims(text)

    @staticmethod
    def count_speakers(text: str) -> int:
        """Count speakers in transcript."""
        return count_speakers(text)
