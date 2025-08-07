"""
Integration tests for Enhanced Crawling Service with DocIQ Integration

These tests verify the complete integration workflow between crawling
and DocIQ services, including event-driven communication and error handling.
"""

import asyncio
import pytest
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Dict, Any, List

from app.services.crawling_service import EnhancedCrawlingService, CrawlJobResult
from app.events.event_bus import EventBus
from app.models.pydantic.event_models import EventType, CrawlJobCompletedEvent, FinancialDocumentDiscoveredEvent
from app.models.pydantic.integration_models import (
    CrawlJobConfig,
    DocIQIntegrationConfig,
    FinancialDocumentType,
    ExtractionSchema
)
from app.models.pydantic.crawl_models import JobStatus


@pytest.fixture
def event_bus():
    """Create event bus for testing"""
    bus = EventBus()
    return bus


@pytest.fixture
def mock_dociq_service():
    """Create mock DocIQ service"""
    service = AsyncMock()
    service.create_workflow = AsyncMock(return_value={"workflow_id": "test-workflow-123"})
    service.health_check = AsyncMock(return_value={"status": "healthy"})
    return service


@pytest.fixture
def mock_database_manager():
    """Create mock database manager"""
    manager = AsyncMock()
    return manager


@pytest.fixture
def sample_crawl_config():
    """Create sample crawl configuration with DocIQ integration"""
    return CrawlJobConfig(
        job_name="Test Financial Crawl",
        urls=["https://example.com/investor-relations"],
        crawl_depth=2,
        dociq_integration=DocIQIntegrationConfig(
            enabled=True,
            auto_process_financial_docs=True,
            extraction_schemas=[
                ExtractionSchema.BALANCE_SHEET,
                ExtractionSchema.INCOME_STATEMENT
            ],
            document_type_filters=[
                FinancialDocumentType.SEC_10K,
                FinancialDocumentType.ANNUAL_REPORT
            ],
            min_confidence_threshold=0.8
        )
    )


@pytest.fixture
def sample_crawl_config_no_integration():
    """Create sample crawl configuration without DocIQ integration"""
    return CrawlJobConfig(
        job_name="Test Basic Crawl",
        urls=["https://example.com/news"],
        crawl_depth=1
    )


@pytest.fixture
def sample_documents():
    """Create sample discovered documents"""
    return [
        {
            "source_url": "https://example.com/annual-report-2023.pdf",
            "title": "Annual Report 2023",
            "html_content": "This is the annual financial report containing balance sheet and income statement data.",
            "content_type": "application/pdf",
            "status_code": 200
        },
        {
            "source_url": "https://example.com/10-k-filing.html",
            "title": "Form 10-K Filing",
            "html_content": "SEC 10-K filing with comprehensive financial statements and earnings data.",
            "content_type": "text/html",
            "status_code": 200
        },
        {
            "source_url": "https://example.com/news-article.html",
            "title": "Company News",
            "html_content": "Latest company news and updates about product launches.",
            "content_type": "text/html",
            "status_code": 200
        }
    ]


