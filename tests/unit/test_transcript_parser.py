import pytest

from app.utils.transcript_parser import (
    TranscriptParser,
    count_speakers,
    extract_claims,
    extract_keywords,
    identify_brand_mentions,
    parse_transcript,
)

pytestmark = pytest.mark.unit


class TestParseTranscript:
    def test_counts_lines_words_and_segments(self):
        result = parse_transcript("Hello there\n\nSecond line here")
        assert result["total_lines"] == 3
        assert result["word_count"] == 5
        assert result["segments"] == [
            {"index": 0, "text": "Hello there"},
            {"index": 2, "text": "Second line here"},
        ]

    def test_segments_are_stripped(self):
        result = parse_transcript("   padded line   ")
        assert result["segments"] == [{"index": 0, "text": "padded line"}]

    def test_empty_text(self):
        result = parse_transcript("")
        assert result == {"total_lines": 1, "segments": [], "word_count": 0}

    def test_sample_transcript(self, sample_transcript):
        result = parse_transcript(sample_transcript)
        assert len(result["segments"]) == 6
        assert result["segments"][0]["text"].startswith("Speaker 1:")

    def test_very_long_text(self, sample_very_long_text):
        assert parse_transcript(sample_very_long_text)["word_count"] == 2500


class TestExtractClaims:
    @pytest.mark.parametrize(
        "text",
        [
            "This cream is guaranteed to work.",
            "The formula is clinically tested on volunteers.",
            "The fastest charger on sale.",
            "The spray is 100% effective.",
            "It can cure all headaches.",
            "Drops that prevent every cold.",
        ],
    )
    def test_each_pattern_finds_a_claim(self, text):
        assert extract_claims(text) == [text]

    def test_case_insensitive(self):
        assert extract_claims("THIS IS GUARANTEED.") == ["THIS IS GUARANTEED."]

    def test_no_claims(self):
        assert extract_claims("We sell shoes in three colours.") == []

    def test_identical_contexts_are_deduplicated(self):
        assert len(extract_claims("The best and the best.")) == 1

    def test_context_is_fifty_characters_each_side(self):
        text = "a" * 200 + " is guaranteed " + "b" * 200
        [claim] = extract_claims(text)
        assert claim == ("a" * 49 + " is guaranteed " + "b" * 49).strip()

    def test_separate_claims_stay_separate(self):
        filler = " filler" * 20
        text = f"Kit A is guaranteed.{filler} Kit B is proven."
        assert len(extract_claims(text)) == 2


class TestKeywordsAndSpeakers:
    def test_extract_keywords_case_insensitive(self):
        text = "Our GDPR policy\nnothing here\nencryption at rest"
        assert extract_keywords(text, ["gdpr", "Encryption"]) == [
            "Our GDPR policy",
            "encryption at rest",
        ]

    def test_line_with_two_keywords_returned_once(self):
        assert extract_keywords("gdpr and encryption", ["gdpr", "encryption"]) == [
            "gdpr and encryption"
        ]

    def test_extract_keywords_skips_blank_lines(self):
        assert extract_keywords("\n   \n", ["anything"]) == []

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("Speaker A: hi\nSpeaker B: hello\nSpeaker A: bye", 2),
            ("Alice: hi\nBob: hey\nAlice: ok", 2),
            ("no speakers in this text", 0),
            ("   Alice: indented lines are not counted", 0),
        ],
    )
    def test_count_speakers(self, text, expected):
        assert count_speakers(text) == expected

    def test_brand_mentions_placeholder_returns_empty_buckets(self):
        assert identify_brand_mentions("anything") == {
            "competitor_mentions": [],
            "product_mentions": [],
            "generic_references": [],
        }

    def test_class_interface_delegates(self):
        text = "Alice: this is guaranteed"
        assert TranscriptParser.parse(text) == parse_transcript(text)
        assert TranscriptParser.extract_claims(text) == extract_claims(text)
        assert TranscriptParser.count_speakers(text) == 1
        assert TranscriptParser.extract_keywords(text, ["alice"]) == [text]
