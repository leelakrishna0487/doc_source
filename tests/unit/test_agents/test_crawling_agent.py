"""
Unit tests for the CrawlingAgent class.
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from app.agents.crawling_agent import CrawlingAgent


class TestCrawlingAgent:
    """Test cases for CrawlingAgent."""

    @pytest.fixture
    def crawling_agent(self):
        """Create a CrawlingAgent instance for testing."""
        return CrawlingAgent(base_urls=["https://example.com"])

    def test_crawling_agent_initialization(self, crawling_agent):
        """Test that CrawlingAgent initializes correctly."""
        assert crawling_agent is not None
        assert hasattr(crawling_agent, 'execute')
        assert crawling_agent.base_urls == ["https://example.com"]
        assert crawling_agent.deep_crawl is False

    @pytest.mark.asyncio
    @patch('app.agents.crawling_agent.AsyncWebCrawler')
    @patch('app.agents.download_files.DownloadFileAPI')
    async def test_execute_single_page(self, mock_download_api, mock_crawler, crawling_agent):
        """Test executing single page crawl."""
        # Mock the crawler
        mock_crawler_instance = AsyncMock()
        mock_crawler.return_value.__aenter__.return_value = mock_crawler_instance
        mock_crawler_instance.arun.return_value = Mock(
            markdown=Mock(raw_markdown="# Test Content"),
            html="<html><body>Test</body></html>",
            cleaned_html="Test",
            success=True,
            links={"internal": [], "external": []},
            metadata={"depth": 0, "score": 1.0}
        )

        # Mock download API
        mock_download_instance = AsyncMock()
        mock_download_api.return_value = mock_download_instance
        mock_download_instance.download.return_value = {
            "status": "success",
            "downloaded_files": [],
            "content_type": "text/html",
            "message": "Success"
        }
        
        result = await crawling_agent.execute()
        
        assert result["status"] == "success"
        assert "results" in result
        assert result["urls_processed"] == 1

    @pytest.mark.asyncio
    @patch('app.agents.crawling_agent.AsyncWebCrawler')
    @patch('app.agents.download_files.DownloadFileAPI')
    async def test_execute_with_error(self, mock_download_api, mock_crawler, crawling_agent):
        """Test execute with crawler error."""
        # Mock the crawler to raise an exception
        mock_crawler_instance = AsyncMock()
        mock_crawler.return_value.__aenter__.return_value = mock_crawler_instance
        mock_crawler_instance.arun.side_effect = Exception("Network error")

        result = await crawling_agent.execute()
        
        # The crawling agent catches exceptions in crawl_async and returns empty results
        # but the execute method treats this as success with 0 documents found
        assert result["status"] == "success"
        assert result["documents_found"] == 0
        assert result["results"] == []