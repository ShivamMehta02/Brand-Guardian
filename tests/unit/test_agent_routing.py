import pytest

pytestmark = pytest.mark.unit


class AgentRouter:
    """Route compliance analysis to appropriate agent."""

    @staticmethod
    def route(input_data):
        if not input_data:
            raise ValueError("Input data cannot be empty")

        input_type = input_data.get("type", "").lower()
        content_length = len(str(input_data.get("content", "")))

        if input_type not in ["transcript", "document", "ocr"]:
            raise ValueError(f"Unknown input type: {input_type}")

        routing_map = {
            "transcript": "speech_analysis_agent",
            "document": "document_agent",
            "ocr": "vision_agent",
        }

        agent = routing_map.get(input_type)

        if content_length > 50000:
            return {"agent": agent, "mode": "streaming"}
        elif content_length > 10000:
            return {"agent": agent, "mode": "batch"}
        else:
            return {"agent": agent, "mode": "direct"}

    @staticmethod
    def validate_input(data):
        required_fields = ["type", "content"]
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")
        return True


class TestAgentRouting:
    def test_route_transcript(self):
        """Test routing transcript input."""
        result = AgentRouter.route({"type": "transcript", "content": "Hello world"})
        assert result["agent"] == "speech_analysis_agent"
        assert result["mode"] == "direct"

    def test_route_document(self):
        """Test routing document input."""
        result = AgentRouter.route({"type": "document", "content": "Policy"})
        assert result["agent"] == "document_agent"
        assert result["mode"] == "direct"

    def test_route_ocr(self):
        """Test routing OCR input."""
        result = AgentRouter.route({"type": "ocr", "content": "OCR"})
        assert result["agent"] == "vision_agent"
        assert result["mode"] == "direct"

    def test_route_case_insensitive(self):
        """Test routing is case-insensitive."""
        result = AgentRouter.route({"type": "TRANSCRIPT", "content": "test"})
        assert result["agent"] == "speech_analysis_agent"

        result = AgentRouter.route({"type": "DocUmEnT", "content": "test"})
        assert result["agent"] == "document_agent"

    def test_route_batch_mode_large_content(self):
        """Test batch mode for large content."""
        large_content = "x" * 15000
        result = AgentRouter.route({"type": "transcript", "content": large_content})
        assert result["mode"] == "batch"

    def test_route_streaming_mode_very_large_content(self):
        """Test streaming mode for very large content."""
        huge_content = "x" * 100000
        result = AgentRouter.route({"type": "transcript", "content": huge_content})
        assert result["mode"] == "streaming"

    def test_route_empty_input_raises_error(self):
        """Test empty input raises error."""
        with pytest.raises(ValueError, match="Input data cannot be empty"):
            AgentRouter.route({})

    def test_route_unknown_type_raises_error(self):
        """Test unknown input type raises error."""
        with pytest.raises(ValueError, match="Unknown input type"):
            AgentRouter.route({"type": "unknown", "content": "test"})

    def test_validate_input_valid(self):
        """Test valid input validation."""
        data = {"type": "transcript", "content": "test content"}
        assert AgentRouter.validate_input(data) is True

    def test_validate_input_missing_type(self):
        """Test validation fails without type."""
        data = {"content": "test content"}
        with pytest.raises(ValueError, match="Missing required field: type"):
            AgentRouter.validate_input(data)

    def test_validate_input_missing_content(self):
        """Test validation fails without content."""
        data = {"type": "transcript"}
        with pytest.raises(ValueError, match="Missing required field: content"):
            AgentRouter.validate_input(data)

    @pytest.mark.parametrize(
        "size,expected_mode",
        [
            (100, "direct"),
            (5000, "direct"),
            (10001, "batch"),
            (50000, "batch"),
            (50001, "streaming"),
        ],
    )
    def test_mode_selection_by_size(self, size, expected_mode):
        """Test mode selection based on content size."""
        result = AgentRouter.route({"type": "transcript", "content": "x" * size})
        assert result["mode"] == expected_mode

    @pytest.mark.parametrize("input_type", ["transcript", "document", "ocr"])
    def test_all_input_types_routed(self, input_type):
        """Test all input types are routed successfully."""
        result = AgentRouter.route({"type": input_type, "content": "test"})
        assert result["agent"] is not None
        assert result["mode"] is not None
