"""
Unit tests for the financial extraction tool.
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from app.tools.financial_extraction_tool import FinancialExtractionTool


class TestFinancialExtractionTool:
    """Test cases for FinancialExtractionTool."""

    @pytest.fixture
    def extraction_tool(self):
        """Create a FinancialExtractionTool instance for testing."""
        # Create a mock schema class
        class MockSchema:
            @classmethod
            def model_json_schema(cls):
                return {"type": "object", "properties": {"revenue": {"type": "string"}}}
        
        return FinancialExtractionTool(
            model="gpt-4",
            provider="openai", 
            schema=MockSchema
        )

    def test_tool_initialization(self, extraction_tool):
        """Test that FinancialExtractionTool initializes correctly."""
        assert extraction_tool is not None
        assert extraction_tool.model == "gpt-4"
        assert extraction_tool.provider == "openai"
        assert hasattr(extraction_tool, 'run')

    @patch('app.tools.financial_extraction_tool.litellm.completion')
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_run_with_structured_output(self, mock_completion, extraction_tool):
        """Test running extraction with structured output."""
        # Mock the LiteLLM response
        mock_completion.return_value = {
            "choices": [{
                "message": {
                    "parsed": {"revenue": "1.2 billion"},
                    "content": '{"revenue": "1.2 billion"}'
                }
            }]
        }
        
        chunk = "Revenue for Q4 2023 was $1.2 billion"
        schema_json = '{"type": "object", "properties": {"revenue": {"type": "string"}}}'
        
        result = extraction_tool.run(chunk, schema_json)
        
        assert result == {"revenue": "1.2 billion"}
        mock_completion.assert_called_once()

    @patch('app.tools.financial_extraction_tool.litellm.completion')
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_run_without_parsed_response(self, mock_completion, extraction_tool):
        """Test running extraction when no parsed response is available."""
        # Mock the LiteLLM response without parsed field
        mock_completion.return_value = {
            "choices": [{
                "message": {
                    "content": '{"revenue": "1.2 billion"}'
                }
            }]
        }
        
        chunk = "Revenue for Q4 2023 was $1.2 billion"
        schema_json = '{"type": "object", "properties": {"revenue": {"type": "string"}}}'
        
        result = extraction_tool.run(chunk, schema_json)
        
        assert result == {"revenue": "1.2 billion"}

    @patch('app.tools.financial_extraction_tool.litellm.completion')
    @patch.dict('os.environ', {'ANTHROPIC_API_KEY': 'test-key'})
    def test_run_with_anthropic_provider(self, mock_completion):
        """Test running extraction with Anthropic provider."""
        class MockSchema:
            @classmethod
            def model_json_schema(cls):
                return {"type": "object", "properties": {"revenue": {"type": "string"}}}
        
        tool = FinancialExtractionTool(
            model="claude-3-sonnet",
            provider="anthropic",
            schema=MockSchema
        )
        
        mock_completion.return_value = {
            "choices": [{
                "message": {
                    "parsed": {"revenue": "1.2 billion"},
                    "content": '{"revenue": "1.2 billion"}'
                }
            }]
        }
        
        chunk = "Revenue for Q4 2023 was $1.2 billion"
        schema_json = '{"type": "object", "properties": {"revenue": {"type": "string"}}}'
        
        result = tool.run(chunk, schema_json)
        
        assert result == {"revenue": "1.2 billion"}

    def test_run_with_unknown_provider(self, extraction_tool):
        """Test running extraction with unknown provider."""
        tool = FinancialExtractionTool(
            model="test-model",
            provider="unknown",
            schema=type("MockSchema", (), {})
        )
        
        chunk = "Some text"
        schema_json = "{}"
        
        with pytest.raises(ValueError, match="Unknown provider"):
            tool.run(chunk, schema_json)

    @patch('app.tools.financial_extraction_tool.litellm.completion')
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_run_with_invalid_json_response(self, mock_completion, extraction_tool):
        """Test running extraction with invalid JSON response."""
        mock_completion.return_value = {
            "choices": [{
                "message": {
                    "content": 'invalid json response'
                }
            }]
        }
        
        chunk = "Some financial text"
        schema_json = '{"type": "object"}'
        
        result = extraction_tool.run(chunk, schema_json)
        
        assert result == {}