class TestEnhancedCrawlingService:
    """Test suite for Enhanced Crawling Service"""
    
    @pytest.mark.asyncio
    async def test_crawl_job_execution_with_dociq_integration(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager,
        sample_crawl_config,
        sample_documents
    ):
        """Test complete crawl job execution with DocIQ integration enabled"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # Mock crawling agent
        with patch('app.services.crawling_service.CrawlingAgent') as mock_agent_class:
            mock_agent = MagicMock()
            mock_agent.crawl.return_value = sample_documents
            mock_agent_class.return_value = mock_agent
            
            # Mock database operations
            with patch('app.services.crawling_service.get_database') as mock_get_db:
                mock_db = AsyncMock()
                mock_collection = AsyncMock()
                mock_db.crawl_jobs = mock_collection
                mock_get_db.return_value = mock_db
                
                # Execute crawl job
                result = await service.execute_crawl_job(sample_crawl_config)
                
                # Verify result
                assert result.status == JobStatus.COMPLETED
                assert result.job_name == "Test Financial Crawl"
                assert len(result.documents_discovered) == 3
                assert len(result.financial_documents) >= 2  # Should detect financial documents
                assert result.processing_time_seconds > 0
                
                # Verify DocIQ service was called
                mock_dociq_service.create_workflow.assert_called_once()
                
                # Verify database storage
                mock_collection.insert_one.assert_called_once()
                
                # Verify events were published
                event_history = event_bus.get_event_history()
                assert len(event_history) >= 3  # Started, completed, and document discovered events
                
                # Check for specific event types
                event_types = [event.event_type for event in event_history]
                assert EventType.CRAWL_JOB_STARTED in event_types
                assert EventType.CRAWL_JOB_COMPLETED in event_types
                assert EventType.FINANCIAL_DOCUMENT_DISCOVERED in event_types
    
    @pytest.mark.asyncio
    async def test_crawl_job_execution_without_dociq_integration(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager,
        sample_crawl_config_no_integration,
        sample_documents
    ):
        """Test crawl job execution without DocIQ integration"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # Mock crawling agent
        with patch('app.services.crawling_service.CrawlingAgent') as mock_agent_class:
            mock_agent = MagicMock()
            mock_agent.crawl.return_value = sample_documents
            mock_agent_class.return_value = mock_agent
            
            # Mock database operations
            with patch('app.services.crawling_service.get_database') as mock_get_db:
                mock_db = AsyncMock()
                mock_collection = AsyncMock()
                mock_db.crawl_jobs = mock_collection
                mock_get_db.return_value = mock_db
                
                # Execute crawl job
                result = await service.execute_crawl_job(sample_crawl_config_no_integration)
                
                # Verify result
                assert result.status == JobStatus.COMPLETED
                assert result.job_name == "Test Basic Crawl"
                assert len(result.documents_discovered) == 3
                assert len(result.financial_documents) == 0  # No financial filtering without integration
                
                # Verify DocIQ service was NOT called
                mock_dociq_service.create_workflow.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_financial_document_detection_and_filtering(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager
    ):
        """Test financial document detection and filtering logic"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # Test documents with various financial indicators
        test_documents = [
            {
                "source_url": "https://example.com/annual-report.pdf",
                "title": "Annual Report 2023",
                "html_content": "Financial statements including balance sheet and income statement",
                "content_type": "application/pdf"
            },
            {
                "source_url": "https://example.com/10-k-filing.html",
                "title": "Form 10-K",
                "html_content": "SEC filing with comprehensive financial data and earnings",
                "content_type": "text/html"
            },
            {
                "source_url": "https://example.com/blog-post.html",
                "title": "Company Blog",
                "html_content": "Latest news about our product development and team updates",
                "content_type": "text/html"
            }
        ]
        
        # Filter financial documents
        financial_docs = await service._filter_financial_documents(
            test_documents,
            [FinancialDocumentType.ANNUAL_REPORT, FinancialDocumentType.SEC_10K]
        )
        
        # Verify filtering results
        assert len(financial_docs) == 2
        
        # Check document types were detected correctly
        doc_types = [doc['document_type'] for doc in financial_docs]
        assert FinancialDocumentType.ANNUAL_REPORT.value in doc_types
        assert FinancialDocumentType.SEC_10K.value in doc_types
        
        # Check confidence scores were calculated
        for doc in financial_docs:
            assert 'confidence_score' in doc
            assert 0.0 <= doc['confidence_score'] <= 1.0
            assert doc['is_financial'] is True
    
    @pytest.mark.asyncio
    async def test_document_type_detection(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager
    ):
        """Test financial document type detection logic"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # Test cases for different document types
        test_cases = [
            {
                "document": {
                    "title": "Annual Report 2023",
                    "source_url": "https://example.com/annual-report.pdf",
                    "html_content": "This annual report contains financial statements"
                },
                "expected_type": FinancialDocumentType.ANNUAL_REPORT
            },
            {
                "document": {
                    "title": "Form 10-K Filing",
                    "source_url": "https://example.com/sec/10-k.html",
                    "html_content": "SEC 10-K form with comprehensive financial data"
                },
                "expected_type": FinancialDocumentType.SEC_10K
            },
            {
                "document": {
                    "title": "Quarterly Report Q3",
                    "source_url": "https://example.com/q3-report.pdf",
                    "html_content": "Quarterly financial results and earnings"
                },
                "expected_type": FinancialDocumentType.QUARTERLY_REPORT
            },
            {
                "document": {
                    "title": "Company News",
                    "source_url": "https://example.com/news.html",
                    "html_content": "Latest company updates and product launches"
                },
                "expected_type": FinancialDocumentType.UNKNOWN
            }
        ]
        
        # Test each case
        for test_case in test_cases:
            detected_type = await service._detect_financial_document_type(
                test_case["document"]
            )
            assert detected_type == test_case["expected_type"]
    
    @pytest.mark.asyncio
    async def test_confidence_score_calculation(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager
    ):
        """Test confidence score calculation for financial documents"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # High confidence document (PDF with financial keywords)
        high_confidence_doc = {
            "title": "Annual Financial Report 2023",
            "source_url": "https://example.com/investor/annual-report.pdf",
            "html_content": "Balance sheet, income statement, cash flow, earnings, revenue, assets, liabilities",
            "content_type": "application/pdf"
        }
        
        # Low confidence document (non-financial content)
        low_confidence_doc = {
            "title": "Company Blog Post",
            "source_url": "https://example.com/blog/update.html",
            "html_content": "Product updates and team news",
            "content_type": "text/html"
        }
        
        # Calculate scores
        high_score = await service._calculate_confidence_score(high_confidence_doc)
        low_score = await service._calculate_confidence_score(low_confidence_doc)
        
        # Verify scores
        assert 0.0 <= high_score <= 1.0
        assert 0.0 <= low_score <= 1.0
        assert high_score > low_score
        assert high_score > 0.5  # Should be high confidence
        assert low_score < 0.3   # Should be low confidence
    
    @pytest.mark.asyncio
    async def test_dociq_processing_trigger(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager,
        sample_crawl_config
    ):
        """Test DocIQ processing trigger logic"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # Create crawl result with financial documents
        crawl_result = CrawlJobResult(
            job_id="test-job-123",
            job_name="Test Job",
            status=JobStatus.COMPLETED,
            financial_documents=[
                {
                    "document_type": FinancialDocumentType.ANNUAL_REPORT.value,
                    "confidence_score": 0.9,
                    "source_url": "https://example.com/report.pdf"
                },
                {
                    "document_type": FinancialDocumentType.SEC_10K.value,
                    "confidence_score": 0.7,  # Below threshold
                    "source_url": "https://example.com/10k.html"
                }
            ]
        )
        
        # Trigger DocIQ processing
        await service._trigger_dociq_processing(
            crawl_result,
            sample_crawl_config.dociq_integration
        )
        
        # Verify DocIQ service was called
        mock_dociq_service.create_workflow.assert_called_once()
        
        # Verify events were published
        event_history = event_bus.get_event_history()
        dociq_events = [
            event for event in event_history
            if event.event_type == EventType.DOCIQ_PROCESSING_REQUESTED
        ]
        assert len(dociq_events) == 1
    
    @pytest.mark.asyncio
    async def test_error_handling_crawl_failure(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager,
        sample_crawl_config
    ):
        """Test error handling when crawling fails"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # Mock crawling agent to raise exception
        with patch('app.services.crawling_service.CrawlingAgent') as mock_agent_class:
            mock_agent = MagicMock()
            mock_agent.crawl.side_effect = Exception("Network error")
            mock_agent_class.return_value = mock_agent
            
            # Mock database operations
            with patch('app.services.crawling_service.get_database') as mock_get_db:
                mock_db = AsyncMock()
                mock_collection = AsyncMock()
                mock_db.crawl_jobs = mock_collection
                mock_get_db.return_value = mock_db
                
                # Execute crawl job
                result = await service.execute_crawl_job(sample_crawl_config)
                
                # Verify failure handling
                assert result.status == JobStatus.FAILED
                assert result.error_message == "Network error"
                assert len(result.documents_discovered) == 0
                
                # Verify failure event was published
                event_history = event_bus.get_event_history()
                failure_events = [
                    event for event in event_history
                    if event.event_type == EventType.CRAWL_JOB_FAILED
                ]
                assert len(failure_events) == 1
    
    @pytest.mark.asyncio
    async def test_error_handling_dociq_failure(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager,
        sample_crawl_config,
        sample_documents
    ):
        """Test error handling when DocIQ processing fails"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # Mock DocIQ service to fail
        mock_dociq_service.create_workflow.side_effect = Exception("DocIQ service error")
        
        # Mock crawling agent
        with patch('app.services.crawling_service.CrawlingAgent') as mock_agent_class:
            mock_agent = MagicMock()
            mock_agent.crawl.return_value = sample_documents
            mock_agent_class.return_value = mock_agent
            
            # Mock database operations
            with patch('app.services.crawling_service.get_database') as mock_get_db:
                mock_db = AsyncMock()
                mock_collection = AsyncMock()
                mock_db.crawl_jobs = mock_collection
                mock_get_db.return_value = mock_db
                
                # Execute crawl job
                result = await service.execute_crawl_job(sample_crawl_config)
                
                # Verify crawl job still succeeds despite DocIQ failure
                assert result.status == JobStatus.COMPLETED
                assert len(result.documents_discovered) == 3
                
                # Verify DocIQ processing was attempted
                mock_dociq_service.create_workflow.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_concurrent_job_processing(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager,
        sample_crawl_config,
        sample_documents
    ):
        """Test concurrent processing of multiple crawl jobs"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # Create multiple job configurations
        job_configs = [
            CrawlJobConfig(
                job_name=f"Test Job {i}",
                urls=[f"https://example{i}.com"],
                crawl_depth=1
            )
            for i in range(3)
        ]
        
        # Mock crawling agent
        with patch('app.services.crawling_service.CrawlingAgent') as mock_agent_class:
            mock_agent = MagicMock()
            mock_agent.crawl.return_value = sample_documents
            mock_agent_class.return_value = mock_agent
            
            # Mock database operations
            with patch('app.services.crawling_service.get_database') as mock_get_db:
                mock_db = AsyncMock()
                mock_collection = AsyncMock()
                mock_db.crawl_jobs = mock_collection
                mock_get_db.return_value = mock_db
                
                # Execute jobs concurrently
                tasks = [
                    service.execute_crawl_job(config)
                    for config in job_configs
                ]
                results = await asyncio.gather(*tasks)
                
                # Verify all jobs completed successfully
                assert len(results) == 3
                for i, result in enumerate(results):
                    assert result.status == JobStatus.COMPLETED
                    assert result.job_name == f"Test Job {i}"
                
                # Verify database operations
                assert mock_collection.insert_one.call_count == 3
    
    @pytest.mark.asyncio
    async def test_health_check(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager
    ):
        """Test service health check functionality"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # Mock database operations
        with patch('app.services.crawling_service.get_database') as mock_get_db:
            mock_db = AsyncMock()
            mock_db.command = AsyncMock(return_value={"ok": 1})
            mock_get_db.return_value = mock_db
            
            # Perform health check
            health_status = await service.health_check()
            
            # Verify health check results
            assert health_status["service"] == "crawling_service"
            assert health_status["status"] == "healthy"
            assert "timestamp" in health_status
            assert "components" in health_status
            
            # Check component statuses
            components = health_status["components"]
            assert "event_bus" in components
            assert "database" in components
            assert "dociq_service" in components
            
            assert components["event_bus"]["status"] == "healthy"
            assert components["database"]["status"] == "healthy"
            assert components["dociq_service"]["status"] == "healthy"
    
    @pytest.mark.asyncio
    async def test_job_status_retrieval(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager
    ):
        """Test job status retrieval functionality"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # Mock database operations
        with patch('app.services.crawling_service.get_database') as mock_get_db:
            mock_db = AsyncMock()
            mock_collection = AsyncMock()
            mock_collection.find_one = AsyncMock(return_value={
                "job_id": "test-job-123",
                "job_name": "Test Job",
                "status": "completed",
                "documents_discovered": 5
            })
            mock_db.crawl_jobs = mock_collection
            mock_get_db.return_value = mock_db
            
            # Get job status
            status = await service.get_job_status("test-job-123")
            
            # Verify status retrieval
            assert status is not None
            assert status["job_id"] == "test-job-123"
            assert status["job_name"] == "Test Job"
            assert status["status"] == "completed"
            assert status["documents_discovered"] == 5
    
    @pytest.mark.asyncio
    async def test_active_jobs_retrieval(
        self,
        event_bus,
        mock_dociq_service,
        mock_database_manager
    ):
        """Test active jobs retrieval functionality"""
        
        # Create service
        service = EnhancedCrawlingService(
            event_bus=event_bus,
            dociq_service=mock_dociq_service,
            database_manager=mock_database_manager
        )
        
        # Mock database operations
        with patch('app.services.crawling_service.get_database') as mock_get_db:
            mock_db = AsyncMock()
            mock_collection = AsyncMock()
            mock_cursor = AsyncMock()
            mock_cursor.to_list = AsyncMock(return_value=[
                {"job_id": "job-1", "status": "running"},
                {"job_id": "job-2", "status": "pending"}
            ])
            mock_collection.find.return_value = mock_cursor
            mock_db.crawl_jobs = mock_collection
            mock_get_db.return_value = mock_db
            
            # Get active jobs
            active_jobs = await service.get_active_jobs()
            
            # Verify active jobs retrieval
            assert len(active_jobs) == 2
            assert active_jobs[0]["job_id"] == "job-1"
            assert active_jobs[1]["job_id"] == "job-2"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])