"""
Unit tests for event handlers.
"""

import pytest
from unittest.mock import Mock, AsyncMock

from app.events.handlers import (
    BaseEventHandler,
    CrawlingServiceEventHandler,
    DocIQServiceEventHandler,
    SystemMonitoringEventHandler,
)
from app.models.pydantic.event_models import (
    SystemEvent,
    EventType,
    CrawlJobEventData,
    DocumentEventData,
    ExtractionEventData,
    EmbeddingEventData,
)


class TestBaseEventHandler:
    """Test cases for BaseEventHandler."""
    
    @pytest.fixture
    def base_handler(self):
        """Create BaseEventHandler instance for testing."""
        class TestHandler(BaseEventHandler):
            def get_supported_event_types(self):
                return [EventType.CRAWL_JOB_COMPLETED]
        
        return TestHandler("TestService")
    
    @pytest.fixture
    def sample_event(self):
        """Create sample event for testing."""
        return SystemEvent(
            event_type=EventType.CRAWL_JOB_COMPLETED,
            source_service="test_service",
            data={"job_id": "test123"}
        )
    
    def test_base_handler_initialization(self, base_handler):
        """Test BaseEventHandler initialization."""
        assert base_handler.service_name == "TestService"
        assert base_handler.processed_events == 0
        assert base_handler.failed_events == 0
    
    @pytest.mark.asyncio
    async def test_handle_event_success(self, base_handler, sample_event):
        """Test successful event handling."""
        success = await base_handler.handle_event(sample_event)
        
        assert success
        assert base_handler.processed_events == 1
        assert base_handler.failed_events == 0
    
    @pytest.mark.asyncio
    async def test_handle_event_with_exception(self, sample_event):
        """Test event handling with exception."""
        
        class FailingHandler(BaseEventHandler):
            def get_supported_event_types(self):
                return [EventType.CRAWL_JOB_COMPLETED]
                
            async def _handle_specific_event(self, event):
                raise Exception("Handler failure")
        
        handler = FailingHandler("FailingService")
        success = await handler.handle_event(sample_event)
        
        assert not success
        assert handler.processed_events == 0
        assert handler.failed_events == 1
    
    def test_get_metrics(self, base_handler):
        """Test getting handler metrics."""
        base_handler.processed_events = 5
        base_handler.failed_events = 2
        
        metrics = base_handler.get_metrics()
        
        assert metrics["processed_events"] == 5
        assert metrics["failed_events"] == 2


class TestCrawlingServiceEventHandler:
    """Test cases for CrawlingServiceEventHandler."""
    
    @pytest.fixture
    def mock_crawling_service(self):
        """Create mock crawling service."""
        service = Mock()
        service.trigger_dociq_processing = AsyncMock()
        service.update_job_dociq_status = AsyncMock()
        service.update_document_extraction_status = AsyncMock()
        service.update_document_embedding_status = AsyncMock()
        return service
    
    @pytest.fixture
    def crawling_handler(self, mock_crawling_service):
        """Create CrawlingServiceEventHandler for testing."""
        return CrawlingServiceEventHandler(mock_crawling_service)
    
    def test_supported_event_types(self, crawling_handler):
        """Test supported event types."""
        supported_types = crawling_handler.get_supported_event_types()
        
        expected_types = [
            EventType.DOCIQ_PROCESSING_REQUESTED,
            EventType.DOCIQ_PROCESSING_COMPLETED,
            EventType.DOCIQ_PROCESSING_FAILED,
            EventType.EXTRACTION_COMPLETED,
            EventType.EMBEDDING_COMPLETED,
        ]
        
        for event_type in expected_types:
            assert event_type in supported_types
    
    @pytest.mark.asyncio
    async def test_handle_dociq_processing_requested(
        self, 
        crawling_handler, 
        mock_crawling_service
    ):
        """Test handling DocIQ processing requested event."""
        event = SystemEvent(
            event_type=EventType.DOCIQ_PROCESSING_REQUESTED,
            source_service="test_service",
            data={
                "crawl_job_id": "job123",
                "document_ids": ["doc1", "doc2"]
            }
        )
        
        success = await crawling_handler.handle_event(event)
        
        assert success
        mock_crawling_service.trigger_dociq_processing.assert_called_once_with(
            "job123", ["doc1", "doc2"]
        )
    
    @pytest.mark.asyncio
    async def test_handle_dociq_processing_completed(
        self, 
        crawling_handler, 
        mock_crawling_service
    ):
        """Test handling DocIQ processing completed event."""
        event = SystemEvent(
            event_type=EventType.DOCIQ_PROCESSING_COMPLETED,
            source_service="dociq_service",
            data={
                "crawl_job_id": "job123",
                "extraction_results": {"balance_sheet": {}}
            }
        )
        
        success = await crawling_handler.handle_event(event)
        
        assert success
        mock_crawling_service.update_job_dociq_status.assert_called_once_with(
            "job123", "completed", {"balance_sheet": {}}
        )
    
    @pytest.mark.asyncio
    async def test_handle_dociq_processing_failed(
        self, 
        crawling_handler, 
        mock_crawling_service
    ):
        """Test handling DocIQ processing failed event."""
        event = SystemEvent(
            event_type=EventType.DOCIQ_PROCESSING_FAILED,
            source_service="dociq_service",
            data={
                "crawl_job_id": "job123",
                "error_message": "Processing failed"
            }
        )
        
        success = await crawling_handler.handle_event(event)
        
        assert success
        mock_crawling_service.update_job_dociq_status.assert_called_once_with(
            "job123", "failed", {"error": "Processing failed"}
        )
    
    @pytest.mark.asyncio
    async def test_handle_extraction_completed(
        self, 
        crawling_handler, 
        mock_crawling_service
    ):
        """Test handling extraction completed event."""
        event = SystemEvent(
            event_type=EventType.EXTRACTION_COMPLETED,
            source_service="dociq_service",
            data={
                "extraction_id": "ext123",
                "document_id": "doc123",
                "extraction_type": "balance_sheet",
                "status": "completed",
                "confidence_score": 0.95
            }
        )
        
        success = await crawling_handler.handle_event(event)
        
        assert success
        mock_crawling_service.update_document_extraction_status.assert_called_once_with(
            "doc123", "completed", 0.95
        )
    
    @pytest.mark.asyncio
    async def test_handle_embedding_completed(
        self, 
        crawling_handler, 
        mock_crawling_service
    ):
        """Test handling embedding completed event."""
        event = SystemEvent(
            event_type=EventType.EMBEDDING_COMPLETED,
            source_service="dociq_service",
            data={
                "embedding_id": "emb123",
                "document_id": "doc123",
                "collection_name": "financial_docs",
                "chunk_count": 10
            }
        )
        
        success = await crawling_handler.handle_event(event)
        
        assert success
        mock_crawling_service.update_document_embedding_status.assert_called_once_with(
            "doc123", "financial_docs", 10
        )
    
    @pytest.mark.asyncio
    async def test_handle_unsupported_event(self, crawling_handler):
        """Test handling unsupported event type."""
        event = SystemEvent(
            event_type=EventType.SYSTEM_INFO,
            source_service="test_service",
            data={}
        )
        
        success = await crawling_handler.handle_event(event)
        
        assert not success


