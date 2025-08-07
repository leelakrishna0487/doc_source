"""
Integration tests for the event-driven communication system.

This module tests the complete event system integration including
EventBus, handlers, and persistence working together.
"""

import pytest
import pytest_asyncio
import asyncio
from datetime import datetime, timezone

from app.events import (
    EventBus,
    SystemEvent,
    EventType,
    CrawlJobCompletedEvent,
    FinancialDocumentDiscoveredEvent,
    DocIQProcessingCompletedEvent,
    CrawlingServiceEventHandler,
    DocIQServiceEventHandler,
    InMemoryEventStore,
)


class MockCrawlingService:
    """Mock crawling service for testing."""
    
    def __init__(self):
        self.triggered_dociq_jobs = []
        self.updated_job_statuses = []
        self.updated_document_statuses = []
    
    async def trigger_dociq_processing(self, crawl_job_id, document_ids):
        self.triggered_dociq_jobs.append({
            "crawl_job_id": crawl_job_id,
            "document_ids": document_ids
        })
    
    async def update_job_dociq_status(self, job_id, status, results):
        self.updated_job_statuses.append({
            "job_id": job_id,
            "status": status,
            "results": results
        })
    
    async def update_document_extraction_status(self, doc_id, status, confidence):
        self.updated_document_statuses.append({
            "document_id": doc_id,
            "status": status,
            "confidence": confidence
        })
    
    async def update_document_embedding_status(self, doc_id, collection, chunk_count):
        self.updated_document_statuses.append({
            "document_id": doc_id,
            "collection": collection,
            "chunk_count": chunk_count
        })


class MockDocIQService:
    """Mock DocIQ service for testing."""
    
    def __init__(self):
        self.processed_documents = []
        self.processed_crawl_jobs = []
        self.handled_failures = []
    
    async def process_discovered_document(self, doc_id, doc_type, file_path, metadata):
        self.processed_documents.append({
            "document_id": doc_id,
            "document_type": doc_type,
            "file_path": file_path,
            "metadata": metadata
        })
    
    async def process_crawl_job_documents(self, crawl_job_id):
        self.processed_crawl_jobs.append(crawl_job_id)
    
    async def handle_crawl_job_failure(self, job_id, error_message):
        self.handled_failures.append({
            "job_id": job_id,
            "error_message": error_message
        })


