"""
Unit tests for the CrawlingOrchestrator class.
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from app.agents.orchestrator import CrawlingOrchestrator


class TestCrawlingOrchestrator:
    """Test cases for CrawlingOrchestrator."""

    @pytest.fixture
    def orchestrator(self):
        """Create a CrawlingOrchestrator instance for testing."""
        return CrawlingOrchestrator()

    def test_orchestrator_initialization(self, orchestrator):
        """Test that CrawlingOrchestrator initializes correctly."""
        assert orchestrator is not None
        assert hasattr(orchestrator, 'execute')
        assert orchestrator.name == "CrawlingOrchestrator"
        assert orchestrator.active_jobs == {}

    @pytest.mark.asyncio
    @patch('app.agents.orchestrator.CrawlingAgent')
    async def test_execute_crawl_job_success(self, mock_crawling_agent, orchestrator):
        """Test successful crawl job execution."""
        # Mock the crawling agent
        mock_agent_instance = AsyncMock()
        mock_crawling_agent.return_value = mock_agent_instance
        mock_agent_instance.execute.return_value = {
            "status": "success",
            "results": [{"source_url": "https://example.com", "content": "test"}],
            "urls_processed": 1,
            "documents_found": 1
        }

        job_config = {
            "urls": ["https://example.com"],
            "deep_crawl": False
        }

        result = await orchestrator.execute_crawl_job(job_config)

        assert "crawl_results" in result
        assert result["urls_processed"] == 1
        assert result["documents_found"] == 1
        assert len(result["crawl_results"]) == 1

    @pytest.mark.asyncio
    @patch('app.agents.orchestrator.CrawlingAgent')
    async def test_execute_crawl_job_with_financial_extraction(self, mock_crawling_agent, orchestrator):
        """Test crawl job execution with financial extraction enabled."""
        # Mock the crawling agent
        mock_agent_instance = AsyncMock()
        mock_crawling_agent.return_value = mock_agent_instance
        mock_agent_instance.execute.return_value = {
            "status": "success",
            "results": [{"source_url": "https://example.com", "downloaded_files": ["test.pdf"]}],
            "urls_processed": 1,
            "documents_found": 1
        }

        job_config = {
            "urls": ["https://example.com"],
            "deep_crawl": False,
            "extract_financial": True
        }

        # Mock the financial extraction
        with patch.object(orchestrator, '_extract_financial_data', return_value=[]):
            result = await orchestrator.execute_crawl_job(job_config)

        assert "crawl_results" in result
        assert "financial_extractions" in result

    @pytest.mark.asyncio
    @patch('app.agents.orchestrator.CrawlingAgent')
    async def test_execute_crawl_job_failure(self, mock_crawling_agent, orchestrator):
        """Test crawl job execution when crawling fails."""
        # Mock the crawling agent to return failure
        mock_agent_instance = AsyncMock()
        mock_crawling_agent.return_value = mock_agent_instance
        mock_agent_instance.execute.return_value = {
            "status": "error",
            "error": "Network error"
        }

        job_config = {
            "urls": ["https://example.com"],
            "deep_crawl": False
        }

        with pytest.raises(Exception) as exc_info:
            await orchestrator.execute_crawl_job(job_config)
        
        assert "Crawling failed" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_execute_with_job_tracking(self, orchestrator):
        """Test that execute method properly tracks jobs."""
        job_config = {
            "urls": ["https://example.com"],
            "deep_crawl": False
        }

        # Mock execute_crawl_job to return success
        with patch.object(orchestrator, 'execute_crawl_job', return_value={"test": "result"}):
            result = await orchestrator.execute(job_config)

        assert result["status"] == "success"
        assert "job_id" in result
        assert "result" in result
        
        # Check that job was tracked
        job_id = result["job_id"]
        assert job_id in orchestrator.active_jobs
        assert orchestrator.active_jobs[job_id]["status"] == "completed"

    @pytest.mark.asyncio
    async def test_cancel_job(self, orchestrator):
        """Test job cancellation."""
        # Add a job to active jobs
        job_id = "test-job-123"
        orchestrator.active_jobs[job_id] = {"status": "running"}

        # Cancel the job
        result = await orchestrator.cancel_job(job_id)
        
        assert result is True
        assert orchestrator.active_jobs[job_id]["status"] == "cancelled"

    @pytest.mark.asyncio
    async def test_cancel_nonexistent_job(self, orchestrator):
        """Test cancelling a job that doesn't exist."""
        result = await orchestrator.cancel_job("nonexistent-job")
        assert result is False

    def test_get_job_status(self, orchestrator):
        """Test getting job status."""
        # Add a job to active jobs
        job_id = "test-job-123"
        job_data = {"status": "running", "config": {}}
        orchestrator.active_jobs[job_id] = job_data

        result = orchestrator.get_job_status(job_id)
        assert result == job_data

    def test_get_nonexistent_job_status(self, orchestrator):
        """Test getting status of nonexistent job."""
        result = orchestrator.get_job_status("nonexistent-job")
        assert result is None

    def test_list_active_jobs(self, orchestrator):
        """Test listing active jobs."""
        # Add some jobs
        orchestrator.active_jobs = {
            "job1": {"status": "running"},
            "job2": {"status": "completed"},
            "job3": {"status": "starting"},
            "job4": {"status": "failed"}
        }

        active_jobs = orchestrator.list_active_jobs()
        
        # Should only return running and starting jobs
        assert set(active_jobs) == {"job1", "job3"}