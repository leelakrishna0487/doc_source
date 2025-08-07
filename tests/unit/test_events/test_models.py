"""
Unit tests for event models.
"""

import pytest
from datetime import datetime, timezone
from unittest.mock import Mock

from app.models.pydantic.event_models import (
    SystemEvent,
    EventType,
    EventPriority,
    EventHandler,
    CrawlJobCompletedEvent,
    FinancialDocumentDiscoveredEvent,
    DocIQProcessingCompletedEvent,
    CrawlJobEventData,
    DocumentEventData,
    ExtractionEventData,
)


class TestSystemEvent:
    """Test cases for SystemEvent model."""
    
    def test_system_event_creation(self):
        """Test basic SystemEvent creation."""
        event = SystemEvent(
            event_type=EventType.CRAWL_JOB_COMPLETED,
            source_service="test_service",
            data={"test": "data"}
        )
        
        assert event.event_type == EventType.CRAWL_JOB_COMPLETED
        assert event.source_service == "test_service"
        assert event.data == {"test": "data"}
        assert event.event_id is not None
        assert isinstance(event.timestamp, datetime)
        assert event.priority == EventPriority.NORMAL
        assert event.retry_count == 0
        assert event.max_retries == 3
    
    def test_system_event_with_correlation_id(self):
        """Test SystemEvent with correlation ID."""
        correlation_id = "test-correlation-123"
        event = SystemEvent(
            event_type=EventType.DOCIQ_PROCESSING_COMPLETED,
            source_service="dociq_service",
            correlation_id=correlation_id
        )
        
        assert event.correlation_id == correlation_id
    
    def test_system_event_with_priority(self):
        """Test SystemEvent with custom priority."""
        event = SystemEvent(
            event_type=EventType.SYSTEM_ERROR,
            source_service="error_service",
            priority=EventPriority.CRITICAL
        )
        
        assert event.priority == EventPriority.CRITICAL
    
    def test_system_event_serialization(self):
        """Test SystemEvent JSON serialization."""
        event = SystemEvent(
            event_type=EventType.FINANCIAL_DOCUMENT_DISCOVERED,
            source_service="crawling_service",
            data={"document_id": "doc123"}
        )
        
        event_dict = event.model_dump()
        
        assert event_dict["event_type"] == "financial_document_discovered"
        assert event_dict["source_service"] == "crawling_service"
        assert event_dict["data"]["document_id"] == "doc123"
        assert "event_id" in event_dict
        assert "timestamp" in event_dict


class TestSpecificEventTypes:
    """Test cases for specific event type classes."""
    
    def test_crawl_job_completed_event(self):
        """Test CrawlJobCompletedEvent creation."""
        event = CrawlJobCompletedEvent(
            source_service="crawling_service",
            data={"job_id": "job123"}
        )
        
        assert event.event_type == EventType.CRAWL_JOB_COMPLETED
        assert event.source_service == "crawling_service"
        assert event.data["job_id"] == "job123"
    
    def test_financial_document_discovered_event(self):
        """Test FinancialDocumentDiscoveredEvent creation."""
        event = FinancialDocumentDiscoveredEvent(
            source_service="crawling_service",
            data={
                "document_id": "doc123",
                "document_type": "10-K",
                "source_url": "https://example.com/doc.pdf"
            }
        )
        
        assert event.event_type == EventType.FINANCIAL_DOCUMENT_DISCOVERED
        assert event.data["document_type"] == "10-K"
    
    def test_dociq_processing_completed_event(self):
        """Test DocIQProcessingCompletedEvent creation."""
        event = DocIQProcessingCompletedEvent(
            source_service="dociq_service",
            data={
                "workflow_id": "workflow123",
                "extraction_results": {"balance_sheet": {}}
            }
        )
        
        assert event.event_type == EventType.DOCIQ_PROCESSING_COMPLETED
        assert "extraction_results" in event.data


