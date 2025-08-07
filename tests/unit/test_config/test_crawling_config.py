"""
Unit tests for the CrawlingConfig class.
"""
import pytest
from pydantic import ValidationError
from app.config.crawling_config import CrawlingConfig


class TestCrawlingConfig:
    """Test cases for CrawlingConfig."""

    def test_crawling_config_valid(self):
        """Test creating a valid CrawlingConfig."""
        config = CrawlingConfig(
            max_depth=2,
            max_urls=10
        )
        
        assert config.max_depth == 2
        assert config.max_urls == 10
        assert config.strategy.value == "best_first"

    def test_crawling_config_defaults(self):
        """Test CrawlingConfig with default values."""
        config = CrawlingConfig()
        
        assert config.max_depth == 2  # Default value
        assert config.max_urls == 1000  # Default value
        assert config.strategy.value == "best_first"
        assert isinstance(config.content_filters, object)

    def test_crawling_config_negative_depth(self):
        """Test CrawlingConfig with negative depth."""
        with pytest.raises(ValidationError):
            CrawlingConfig(max_depth=-1)

    def test_crawling_config_zero_urls(self):
        """Test CrawlingConfig with zero max_urls."""
        with pytest.raises(ValidationError):
            CrawlingConfig(max_urls=0)

    def test_crawling_config_serialization(self):
        """Test CrawlingConfig serialization."""
        config = CrawlingConfig(
            max_depth=2,
            max_urls=10
        )
        
        config_dict = config.dict()
        assert isinstance(config_dict, dict)
        assert config_dict["max_depth"] == 2
        assert config_dict["max_urls"] == 10

    def test_crawling_config_from_dict(self):
        """Test creating CrawlingConfig from dictionary."""
        config_dict = {
            "max_depth": 2,
            "max_urls": 10
        }
        
        config = CrawlingConfig(**config_dict)
        assert config.max_depth == 2
        assert config.max_urls == 10