class TestDocIQServiceEventHandler:
    """Test cases for DocIQServiceEventHandler."""
    
    @pytest.fixture
    def mock_dociq_service(self):
        """Create mock DocIQ service."""
        service = Mock()
        service.process_discovered_document = AsyncMock()
        service.process_crawl_job_documents = AsyncMock()
        service.handle_crawl_job_failure = AsyncMock()
        return service
    
    @pytest.fixture
    def dociq_handler(self, mock_dociq_service):
        """Create DocIQServiceEventHandler for testing."""
        return DocIQServiceEventHandler(mock_dociq_service)
    
    def test_supported_event_types(self, dociq_handler):
        """Test supported event types."""
        supported_types = dociq_handler.get_supported_event_types()
        
        expected_types = [
            EventType.FINANCIAL_DOCUMENT_DISCOVERED,
            EventType.CRAWL_JOB_COMPLETED,
            EventType.CRAWL_JOB_FAILED,
        ]
        
        for event_type in expected_types:
            assert event_type in supported_types
    
    @pytest.mark.asyncio
    async def test_handle_financial_document_discovered(
        self, 
        dociq_handler, 
        mock_dociq_service
    ):
        """Test handling financial document discovered event."""
        event = SystemEvent(
            event_type=EventType.FINANCIAL_DOCUMENT_DISCOVERED,
            source_service="crawling_service",
            data={
                "document_id": "doc123",
                "document_type": "10-K",
                "source_url": "https://example.com/doc.pdf",
                "file_path": "/path/to/doc.pdf",
                "company_name": "Test Company",
                "confidence_score": 0.95
            }
        )
        
        success = await dociq_handler.handle_event(event)
        
        assert success
        mock_dociq_service.process_discovered_document.assert_called_once()
        
        # Check call arguments
        call_args = mock_dociq_service.process_discovered_document.call_args
        assert call_args[0][0] == "doc123"  # document_id
        assert call_args[0][1] == "10-K"    # document_type
        assert call_args[0][2] == "/path/to/doc.pdf"  # file_path
    
    @pytest.mark.asyncio
    async def test_handle_crawl_job_completed(
        self, 
        dociq_handler, 
        mock_dociq_service
    ):
        """Test handling crawl job completed event."""
        event = SystemEvent(
            event_type=EventType.CRAWL_JOB_COMPLETED,
            source_service="crawling_service",
            data={
                "job_id": "job123",
                "job_name": "Test Job",
                "status": "completed",
                "documents_discovered": 10,
                "financial_documents_count": 5
            }
        )
        
        success = await dociq_handler.handle_event(event)
        
        assert success
        mock_dociq_service.process_crawl_job_documents.assert_called_once_with("job123")
    
    @pytest.mark.asyncio
    async def test_handle_crawl_job_completed_no_financial_docs(
        self, 
        dociq_handler, 
        mock_dociq_service
    ):
        """Test handling crawl job completed with no financial documents."""
        event = SystemEvent(
            event_type=EventType.CRAWL_JOB_COMPLETED,
            source_service="crawling_service",
            data={
                "job_id": "job123",
                "job_name": "Test Job",
                "status": "completed",
                "documents_discovered": 10,
                "financial_documents_count": 0
            }
        )
        
        success = await dociq_handler.handle_event(event)
        
        assert success
        # Should not call process_crawl_job_documents for zero financial docs
        mock_dociq_service.process_crawl_job_documents.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_handle_crawl_job_failed(
        self, 
        dociq_handler, 
        mock_dociq_service
    ):
        """Test handling crawl job failed event."""
        event = SystemEvent(
            event_type=EventType.CRAWL_JOB_FAILED,
            source_service="crawling_service",
            data={
                "job_id": "job123",
                "job_name": "Test Job",
                "status": "failed",
                "error_message": "Crawling failed"
            }
        )
        
        success = await dociq_handler.handle_event(event)
        
        assert success
        mock_dociq_service.handle_crawl_job_failure.assert_called_once_with(
            "job123", "Crawling failed"
        )