class TestEventDataModels:
    """Test cases for event data models."""
    
    def test_crawl_job_event_data(self):
        """Test CrawlJobEventData model."""
        data = CrawlJobEventData(
            job_id="job123",
            job_name="Test Job",
            status="completed",
            documents_discovered=10,
            financial_documents_count=5,
            processing_time_seconds=120.5
        )
        
        assert data.job_id == "job123"
        assert data.job_name == "Test Job"
        assert data.status == "completed"
        assert data.documents_discovered == 10
        assert data.financial_documents_count == 5
        assert data.processing_time_seconds == 120.5
    
    def test_document_event_data(self):
        """Test DocumentEventData model."""
        filing_date = datetime.now(timezone.utc)
        data = DocumentEventData(
            document_id="doc123",
            document_type="10-K",
            source_url="https://example.com/doc.pdf",
            file_path="/path/to/doc.pdf",
            company_name="Test Company",
            filing_date=filing_date,
            confidence_score=0.95
        )
        
        assert data.document_id == "doc123"
        assert data.document_type == "10-K"
        assert data.source_url == "https://example.com/doc.pdf"
        assert data.company_name == "Test Company"
        assert data.filing_date == filing_date
        assert data.confidence_score == 0.95
    
    def test_extraction_event_data(self):
        """Test ExtractionEventData model."""
        data = ExtractionEventData(
            extraction_id="ext123",
            document_id="doc123",
            extraction_type="balance_sheet",
            status="completed",
            confidence_score=0.88,
            processing_time_seconds=45.2
        )
        
        assert data.extraction_id == "ext123"
        assert data.document_id == "doc123"
        assert data.extraction_type == "balance_sheet"
        assert data.status == "completed"
        assert data.confidence_score == 0.88
        assert data.processing_time_seconds == 45.2


class TestEventHandler:
    """Test cases for EventHandler abstract base class."""
    
    def test_event_handler_is_abstract(self):
        """Test that EventHandler cannot be instantiated directly."""
        with pytest.raises(TypeError):
            EventHandler()
    
    def test_concrete_event_handler(self):
        """Test concrete EventHandler implementation."""
        
        class TestEventHandler(EventHandler):
            async def handle_event(self, event: SystemEvent) -> bool:
                return True
            
            def get_supported_event_types(self):
                return [EventType.CRAWL_JOB_COMPLETED]
        
        handler = TestEventHandler()
        supported_types = handler.get_supported_event_types()
        
        assert EventType.CRAWL_JOB_COMPLETED in supported_types


class TestEventTypes:
    """Test cases for EventType enumeration."""
    
    def test_all_event_types_exist(self):
        """Test that all expected event types are defined."""
        expected_types = [
            "CRAWL_JOB_STARTED",
            "CRAWL_JOB_COMPLETED",
            "CRAWL_JOB_FAILED",
            "FINANCIAL_DOCUMENT_DISCOVERED",
            "DOCIQ_PROCESSING_REQUESTED",
            "DOCIQ_PROCESSING_STARTED",
            "DOCIQ_PROCESSING_COMPLETED",
            "DOCIQ_PROCESSING_FAILED",
            "EXTRACTION_STARTED",
            "EXTRACTION_COMPLETED",
            "EXTRACTION_FAILED",
            "EMBEDDING_STARTED",
            "EMBEDDING_COMPLETED",
            "EMBEDDING_FAILED",
            "CHANGE_DETECTION_STARTED",
            "CHANGE_DETECTION_COMPLETED",
            "CHANGE_DETECTION_FAILED",
            "SYSTEM_HEALTH_CHECK",
            "SYSTEM_ERROR",
            "SYSTEM_WARNING",
            "SYSTEM_INFO",
        ]
        
        for event_type_name in expected_types:
            assert hasattr(EventType, event_type_name)
    
    def test_event_type_values(self):
        """Test EventType string values."""
        assert EventType.CRAWL_JOB_COMPLETED.value == "crawl_job_completed"
        assert EventType.FINANCIAL_DOCUMENT_DISCOVERED.value == "financial_document_discovered"
        assert EventType.DOCIQ_PROCESSING_COMPLETED.value == "dociq_processing_completed"
        assert EventType.SYSTEM_ERROR.value == "system_error"


class TestEventPriority:
    """Test cases for EventPriority enumeration."""
    
    def test_priority_levels(self):
        """Test all priority levels are defined."""
        assert EventPriority.LOW.value == "low"
        assert EventPriority.NORMAL.value == "normal"
        assert EventPriority.HIGH.value == "high"
        assert EventPriority.CRITICAL.value == "critical"