class TestEventSystemIntegration:
    """Integration tests for the complete event system."""
    
    @pytest_asyncio.fixture
    async def event_system(self):
        """Create complete event system for testing."""
        # Create event store and bus
        event_store = InMemoryEventStore()
        event_bus = EventBus(event_store=event_store)
        
        # Create mock services
        crawling_service = MockCrawlingService()
        dociq_service = MockDocIQService()
        
        # Create event handlers
        crawling_handler = CrawlingServiceEventHandler(crawling_service)
        dociq_handler = DocIQServiceEventHandler(dociq_service)
        
        # Subscribe handlers to event bus
        await event_bus.subscribe(EventType.DOCIQ_PROCESSING_REQUESTED, crawling_handler)
        await event_bus.subscribe(EventType.DOCIQ_PROCESSING_COMPLETED, crawling_handler)
        await event_bus.subscribe(EventType.DOCIQ_PROCESSING_FAILED, crawling_handler)
        await event_bus.subscribe(EventType.EXTRACTION_COMPLETED, crawling_handler)
        await event_bus.subscribe(EventType.EMBEDDING_COMPLETED, crawling_handler)
        
        await event_bus.subscribe(EventType.FINANCIAL_DOCUMENT_DISCOVERED, dociq_handler)
        await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, dociq_handler)
        await event_bus.subscribe(EventType.CRAWL_JOB_FAILED, dociq_handler)
        
        # Start event bus
        await event_bus.start()
        
        yield {
            "event_bus": event_bus,
            "event_store": event_store,
            "crawling_service": crawling_service,
            "dociq_service": dociq_service,
            "crawling_handler": crawling_handler,
            "dociq_handler": dociq_handler,
        }
        
        # Cleanup
        await event_bus.stop()
    
    @pytest.mark.asyncio
    async def test_complete_crawling_to_dociq_workflow(self, event_system):
        """Test complete workflow from crawling to DocIQ processing."""
        event_bus = event_system["event_bus"]
        crawling_service = event_system["crawling_service"]
        dociq_service = event_system["dociq_service"]
        
        # Step 1: Financial document discovered during crawling
        document_discovered_event = FinancialDocumentDiscoveredEvent(
            source_service="crawling_service",
            data={
                "document_id": "doc123",
                "document_type": "10-K",
                "source_url": "https://example.com/annual-report.pdf",
                "file_path": "/path/to/annual-report.pdf",
                "company_name": "Test Company",
                "confidence_score": 0.95
            },
            correlation_id="workflow-123"
        )
        
        await event_bus.publish_event(document_discovered_event)
        
        # Step 2: Crawl job completed
        crawl_completed_event = CrawlJobCompletedEvent(
            source_service="crawling_service",
            data={
                "job_id": "job123",
                "job_name": "Test Crawl Job",
                "status": "completed",
                "documents_discovered": 10,
                "financial_documents_count": 3,
                "processing_time_seconds": 120.5
            },
            correlation_id="workflow-123"
        )
        
        await event_bus.publish_event(crawl_completed_event)
        
        # Step 3: DocIQ processing completed
        dociq_completed_event = DocIQProcessingCompletedEvent(
            source_service="dociq_service",
            data={
                "crawl_job_id": "job123",
                "extraction_results": {
                    "balance_sheet": {"total_assets": 1000000},
                    "income_statement": {"revenue": 500000}
                }
            },
            correlation_id="workflow-123"
        )
        
        await event_bus.publish_event(dociq_completed_event)
        
        # Wait for event processing
        await asyncio.sleep(0.5)
        
        # Verify DocIQ service processed the discovered document
        assert len(dociq_service.processed_documents) == 1
        processed_doc = dociq_service.processed_documents[0]
        assert processed_doc["document_id"] == "doc123"
        assert processed_doc["document_type"] == "10-K"
        assert processed_doc["metadata"]["company_name"] == "Test Company"
        
        # Verify DocIQ service processed the crawl job
        assert len(dociq_service.processed_crawl_jobs) == 1
        assert dociq_service.processed_crawl_jobs[0] == "job123"
        
        # Verify crawling service received DocIQ completion
        assert len(crawling_service.updated_job_statuses) == 1
        job_status = crawling_service.updated_job_statuses[0]
        assert job_status["job_id"] == "job123"
        assert job_status["status"] == "completed"
        assert "balance_sheet" in job_status["results"]
    
    @pytest.mark.asyncio
    async def test_event_persistence_and_audit_trail(self, event_system):
        """Test event persistence and audit trail functionality."""
        event_bus = event_system["event_bus"]
        event_store = event_system["event_store"]
        
        # Publish multiple events with same correlation ID
        correlation_id = "audit-test-123"
        
        events = [
            SystemEvent(
                event_type=EventType.CRAWL_JOB_STARTED,
                source_service="crawling_service",
                data={"job_id": "job456"},
                correlation_id=correlation_id
            ),
            SystemEvent(
                event_type=EventType.FINANCIAL_DOCUMENT_DISCOVERED,
                source_service="crawling_service",
                data={"document_id": "doc456"},
                correlation_id=correlation_id
            ),
            SystemEvent(
                event_type=EventType.DOCIQ_PROCESSING_COMPLETED,
                source_service="dociq_service",
                data={"workflow_id": "workflow456"},
                correlation_id=correlation_id
            ),
        ]
        
        for event in events:
            await event_bus.publish_event(event)
        
        # Wait for events to be processed and stored
        await asyncio.sleep(0.1)
        
        # Verify events are stored
        stored_events = await event_store.get_events()
        assert len(stored_events) >= 3
        
        # Verify events can be retrieved by correlation ID
        correlated_events = await event_store.get_events(correlation_id=correlation_id)
        assert len(correlated_events) == 3
        
        # Verify events are ordered by timestamp
        timestamps = [event.timestamp for event in correlated_events]
        assert timestamps == sorted(timestamps, reverse=True)  # Newest first
        
        # Verify event statistics
        stats = await event_store.get_event_statistics()
        assert stats["total_events"] >= 3
        assert len(stats["event_breakdown"]) > 0
    
    @pytest.mark.asyncio
    async def test_error_handling_and_failed_events(self, event_system):
        """Test error handling and failed event tracking."""
        event_bus = event_system["event_bus"]
        
        # Create an event that will cause handler to fail
        # (using an event type that no handler supports)
        unsupported_event = SystemEvent(
            event_type=EventType.SYSTEM_ERROR,  # No handler registered for this
            source_service="test_service",
            data={"error": "test error"}
        )
        
        await event_bus.publish_event(unsupported_event)
        
        # Wait for processing
        await asyncio.sleep(0.1)
        
        # Verify event was published but no handlers processed it
        metrics = event_bus.get_metrics()
        assert metrics["events_published"] >= 1
        
        # Verify system health
        health = await event_bus.health_check()
        assert health["status"] == "healthy"
        assert health["is_running"] is True
    
    @pytest.mark.asyncio
    async def test_concurrent_event_processing(self, event_system):
        """Test concurrent event processing with multiple handlers."""
        event_bus = event_system["event_bus"]
        dociq_service = event_system["dociq_service"]
        
        # Publish multiple events concurrently
        events = []
        for i in range(5):
            event = FinancialDocumentDiscoveredEvent(
                source_service="crawling_service",
                data={
                    "document_id": f"doc{i}",
                    "document_type": "10-K",
                    "source_url": f"https://example.com/doc{i}.pdf",
                    "file_path": f"/path/to/doc{i}.pdf"
                }
            )
            events.append(event)
        
        # Publish all events
        for event in events:
            await event_bus.publish_event(event)
        
        # Wait for all events to be processed
        await asyncio.sleep(1.0)
        
        # Verify all documents were processed
        assert len(dociq_service.processed_documents) == 5
        
        # Verify all document IDs are unique
        doc_ids = [doc["document_id"] for doc in dociq_service.processed_documents]
        assert len(set(doc_ids)) == 5  # All unique
    
    @pytest.mark.asyncio
    async def test_event_bus_metrics_and_monitoring(self, event_system):
        """Test event bus metrics and monitoring capabilities."""
        event_bus = event_system["event_bus"]
        
        # Publish some events
        for i in range(3):
            event = SystemEvent(
                event_type=EventType.CRAWL_JOB_COMPLETED,
                source_service="test_service",
                data={"job_id": f"job{i}"}
            )
            await event_bus.publish_event(event)
        
        # Wait for processing
        await asyncio.sleep(0.5)
        
        # Check metrics
        metrics = event_bus.get_metrics()
        assert metrics["events_published"] >= 3
        assert metrics["handlers_registered"] > 0
        
        # Check health status
        health = await event_bus.health_check()
        assert health["status"] == "healthy"
        assert health["is_running"] is True
        assert health["total_subscribers"] > 0
        
        # Check event history
        history = event_bus.get_event_history(limit=5)
        assert len(history) >= 3
        
        # Check subscriber counts
        crawl_subscribers = event_bus.get_subscriber_count(EventType.CRAWL_JOB_COMPLETED)
        assert crawl_subscribers > 0
        
        # Check all event types with subscribers
        event_types = event_bus.get_all_event_types()
        assert len(event_types) > 0