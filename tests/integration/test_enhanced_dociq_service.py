"""
Integration tests for the Enhanced DocIQ Service with Multi-Source Support

These tests verify the integration between the enhanced DocIQ service and
various document sources including crawl jobs, direct uploads, and URLs.
"""

import pytest
import asyncio
import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Dict, Any, List

from app.services.dociq_job_service import EnhancedDocIQService, DocumentMetadata, WorkflowResult
from app.services.dociq_settings_service import DocIQSettingsService
from app.events.event_bus import EventBus
from app.models.pydantic.event_models import (
    SystemEvent,
    EventType,
    FinancialDocumentDiscoveredEvent,
    CrawlJobCompletedEvent,
    DocIQProcessingRequestedEvent,
    DocumentEventData,
    CrawlJobEventData
)
from app.models.pydantic.integration_models import (
    DocIQWorkflowConfig,
    DocumentSource,
    DocumentSourceType,
    ExtractionConfig,
    DocumentFilters,
    FinancialDocumentType
)
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel
from app.agents.dociq_orchestrator import DocIQJobStatus


@pytest.fixture
def mock_settings_service():
    """Mock settings service"""
    service = AsyncMock(spec=DocIQSettingsService)
    service.get_settings.return_value = DocIQSettingsModel()
    return service


@pytest.fixture
def mock_event_bus():
    """Mock event bus"""
    event_bus = AsyncMock(spec=EventBus)
    event_bus.subscribe = AsyncMock(return_value=True)
    event_bus.publish_event = AsyncMock(return_value=True)
    event_bus.health_check = AsyncMock(return_value={"is_running": True})
    return event_bus


@pytest.fixture
def mock_database():
    """Mock database"""
    db = MagicMock()
    
    # Mock crawl jobs collection
    crawl_collection = AsyncMock()
    crawl_collection.find_one = AsyncMock(return_value={
        "job_id": "test_crawl_job",
        "financial_documents": [
            {
                "document_id": "doc1",
                "file_path": "/path/to/doc1.pdf",
                "source_url": "https://example.com/doc1.pdf",
                "document_type": "10-K",
                "confidence_score": 0.9
            },
            {
                "document_id": "doc2",
                "file_path": "/path/to/doc2.pdf",
                "source_url": "https://example.com/doc2.pdf",
                "document_type": "annual_report",
                "confidence_score": 0.8
            }
        ]
    })
    
    # Mock workflows collection
    workflows_collection = AsyncMock()
    workflows_collection.find = AsyncMock(return_value=AsyncMock())
    workflows_collection.replace_one = AsyncMock()
    
    # Mock metrics collection
    metrics_collection = AsyncMock()
    metrics_collection.insert_one = AsyncMock()
    
    db.crawl_jobs = crawl_collection
    db.dociq_workflows = workflows_collection
    db.dociq_metrics = metrics_collection
    db.command = AsyncMock(return_value={"ok": 1})
    
    return db


@pytest.fixture
async def enhanced_dociq_service(mock_settings_service, mock_event_bus, mock_database):
    """Create enhanced DocIQ service instance"""
    with patch('app.services.dociq_job_service.get_database', return_value=mock_database):
        service = EnhancedDocIQService(
            settings_service=mock_settings_service,
            event_bus=mock_event_bus
        )
        await service.initialize()
        return service