class TestSystemMonitoringEventHandler:
    """Test cases for SystemMonitoringEventHandler."""
    
    @pytest.fixture
    def mock_monitoring_service(self):
        """Create mock monitoring service."""
        service = Mock()
        service.send_error_alert = AsyncMock()
        service.log_warning = AsyncMock()
        service.update_component_health = AsyncMock()
        service.log_info = AsyncMock()
        return service
    
    @pytest.fixture
    def monitoring_handler(self, mock_monitoring_service):
        """Create SystemMonitoringEventHandler for testing."""
        return SystemMonitoringEventHandler(mock_monitoring_service)
    
    def test_supported_event_types(self, monitoring_handler):
        """Test supported event types."""
        supported_types = monitoring_handler.get_supported_event_types()
        
        expected_types = [
            EventType.SYSTEM_ERROR,
            EventType.SYSTEM_WARNING,
            EventType.SYSTEM_HEALTH_CHECK,
            EventType.SYSTEM_INFO,
        ]
        
        for event_type in expected_types:
            assert event_type in supported_types
    
    @pytest.mark.asyncio
    async def test_handle_system_error(
        self, 
        monitoring_handler, 
        mock_monitoring_service
    ):
        """Test handling system error event."""
        event = SystemEvent(
            event_type=EventType.SYSTEM_ERROR,
            source_service="test_service",
            data={
                "component": "database",
                "error_message": "Connection failed"
            },
            correlation_id="corr123"
        )
        
        success = await monitoring_handler.handle_event(event)
        
        assert success
        mock_monitoring_service.send_error_alert.assert_called_once_with(
            "database", "Connection failed", "corr123"
        )
    
    @pytest.mark.asyncio
    async def test_handle_system_warning(
        self, 
        monitoring_handler, 
        mock_monitoring_service
    ):
        """Test handling system warning event."""
        event = SystemEvent(
            event_type=EventType.SYSTEM_WARNING,
            source_service="test_service",
            data={
                "component": "queue",
                "warning_message": "Queue depth high"
            },
            correlation_id="corr123"
        )
        
        success = await monitoring_handler.handle_event(event)
        
        assert success
        mock_monitoring_service.log_warning.assert_called_once_with(
            "queue", "Queue depth high", "corr123"
        )
    
    @pytest.mark.asyncio
    async def test_handle_health_check(
        self, 
        monitoring_handler, 
        mock_monitoring_service
    ):
        """Test handling health check event."""
        health_data = {
            "component": "api",
            "status": "healthy",
            "response_time": 50
        }
        
        event = SystemEvent(
            event_type=EventType.SYSTEM_HEALTH_CHECK,
            source_service="api_service",
            data=health_data
        )
        
        success = await monitoring_handler.handle_event(event)
        
        assert success
        mock_monitoring_service.update_component_health.assert_called_once_with(
            "api", "healthy", health_data
        )
    
    @pytest.mark.asyncio
    async def test_handle_system_info(
        self, 
        monitoring_handler, 
        mock_monitoring_service
    ):
        """Test handling system info event."""
        event = SystemEvent(
            event_type=EventType.SYSTEM_INFO,
            source_service="test_service",
            data={
                "component": "scheduler",
                "message": "Job scheduled successfully"
            },
            correlation_id="corr123"
        )
        
        success = await monitoring_handler.handle_event(event)
        
        assert success
        mock_monitoring_service.log_info.assert_called_once_with(
            "scheduler", "Job scheduled successfully", "corr123"
        )
    
    @pytest.mark.asyncio
    async def test_handle_event_without_service(self):
        """Test handling events without monitoring service."""
        handler = SystemMonitoringEventHandler(None)
        
        event = SystemEvent(
            event_type=EventType.SYSTEM_ERROR,
            source_service="test_service",
            data={
                "component": "test",
                "error_message": "Test error"
            }
        )
        
        success = await handler.handle_event(event)
        
        # Should still return True even without service
        assert success