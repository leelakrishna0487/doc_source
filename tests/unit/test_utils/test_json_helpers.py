"""
Unit tests for JSON helper utilities.
"""
import pytest
import json
from unittest.mock import patch, mock_open
from app.utils.json_helpers import (
    extract_json_from_llm_response, 
    remove_additional_properties
)


class TestJsonHelpers:
    """Test cases for JSON helper functions."""

    def test_extract_json_from_llm_response_valid(self):
        """Test extracting valid JSON from LLM response."""
        response = '{"key": "value", "number": 42}'
        result = extract_json_from_llm_response(response)
        
        assert result == {"key": "value", "number": 42}

    def test_extract_json_from_llm_response_with_markdown(self):
        """Test extracting JSON from response with markdown formatting."""
        response = '```json\n{"key": "value", "number": 42}\n```'
        result = extract_json_from_llm_response(response)
        
        assert result == {"key": "value", "number": 42}

    def test_extract_json_from_llm_response_with_extra_text(self):
        """Test extracting JSON from response with extra text."""
        response = 'Here is the JSON: {"key": "value"} and some more text'
        result = extract_json_from_llm_response(response)
        
        assert result == {"key": "value"}

    def test_extract_json_from_llm_response_nested(self):
        """Test extracting nested JSON from response."""
        response = '{"outer": {"inner": {"key": "value"}}, "number": 42}'
        result = extract_json_from_llm_response(response)
        
        assert result == {"outer": {"inner": {"key": "value"}}, "number": 42}

    def test_extract_json_from_llm_response_invalid(self):
        """Test extracting from invalid JSON response."""
        response = '{"key": "value", "invalid": }'
        result = extract_json_from_llm_response(response)
        
        assert result == {}

    def test_extract_json_from_llm_response_no_json(self):
        """Test extracting from response with no JSON."""
        response = 'This is just plain text with no JSON'
        result = extract_json_from_llm_response(response)
        
        assert result == {}

    def test_extract_json_from_llm_response_empty(self):
        """Test extracting from empty response."""
        response = ''
        result = extract_json_from_llm_response(response)
        
        assert result == {}

    def test_remove_additional_properties_dict(self):
        """Test removing additionalProperties from dictionary."""
        obj = {
            "key": "value",
            "additionalProperties": False,
            "nested": {
                "inner_key": "inner_value",
                "additionalProperties": True
            }
        }
        
        result = remove_additional_properties(obj)
        
        expected = {
            "key": "value",
            "nested": {
                "inner_key": "inner_value"
            }
        }
        assert result == expected

    def test_remove_additional_properties_list(self):
        """Test removing additionalProperties from list of dictionaries."""
        obj = [
            {"key": "value1", "additionalProperties": False},
            {"key": "value2", "additionalProperties": True}
        ]
        
        result = remove_additional_properties(obj)
        
        expected = [
            {"key": "value1"},
            {"key": "value2"}
        ]
        assert result == expected

    def test_remove_additional_properties_primitive(self):
        """Test that primitive values are returned unchanged."""
        assert remove_additional_properties("string") == "string"
        assert remove_additional_properties(42) == 42
        assert remove_additional_properties(True) is True
        assert remove_additional_properties(None) is None

    def test_remove_additional_properties_complex(self):
        """Test removing additionalProperties from complex nested structure."""
        obj = {
            "schema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "age": {"type": "integer", "additionalProperties": False}
                },
                "additionalProperties": True
            },
            "examples": [
                {"name": "John", "additionalProperties": False},
                {"name": "Jane", "age": 30}
            ]
        }
        
        result = remove_additional_properties(obj)
        
        expected = {
            "schema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "age": {"type": "integer"}
                }
            },
            "examples": [
                {"name": "John"},
                {"name": "Jane", "age": 30}
            ]
        }
        assert result == expected