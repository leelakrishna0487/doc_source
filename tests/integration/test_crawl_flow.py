"""
Integration tests for the complete crawling flow.
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from app.agents.crawling_agent import CrawlingAgent
from app.agents.orchestrator import CrawlingOrchestrator
from app.config.crawling_config import CrawlingConfig


class TestCrawlFlow:
    """Integration tests for crawling workflow."""

    @pytest.fixture
    def orchestrator(self):
        """Create an orchestrator for testing."""
        return CrawlingOrchestrator()

    @pytest.fixture
    def crawling_agent(self):
        """Create a crawling agent for testing."""
        return CrawlingAgent(base_urls=["https://example.com"])

    @pytest.mark.asyncio
    @patch('app.agents.crawling_agent.AsyncWebCrawler')
    @patch('app.agents.download_files.DownloadFileAPI')
    async def test_single_page_crawl_flow(self, mock_download_api, mock_crawler, orchestrator):
        """Test complete single page crawling flow."""
        # Mock the crawler
        mock_crawler_instance = AsyncMock()
        mock_crawler.return_value.__aenter__.return_value = mock_crawler_instance
        mock_crawler_instance.arun.return_value = Mock(
            markdown=Mock(raw_markdown="# Test Page\nThis is test content."),
            html="<html><body>Test</body></html>",
            cleaned_html="Test content",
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

        # Configure for single page crawl
        config = {
            "urls": ["https://example.com"],
            "deep_crawl": False,
            "max_depth": 1
        }

        # Execute the crawl
        result = await orchestrator.execute_crawl_job(config)

        # Verify results
        assert "crawl_results" in result
        assert result["urls_processed"] == 1

    @pytest.mark.asyncio
    @patch('app.agents.crawling_agent.AsyncWebCrawler')
    @patch('app.agents.download_files.DownloadFileAPI')
    async def test_deep_crawl_flow(self, mock_download_api, mock_crawler, orchestrator):
        """Test complete deep crawling flow."""
        # Mock the crawler with multiple pages
        mock_crawler_instance = AsyncMock()
        mock_crawler.return_value.__aenter__.return_value = mock_crawler_instance
        
        # Mock async generator for deep crawl
        async def mock_arun_generator(*args, **kwargs):
            yield Mock(
                markdown=Mock(raw_markdown="# Main Page\nThis is the main page."),
                html="<html><body>Main page</body></html>",
                cleaned_html="Main page content",
                success=True,
                links={"internal": [{"href": "https://example.com/page2", "text": "Page 2"}]},
                metadata={"depth": 0, "score": 1.0},
                url="https://example.com"
            )
            yield Mock(
                markdown=Mock(raw_markdown="# Page 2\nThis is page 2."),
                html="<html><body>Page 2</body></html>",
                cleaned_html="Page 2 content",
                success=True,
                links={"internal": []},
                metadata={"depth": 1, "score": 0.8},
                url="https://example.com/page2"
            )
        
        mock_crawler_instance.arun.return_value = mock_arun_generator()

        # Mock download API
        mock_download_instance = AsyncMock()
        mock_download_api.return_value = mock_download_instance
        mock_download_instance.download.return_value = {
            "status": "success",
            "downloaded_files": [],
            "content_type": "text/html",
            "message": "Success"
        }

        # Configure for deep crawl
        config = {
            "urls": ["https://example.com"],
            "deep_crawl": True,
            "max_depth": 2
        }

        # Execute the crawl
        result = await orchestrator.execute_crawl_job(config)

        # Verify results
        assert "crawl_results" in result
        assert result["urls_processed"] == 1

    @pytest.mark.asyncio
    async def test_crawl_flow_with_invalid_config(self, orchestrator):
        """Test crawling flow with invalid configuration."""
        invalid_config = {
            "urls": [],  # Empty URLs list
            "max_depth": -1
        }

        # The orchestrator handles empty URLs gracefully by creating an agent with empty base_urls
        # This results in successful execution with 0 documents found
        result = await orchestrator.execute_crawl_job(invalid_config)
        
        assert "crawl_results" in result
        assert result["urls_processed"] == 0
        assert result["documents_found"] == 0

    @pytest.mark.asyncio
    @patch('app.agents.crawling_agent.AsyncWebCrawler')
    @patch('app.agents.download_files.DownloadFileAPI')
    async def test_crawl_flow_with_network_error(self, mock_download_api, mock_crawler, orchestrator):
        """Test crawling flow when network errors occur."""
        # Mock network error
        mock_crawler_instance = AsyncMock()
        mock_crawler.return_value.__aenter__.return_value = mock_crawler_instance
        mock_crawler_instance.arun.side_effect = Exception("Network error")

        config = {
            "urls": ["https://example.com"],
            "deep_crawl": False
        }

        # The crawling agent catches network errors and returns empty results
        # The orchestrator treats this as successful execution with 0 documents found
        result = await orchestrator.execute_crawl_job(config)
        
        assert "crawl_results" in result
        assert result["urls_processed"] == 1
        assert result["documents_found"] == 0
        assert result["crawl_results"] == []