class TestEnhancedDocIQService:
    """Test suite for Enhanced DocIQ Service"""
    
    @pytest.mark.asyncio
    async def test_service_initialization(self, enhanced_dociq_service, mock_event_bus):
        """Test service initialization and event subscription"""
        service = enhanced_dociq_service
        
        # Verify service is initialized
        assert service.max_concurrent_workflows == 5
        assert service.db is not None
        
        # Verify event subscriptions
        assert mock_event_bus.subscribe.call_count == 3
        
        # Check specific event subscriptions
        call_args = [call[0] for call in mock_event_bus.subscribe.call_args_list]
        expected_events = [
            EventType.FINANCIAL_DOCUMENT_DISCOVERED,
            EventType.CRAWL_JOB_COMPLETED,
            EventType.DOCIQ_PROCESSING_REQUESTED
        ]
        
        for event_type in expected_events:
            assert any(event_type in args for args in call_args)
    
    @pytest.mark.asyncio
    async def test_create_workflow_with_crawl_job_source(self, enhanced_dociq_service):
        """Test creating workflow with crawl job document source"""
        service = enhanced_dociq_service
        
        # Create workflow config with crawl job source
        workflow_config = DocIQWorkflowConfig(
            workflow_name="Test Crawl Job Workflow",
            workflow_type="batch_extraction",
            document_sources=[
                DocumentSource(
                    source_type=DocumentSourceType.CRAWL_JOB,
                    source_id="test_crawl_job"
                )
            ],
            extraction_config=ExtractionConfig()
        )
        
        # Create workflow
        workflow_id = await service.create_workflow(workflow_config)
        
        # Verify workflow was created
        assert workflow_id is not None
        assert workflow_id in service.workflows
        assert workflow_id in service.workflow_progress
        assert workflow_id in service.workflow_logs
        
        # Verify workflow status
        status = service.get_workflow_status(workflow_id)
        assert status is not None
        assert status["workflow_name"] == "Test Crawl Job Workflow"
        assert status["workflow_type"] == "batch_extraction"
        assert status["document_sources"] == 1
    
    @pytest.mark.asyncio
    async def test_resolve_crawl_job_documents(self, enhanced_dociq_service):
        """Test resolving documents from crawl job"""
        service = enhanced_dociq_service
        
        # Create document source
        document_source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="test_crawl_job"
        )
        
        # Resolve documents
        documents = await service._resolve_document_sources([document_source])
        
        # Verify documents were resolved
        assert len(documents) == 2
        
        # Check first document
        doc1 = documents[0]
        assert doc1.document_id == "doc1"
        assert doc1.source_type == DocumentSourceType.CRAWL_JOB
        assert doc1.source_id == "test_crawl_job"
        assert doc1.file_path == "/path/to/doc1.pdf"
        assert doc1.original_url == "https://example.com/doc1.pdf"
        assert doc1.document_type == FinancialDocumentType.SEC_10K
        assert doc1.confidence_score == 0.9
        
        # Check second document
        doc2 = documents[1]
        assert doc2.document_id == "doc2"
        assert doc2.document_type == FinancialDocumentType.ANNUAL_REPORT
        assert doc2.confidence_score == 0.8
    
    @pytest.mark.asyncio
    async def test_resolve_documents_with_filters(self, enhanced_dociq_service):
        """Test resolving documents with filters applied"""
        service = enhanced_dociq_service
        
        # Create document source with filters
        filters = DocumentFilters(
            document_types=[FinancialDocumentType.SEC_10K],
            min_confidence_threshold=0.85
        )
        
        document_source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="test_crawl_job",
            filters=filters
        )
        
        # Resolve documents
        documents = await service._resolve_document_sources([document_source])
        
        # Verify only documents matching filters are returned
        assert len(documents) == 1
        assert documents[0].document_type == FinancialDocumentType.SEC_10K
        assert documents[0].confidence_score >= 0.85
    
    @pytest.mark.asyncio
    async def test_handle_financial_document_discovered_event(self, enhanced_dociq_service):
        """Test handling financial document discovered events"""
        service = enhanced_dociq_service
        
        # Create financial document discovered event
        document_data = DocumentEventData(
            document_id="discovered_doc_1",
            document_type="quarterly_report",
            source_url="https://example.com/q1_report.pdf",
            file_path="/path/to/q1_report.pdf",
            confidence_score=0.9
        )
        
        event = FinancialDocumentDiscoveredEvent(
            source_service="crawling_service",
            data=document_data.dict(),
            correlation_id="test_crawl_job"
        )
        
        # Handle event
        result = await service.handle_event(event)
        
        # Verify event was handled successfully
        assert result is True
        
        # Verify workflow was created for the discovered document
        assert len(service.workflows) > 0
        
        # Find the auto-created workflow
        auto_workflow = None
        for workflow_id, workflow_config in service.workflows.items():
            if "Auto-process discovered_doc_1" in workflow_config.workflow_name:
                auto_workflow = workflow_config
                break
        
        assert auto_workflow is not None
        assert auto_workflow.workflow_type == "real_time_extraction"
        assert len(auto_workflow.document_sources) == 1
    
    @pytest.mark.asyncio
    async def test_handle_crawl_job_completed_event(self, enhanced_dociq_service):
        """Test handling crawl job completed events"""
        service = enhanced_dociq_service
        
        # Create crawl job completed event
        crawl_data = CrawlJobEventData(
            job_id="completed_crawl_job",
            job_name="Test Crawl Job",
            status="completed",
            financial_documents_count=5
        )
        
        event = CrawlJobCompletedEvent(
            source_service="crawling_service",
            data=crawl_data.dict(),
            correlation_id="completed_crawl_job"
        )
        
        # Handle event
        result = await service.handle_event(event)
        
        # Verify event was handled successfully
        assert result is True
        
        # Verify workflow was created for the crawl job
        assert len(service.workflows) > 0
        
        # Find the batch processing workflow
        batch_workflow = None
        for workflow_id, workflow_config in service.workflows.items():
            if "Process crawl job completed_crawl_job" in workflow_config.workflow_name:
                batch_workflow = workflow_config
                break
        
        assert batch_workflow is not None
        assert batch_workflow.workflow_type == "batch_extraction"
        assert batch_workflow.source_crawl_job_id == "completed_crawl_job"
    
    @pytest.mark.asyncio
    async def test_handle_dociq_processing_requested_event(self, enhanced_dociq_service):
        """Test handling DocIQ processing requested events"""
        service = enhanced_dociq_service
        
        # Create workflow config data
        workflow_config_data = {
            "workflow_name": "Requested Processing Workflow",
            "workflow_type": "batch_extraction",
            "document_sources": [
                {
                    "source_type": "crawl_job",
                    "source_id": "requested_crawl_job"
                }
            ],
            "extraction_config": {
                "schemas": ["balance_sheet", "income_statement"]
            }
        }
        
        # Create processing requested event
        event_data = {
            "crawl_job_id": "requested_crawl_job",
            "workflow_name": "Requested Processing Workflow",
            "document_count": 3,
            "workflow_config": workflow_config_data
        }
        
        event = DocIQProcessingRequestedEvent(
            source_service="crawling_service",
            data=event_data,
            correlation_id="requested_crawl_job"
        )
        
        # Handle event
        result = await service.handle_event(event)
        
        # Verify event was handled successfully
        assert result is True
        
        # Verify workflow was created from the request
        assert len(service.workflows) > 0
        
        # Find the requested workflow
        requested_workflow = None
        for workflow_id, workflow_config in service.workflows.items():
            if workflow_config.workflow_name == "Requested Processing Workflow":
                requested_workflow = workflow_config
                break
        
        assert requested_workflow is not None
        assert requested_workflow.workflow_type == "batch_extraction"
    
    @pytest.mark.asyncio
    async def test_workflow_execution_with_mock_orchestrator(self, enhanced_dociq_service):
        """Test workflow execution with mocked orchestrator"""
        service = enhanced_dociq_service
        
        # Create workflow
        workflow_config = DocIQWorkflowConfig(
            workflow_name="Test Execution Workflow",
            workflow_type="batch_extraction",
            document_sources=[
                DocumentSource(
                    source_type=DocumentSourceType.CRAWL_JOB,
                    source_id="test_crawl_job"
                )
            ],
            extraction_config=ExtractionConfig()
        )
        
        workflow_id = await service.create_workflow(workflow_config)
        
        # Mock the orchestrator execution
        with patch('app.services.dociq_job_service.DocIQOrchestrator') as mock_orchestrator_class:
            mock_orchestrator = AsyncMock()
            mock_orchestrator_class.return_value = mock_orchestrator
            
            # Mock successful execution result
            from app.agents.dociq_orchestrator import DocIQJobResult, DocIQJobType
            mock_result = DocIQJobResult(
                job_id=workflow_id,
                job_type=DocIQJobType.FULL_PIPELINE,
                status=DocIQJobStatus.COMPLETED,
                started_at=datetime.now(timezone.utc),
                documents_processed=2,
                documents_successful=2,
                documents_failed=0,
                duration_seconds=120.0
            )
            mock_orchestrator.execute.return_value = mock_result
            
            # Start workflow
            success = await service.start_workflow(workflow_id)
            assert success is True
            
            # Wait for workflow execution to complete
            await asyncio.sleep(0.1)
            
            # Verify workflow result
            result = service.workflow_results.get(workflow_id)
            assert result is not None
            assert result.status == DocIQJobStatus.COMPLETED
            assert result.documents_processed == 2
            assert result.documents_successful == 2
            assert result.documents_failed == 0
    
    @pytest.mark.asyncio
    async def test_workflow_listing_and_filtering(self, enhanced_dociq_service):
        """Test workflow listing with filters"""
        service = enhanced_dociq_service
        
        # Create multiple workflows
        workflow_configs = [
            DocIQWorkflowConfig(
                workflow_name="Batch Workflow 1",
                workflow_type="batch_extraction",
                document_sources=[DocumentSource(source_type=DocumentSourceType.CRAWL_JOB, source_id="job1")],
                extraction_config=ExtractionConfig()
            ),
            DocIQWorkflowConfig(
                workflow_name="Real-time Workflow 1",
                workflow_type="real_time_extraction",
                document_sources=[DocumentSource(source_type=DocumentSourceType.DIRECT_UPLOAD, source_id="upload1")],
                extraction_config=ExtractionConfig()
            ),
            DocIQWorkflowConfig(
                workflow_name="Batch Workflow 2",
                workflow_type="batch_extraction",
                document_sources=[DocumentSource(source_type=DocumentSourceType.CRAWL_JOB, source_id="job2")],
                extraction_config=ExtractionConfig()
            )
        ]
        
        workflow_ids = []
        for config in workflow_configs:
            workflow_id = await service.create_workflow(config)
            workflow_ids.append(workflow_id)
        
        # Test listing all workflows
        all_workflows = service.list_workflows()
        assert len(all_workflows) == 3
        
        # Test filtering by workflow type
        batch_workflows = service.list_workflows(workflow_type_filter="batch_extraction")
        assert len(batch_workflows) == 2
        
        realtime_workflows = service.list_workflows(workflow_type_filter="real_time_extraction")
        assert len(realtime_workflows) == 1
        
        # Test filtering by status
        pending_workflows = service.list_workflows(status_filter=DocIQJobStatus.PENDING)
        assert len(pending_workflows) == 3  # All should be pending initially
    
    @pytest.mark.asyncio
    async def test_health_check(self, enhanced_dociq_service, mock_event_bus):
        """Test service health check"""
        service = enhanced_dociq_service
        
        # Perform health check
        health = await service.health_check()
        
        # Verify health check structure
        assert "service" in health
        assert "status" in health
        assert "timestamp" in health
        assert "components" in health
        assert "metrics" in health
        
        assert health["service"] == "enhanced_dociq_service"
        assert health["status"] in ["healthy", "degraded"]
        
        # Verify components
        components = health["components"]
        assert "event_bus" in components
        assert "database" in components
        assert "settings_service" in components
        
        # Verify metrics
        metrics = health["metrics"]
        assert "active_workflows" in metrics
        assert "queued_workflows" in metrics
        assert "system_load_percentage" in metrics
    
    @pytest.mark.asyncio
    async def test_workflow_cancellation(self, enhanced_dociq_service):
        """Test workflow cancellation"""
        service = enhanced_dociq_service
        
        # Create workflow
        workflow_config = DocIQWorkflowConfig(
            workflow_name="Cancellation Test Workflow",
            workflow_type="batch_extraction",
            document_sources=[
                DocumentSource(
                    source_type=DocumentSourceType.CRAWL_JOB,
                    source_id="test_crawl_job"
                )
            ],
            extraction_config=ExtractionConfig()
        )
        
        workflow_id = await service.create_workflow(workflow_config)
        
        # Cancel workflow
        success = await service.cancel_workflow(workflow_id, "test_user")
        assert success is True
        
        # Verify workflow status
        status = service.get_workflow_status(workflow_id)
        assert status is not None
        
        # Verify workflow is not in active or queued lists
        assert workflow_id not in service.active_workflows
        assert workflow_id not in service.workflow_queue
    
    @pytest.mark.asyncio
    async def test_document_filters_application(self, enhanced_dociq_service):
        """Test document filters are properly applied"""
        service = enhanced_dociq_service
        
        # Test document matching filters
        document = {
            "document_type": "10-K",
            "confidence_score": 0.9,
            "file_path": "/path/to/doc.pdf"
        }
        
        # Create filters
        filters = DocumentFilters(
            document_types=[FinancialDocumentType.SEC_10K],
            min_confidence_threshold=0.8,
            allowed_extensions=[".pdf"]
        )
        
        # Test matching document
        matches = service._document_matches_filters(document, filters)
        assert matches is True
        
        # Test non-matching document type
        document["document_type"] = "unknown"
        matches = service._document_matches_filters(document, filters)
        assert matches is False
        
        # Test low confidence score
        document["document_type"] = "10-K"
        document["confidence_score"] = 0.7
        matches = service._document_matches_filters(document, filters)
        assert matches is False
    
    @pytest.mark.asyncio
    async def test_service_shutdown(self, enhanced_dociq_service):
        """Test service shutdown"""
        service = enhanced_dociq_service
        
        # Create some workflows
        workflow_config = DocIQWorkflowConfig(
            workflow_name="Shutdown Test Workflow",
            workflow_type="batch_extraction",
            document_sources=[
                DocumentSource(
                    source_type=DocumentSourceType.CRAWL_JOB,
                    source_id="test_crawl_job"
                )
            ],
            extraction_config=ExtractionConfig()
        )
        
        workflow_id = await service.create_workflow(workflow_config)
        
        # Shutdown service
        await service.shutdown()
        
        # Verify cleanup tasks are cancelled
        assert service._cleanup_task is None or service._cleanup_task.cancelled()
        assert service._metrics_task is None or service._metrics_task.cancelled()


if __name__ == "__main__":
    pytest.main([__file__])