import pytest

pytestmark = pytest.mark.unit


class TranscriptParser:
    """Parse and validate video transcripts."""

    @staticmethod
    def parse(transcript_text):
        if not transcript_text or not transcript_text.strip():
            raise ValueError("Transcript cannot be empty")

        lines = transcript_text.strip().split("\n")
        speakers = set()
        for line in lines:
            if ":" in line:
                speaker = line.split(":")[0].strip()
                if speaker.startswith("Speaker"):
                    speakers.add(speaker)

        return {
            "text": transcript_text,
            "line_count": len([ln for ln in lines if ln.strip()]),
            "speaker_count": len(speakers),
            "character_count": len(transcript_text),
        }

    @staticmethod
    def extract_keywords(transcript_text, keywords):
        """Extract sentences containing keywords."""
        sentences = transcript_text.split(".")
        matches = []
        for sentence in sentences:
            for keyword in keywords:
                if keyword.lower() in sentence.lower():
                    matches.append(sentence.strip())
                    break
        return matches


class TestTranscriptParser:
    def test_parse_valid_transcript(self, sample_transcript):
        """Test parsing valid transcript."""
        result = TranscriptParser.parse(sample_transcript)
        assert result["speaker_count"] > 0
        assert result["character_count"] > 0
        assert result["line_count"] > 0

    def test_parse_empty_transcript_raises_error(self, sample_empty_input):
        """Test empty transcript raises error."""
        with pytest.raises(ValueError, match="Transcript cannot be empty"):
            TranscriptParser.parse(sample_empty_input)

    def test_parse_whitespace_only_raises_error(self):
        """Test whitespace-only transcript raises error."""
        with pytest.raises(ValueError, match="Transcript cannot be empty"):
            TranscriptParser.parse("   \n\t\n   ")

    def test_extract_keywords_found(self, sample_transcript):
        """Test keyword extraction finds matching content."""
        keywords = ["encryption", "GDPR", "Azure"]
        matches = TranscriptParser.extract_keywords(sample_transcript, keywords)
        assert len(matches) > 0
        assert any("encryption" in m.lower() for m in matches)

    def test_extract_keywords_case_insensitive(self, sample_transcript):
        """Test keyword extraction is case-insensitive."""
        keywords = ["ENCRYPTION", "gdpr"]
        matches = TranscriptParser.extract_keywords(sample_transcript, keywords)
        assert len(matches) > 0

    def test_extract_keywords_not_found(self, sample_transcript):
        """Test keyword extraction with non-existent keywords."""
        keywords = ["xyzabc", "nonexistent"]
        matches = TranscriptParser.extract_keywords(sample_transcript, keywords)
        assert len(matches) == 0

    @pytest.mark.parametrize(
        "text,expected_count",
        [
            ("Speaker A: Hello.", 1),
            ("Speaker A: Hello.\nSpeaker B: Hi.", 2),
            ("No speakers here.", 0),
        ],
    )
    def test_parse_speaker_count(self, text, expected_count):
        """Test speaker count detection."""
        result = TranscriptParser.parse(text)
        assert result["speaker_count"] == expected_count

    def test_parse_very_long_transcript(self, sample_very_long_text):
        """Test parsing very long transcripts."""
        result = TranscriptParser.parse(sample_very_long_text)
        assert result["character_count"] > 10000
        assert result["line_count"] > 0
