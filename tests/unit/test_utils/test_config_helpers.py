"""
Unit tests for config helper utilities.
"""
import pytest
from unittest.mock import patch, mock_open
from app.utils.config_helpers import load_config, validate_url, merge_configs


class TestConfigHelpers:
    """Test cases for config helper functions."""

    def test_validate_url_valid_http(self):
        """Test URL validation with valid HTTP URL."""
        assert validate_url("http://example.com") is True

    def test_validate_url_valid_https(self):
        """Test URL validation with valid HTTPS URL."""
        assert validate_url("https://example.com") is True

    def test_validate_url_with_path(self):
        """Test URL validation with path."""
        assert validate_url("https://example.com/path/to/page") is True

    def test_validate_url_with_query(self):
        """Test URL validation with query parameters."""
        assert validate_url("https://example.com/page?param=value") is True

    def test_validate_url_invalid_scheme(self):
        """Test URL validation with invalid scheme."""
        assert validate_url("ftp://example.com") is False

    def test_validate_url_no_scheme(self):
        """Test URL validation without scheme."""
        assert validate_url("example.com") is False

    def test_validate_url_empty(self):
        """Test URL validation with empty string."""
        assert validate_url("") is False

    def test_validate_url_none(self):
        """Test URL validation with None."""
        assert validate_url(None) is False

    def test_merge_configs_basic(self):
        """Test basic config merging."""
        base_config = {"a": 1, "b": 2}
        override_config = {"b": 3, "c": 4}
        
        result = merge_configs(base_config, override_config)
        
        assert result["a"] == 1
        assert result["b"] == 3  # Override value
        assert result["c"] == 4

    def test_merge_configs_nested(self):
        """Test merging nested configurations."""
        base_config = {
            "database": {"host": "localhost", "port": 5432},
            "cache": {"enabled": True}
        }
        override_config = {
            "database": {"port": 3306},
            "logging": {"level": "DEBUG"}
        }
        
        result = merge_configs(base_config, override_config)
        
        assert result["database"]["host"] == "localhost"
        assert result["database"]["port"] == 3306
        assert result["cache"]["enabled"] is True
        assert result["logging"]["level"] == "DEBUG"

    def test_merge_configs_empty_override(self):
        """Test merging with empty override config."""
        base_config = {"a": 1, "b": 2}
        override_config = {}
        
        result = merge_configs(base_config, override_config)
        
        assert result == base_config

    def test_merge_configs_empty_base(self):
        """Test merging with empty base config."""
        base_config = {}
        override_config = {"a": 1, "b": 2}
        
        result = merge_configs(base_config, override_config)
        
        assert result == override_config

    @patch("builtins.open", new_callable=mock_open, read_data='{"key": "value"}')
    @patch("os.path.exists", return_value=True)
    def test_load_config_json(self, mock_exists, mock_file):
        """Test loading JSON config file."""
        result = load_config("config.json")
        
        assert result == {"key": "value"}
        mock_file.assert_called_once_with("config.json", "r")

    @patch("os.path.exists", return_value=False)
    def test_load_config_file_not_found(self, mock_exists):
        """Test loading non-existent config file."""
        result = load_config("nonexistent.json")
        
        assert result == {}

    @patch("builtins.open", new_callable=mock_open, read_data='invalid json')
    @patch("os.path.exists", return_value=True)
    def test_load_config_invalid_json(self, mock_exists, mock_file):
        """Test loading invalid JSON config file."""
        result = load_config("invalid.json")
        
        assert result == {}