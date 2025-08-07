"""
Enhanced Crawling Service with DocIQ Integration

This service provides enhanced crawling capabilities with seamless DocIQ integration
for automatic financial document processing. It coordinates between crawling agents
and DocIQ services through event-driven patterns.
"""

import asyncio
import logging
import uuid
import re
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any

from app.agents.crawling_agent import CrawlingAgent
from app.events.event_bus import EventBus
from app.models.pydantic.event_models import (
    CrawlJobCompletedEvent,
    FinancialDocumentDiscoveredEvent,
    DocIQProcessingRequestedEvent,
    CrawlJobEventData,
    DocumentEventData,
    EventType,
    EventPriority
)
from app.models.pydantic.integration_models import (
    CrawlJobConfig,
    DocIQIntegrationConfig,
    DocIQWorkflowConfig,
    DocumentSource,
    DocumentSourceType,
    FinancialDocumentType,
    ExtractionConfig
)
from app.models.pydantic.crawl_models import JobStatus
from app.services.database import get_database
from app.utils.logger import get_logger

logger = get_logger(__name__)


class CrawlJobResult:
    """Result of a crawling job execution"""
    
    def __init__(
        self,
        job_id: str,
        job_name: str,
        status: JobStatus,
        documents_discovered: List[Dict[str, Any]] = None,
        financial_documents: List[Dict[str, Any]] = None,
        processing_time_seconds: float = 0.0,
        error_message: Optional[str] = None
    ):
        self.job_id = job_id
        self.job_name = job_name
        self.status = status
        self.documents_discovered = documents_discovered or []
        self.financial_documents = financial_documents or []
        self.processing_time_seconds = processing_time_seconds
        self.error_message = error_message
        self.created_at = datetime.now(timezone.utc)


class EnhancedCrawlingService:
    """
    Enhanced crawling service that can trigger DocIQ processing
    for discovered financial documents.
    
    This service coordinates crawling operations with DocIQ integration,
    providing automatic financial document detection and processing
    through event-driven communication patterns.
    """
    
    def __init__(
        self,
        event_bus: EventBus,
        database_manager: Optional[Any] = None
    ):
        """
        Initialize the enhanced crawling service.
        
        Args:
            event_bus: Event bus for service coordination
            database_manager: Database manager for persistence (unused, kept for compatibility)
        """
        self.event_bus = event_bus
        self.database_manager = database_manager  # Keep for compatibility but not used
        self.logger = get_logger(self.__class__.__name__)
        
        # Financial document patterns for detection (ordered by specificity)
        self.financial_patterns = {
            FinancialDocumentType.SEC_10K: [
                r'10-k', r'form\s+10-k'
            ],
            FinancialDocumentType.SEC_10Q: [
                r'10-q', r'form\s+10-q'
            ],
            FinancialDocumentType.SEC_8K: [
                r'8-k', r'form\s+8-k', r'current\s+report'
            ],
            FinancialDocumentType.ANNUAL_REPORT: [
                r'annual\s+report', r'yearly\s+report', r'financial\s+report'
            ],
            FinancialDocumentType.QUARTERLY_REPORT: [
                r'quarterly\s+report', r'q[1-4]\s+report', r'interim\s+report'
            ],
            FinancialDocumentType.EARNINGS_REPORT: [
                r'earnings\s+report', r'earnings\s+release', r'financial\s+results'
            ]
        }
        
        # Keywords that indicate financial content
        self.financial_keywords = [
            'financial', 'statement', 'balance sheet', 'income', 'cash flow',
            'earnings', 'revenue', 'assets', 'liabilities', 'equity',
            'sec filing', 'investor relations', 'quarterly results'
        ]
    
    def set_dociq_service(self, dociq_service: Any) -> None:
        """Set the DocIQ service (to avoid circular imports)"""
        self.dociq_service = dociq_service
    
    async def execute_crawl_job(self, config: CrawlJobConfig, job_id: str) -> CrawlJobResult:
        """
        Execute crawling job with execution tracking and result linkage.
        """
        start_time = datetime.now(timezone.utc)
        self.logger.info(f"Starting crawl job: {config.job_name} (ID: {job_id})")
        execution_id = None
        db = None
        try:
            # Publish job started event
            await self._publish_job_started_event(job_id, config)
            
            # Execute crawling
            crawl_result = await self._execute_crawling(job_id, config)
            
            # Calculate processing time
            end_time = datetime.now(timezone.utc)
            processing_time = (end_time - start_time).total_seconds()
            crawl_result.processing_time_seconds = processing_time
            
            # Store results in database
            result_id = await self._store_crawl_results(crawl_result)
            self.logger.info(f"[DEBUG] Stored crawl results: result_id={result_id} for job_id={job_id}")
            
            # Publish completion event
            await self._publish_job_completed_event(crawl_result)
            
            self.logger.info(
                f"Crawl job completed: {config.job_name} "
                f"({len(crawl_result.documents_discovered)} documents, "
                f"{len(crawl_result.financial_documents)} financial documents)"
            )
            
            return crawl_result
            
        except Exception as e:
            self.logger.error(f"Crawl job failed: {config.job_name} - {e}")
            end_time = datetime.now(timezone.utc)
            processing_time = (end_time - start_time).total_seconds()
            
            failed_result = CrawlJobResult(
                job_id=job_id,
                job_name=config.job_name,
                status=JobStatus.FAILED,
                processing_time_seconds=processing_time,
                error_message=str(e)
            )
            
            # Store failed result
            result_id = await self._store_crawl_results(failed_result)
            
            # Publish failure event
            await self._publish_job_failed_event(failed_result)
            
            return failed_result

    
    async def _execute_crawling(
        self, 
        job_id: str, 
        config: CrawlJobConfig
    ) -> CrawlJobResult:
        """
        Execute the actual crawling operation.
        
        Args:
            job_id: Unique job identifier
            config: Crawling configuration
            
        Returns:
            CrawlJobResult: Crawling results
        """
        # Initialize crawling agent
        max_depth = getattr(config, 'crawl_config', None).max_depth if getattr(config, 'crawl_config', None) else 1
        deep_crawl = getattr(config, 'crawl_type', None) == 'deep_crawl'
        crawling_agent = CrawlingAgent(
            base_urls=config.urls,
            deep_crawl=deep_crawl,
            max_depth=max_depth,
            max_pages=getattr(config, 'max_pages', 100)
        )
        
        # Execute crawling
        discovered_documents = crawling_agent.crawl()
        
        # Filter and classify financial documents
        financial_documents = await self._filter_financial_documents(discovered_documents)
        
        # Create result
        result = CrawlJobResult(
            job_id=job_id,
            job_name=config.job_name,
            status=JobStatus.COMPLETED,
            documents_discovered=discovered_documents,
            financial_documents=financial_documents
        )
        
        return result
    
    async def _filter_financial_documents(
        self,
        documents: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Filter documents for financial content and classify them.
        
        Args:
            documents: List of discovered documents
            
        Returns:
            List[Dict[str, Any]]: Filtered financial documents
        """
        financial_documents = []
        
        for doc in documents:
            # Skip failed documents
            if doc.get('status') == 'failed':
                continue
            
            # Detect financial document type
            doc_type = await self._detect_financial_document_type(doc)
            
            if doc_type != FinancialDocumentType.UNKNOWN:
                # Add document type and confidence score
                financial_doc = doc.copy()
                financial_doc['document_type'] = doc_type.value
                financial_doc['confidence_score'] = await self._calculate_confidence_score(doc)
                financial_doc['is_financial'] = True
                
                financial_documents.append(financial_doc)
                
                # Publish financial document discovered event
                await self._publish_financial_document_discovered_event(financial_doc)
        
        self.logger.info(f"Filtered {len(financial_documents)} financial documents from {len(documents)} total documents")
        
        return financial_documents
    
    async def _detect_financial_document_type(
        self, 
        document: Dict[str, Any]
    ) -> FinancialDocumentType:
        """
        Detect the type of financial document based on content and metadata.
        
        Args:
            document: Document to analyze
            
        Returns:
            FinancialDocumentType: Detected document type
        """
        import re
        
        # Get document content for analysis
        title = document.get('title', '').lower()
        url = document.get('source_url', '').lower()
        content = document.get('html_content', '').lower()
        
        # Combine all text for analysis
        text_to_analyze = f"{title} {url} {content}"
        
        # Check against financial document patterns
        for doc_type, patterns in self.financial_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_to_analyze, re.IGNORECASE):
                    return doc_type
        
        # Check for general financial keywords
        financial_keyword_count = sum(
            1 for keyword in self.financial_keywords
            if keyword in text_to_analyze
        )
        
        # If document has multiple financial keywords, classify as financial statement
        if financial_keyword_count >= 3:
            return FinancialDocumentType.FINANCIAL_STATEMENT
        
        return FinancialDocumentType.UNKNOWN
    
    async def _calculate_confidence_score(self, document: Dict[str, Any]) -> float:
        """
        Calculate confidence score for financial document classification.
        
        Args:
            document: Document to score
            
        Returns:
            float: Confidence score between 0.0 and 1.0
        """
        score = 0.0
        
        # Get document content
        title = document.get('title', '').lower()
        url = document.get('source_url', '').lower()
        content = document.get('html_content', '').lower()
        text_to_analyze = f"{title} {url} {content}"
        
        # Score based on financial keywords
        keyword_matches = sum(
            1 for keyword in self.financial_keywords
            if keyword in text_to_analyze
        )
        keyword_score = min(keyword_matches / len(self.financial_keywords), 1.0)
        score += keyword_score * 0.4
        
        # Score based on URL patterns
        financial_url_patterns = [
            'investor', 'sec', 'financial', 'earnings', 'annual-report',
            'quarterly-report', '10-k', '10-q'
        ]
        url_matches = sum(1 for pattern in financial_url_patterns if pattern in url)
        url_score = min(url_matches / len(financial_url_patterns), 1.0)
        score += url_score * 0.3
        
        # Score based on file type (PDFs are often financial documents)
        if url.endswith('.pdf') or 'pdf' in document.get('content_type', ''):
            score += 0.2
        
        # Score based on document structure (presence of tables, numbers)
        if 'table' in content or re.search(r'\$[\d,]+', content):
            score += 0.1
        
        return min(score, 1.0)
    
    async def _store_crawl_results(self, result: CrawlJobResult) -> str:
        """
        Store crawl results in database and return result_id.
        
        Args:
            result: Crawl job result to store
            
        Returns:
            str: Result ID (job_id for updates, or new document ID for inserts)
        """
        # Always use the database service directly
        # database_manager is kept for compatibility but not used
        
        try:
            # Store in MongoDB - Update existing job instead of inserting new one
            db = await get_database()
            collection = db.jobs_collection
            
            # Prepare update data
            update_data = {
                "status": result.status.value,
                "documents_discovered": len(result.documents_discovered),
                "documents_processed": len(result.financial_documents),
                "processing_time_seconds": result.processing_time_seconds,
                "error_message": result.error_message,
                "updated_at": result.created_at,
                "documents": result.documents_discovered,
                "financial_documents": result.financial_documents,
                "execution_id": getattr(result, "execution_id", None)
            }
            
            # If job completed successfully, set completion timestamp
            if result.status == JobStatus.COMPLETED:
                update_data["completed_at"] = result.created_at
                update_data["progress_percentage"] = 1.0
            
            # Update existing job record
            update_result = await collection.update_one(
                {"job_id": result.job_id},
                {"$set": update_data}
            )
            
            if update_result.matched_count > 0:
                self.logger.debug(f"Updated crawl results for job {result.job_id}")
                return result.job_id  # Return job_id as result_id for updates
            else:
                # If job doesn't exist, create a new one (fallback)
                document = {
                    "job_id": result.job_id,
                    "job_name": result.job_name,
                    "created_at": result.created_at,
                    **update_data
                }
                insert_result = await collection.insert_one(document)
                result_id = str(insert_result.inserted_id)
                self.logger.debug(f"Created new job record for {result.job_id}, result_id={result_id}")
                return result_id
                
        except Exception as e:
            self.logger.error(f"Failed to store crawl results: {e}")
            return None
    
    # Event publishing methods
    
    async def _publish_job_started_event(
        self, 
        job_id: str, 
        config: CrawlJobConfig
    ) -> None:
        """Publish crawl job started event"""
        event_data = CrawlJobEventData(
            job_id=job_id,
            job_name=config.job_name,
            job_type=getattr(config, 'job_type', 'crawl_job'),
            status=JobStatus.RUNNING.value,
            urls=getattr(config, 'urls', []),
            max_depth=getattr(config, 'crawl_config', getattr(config, 'max_depth', 1)).max_depth if getattr(config, 'crawl_config', None) else getattr(config, 'max_depth', 1),
            strategy=getattr(config, 'crawl_type', 'single_page')
        )
        
        event = CrawlJobCompletedEvent(
            source_service="crawling_service",
            data=event_data.dict(),
            correlation_id=job_id
        )
        event.event_type = EventType.CRAWL_JOB_STARTED
        
        await self.event_bus.publish_event(event)
    
    async def _publish_job_completed_event(self, result: CrawlJobResult) -> None:
        """Publish crawl job completed event"""
        event_data = CrawlJobEventData(
            job_id=result.job_id,
            job_name=result.job_name,
            job_type=getattr(result, 'job_type', 'crawl_job'),
            status=result.status.value,
            urls=getattr(result, 'urls', []),
            max_depth=getattr(result, 'max_depth', 1),
            strategy=getattr(result, 'strategy', 'single_page'),
            processing_time_seconds=result.processing_time_seconds
        )
        
        event = CrawlJobCompletedEvent(
            source_service="crawling_service",
            data=event_data.dict(),
            correlation_id=result.job_id
        )
        
        await self.event_bus.publish_event(event)
    
    async def _publish_job_failed_event(self, result: CrawlJobResult) -> None:
        """Publish crawl job failed event"""
        event_data = CrawlJobEventData(
            job_id=result.job_id,
            job_name=result.job_name,
            job_type=getattr(result, 'job_type', 'crawl_job'),
            status=result.status.value,
            urls=getattr(result, 'urls', []),
            max_depth=getattr(result, 'max_depth', 1),
            strategy=getattr(result, 'strategy', 'single_page'),
            processing_time_seconds=result.processing_time_seconds,
            error_message=result.error_message
        )
        
        event = CrawlJobCompletedEvent(
            source_service="crawling_service",
            data=event_data.dict(),
            correlation_id=result.job_id,
            priority=EventPriority.HIGH
        )
        event.event_type = EventType.CRAWL_JOB_FAILED
        
        await self.event_bus.publish_event(event)
    
    async def _publish_financial_document_discovered_event(
        self, 
        document: Dict[str, Any]
    ) -> None:
        """Publish financial document discovered event"""
        event_data = DocumentEventData(
            document_id=str(uuid.uuid4()),
            document_url=document.get('document_url', document.get('source_url', '')),
            document_type=document.get('document_type', 'unknown'),
            file_path=document.get('file_path', None),
            source_url=document.get('source_url', ''),
            title=document.get('title', None),
            content_type=document.get('content_type', None),
            file_size_bytes=document.get('file_size_bytes', None),
            is_financial_document=document.get('is_financial_document', True),
            financial_document_type=document.get('financial_document_type', None),
            confidence_score=document.get('confidence_score'),
            company_name=document.get('company_name', None),
            filing_date=document.get('filing_date', None),
            source_job_id=document.get('job_id', document.get('source_job_id', 'unknown_job')),
            discovered_at=datetime.now(timezone.utc),
            processing_requested=False,
            processing_job_id=None
        )
        
        event = FinancialDocumentDiscoveredEvent(
            source_service="crawling_service",
            data=event_data.dict()
        )
        
        await self.event_bus.publish_event(event)
    

    # Health and monitoring methods
    
    async def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get status of a crawl job.
        
        Args:
            job_id: Job identifier
            
        Returns:
            Optional[Dict[str, Any]]: Job status information
        """
        if not self.database_manager:
            return None
        
        try:
            db = await get_database()
            collection = db.jobs_collection
            
            job = await collection.find_one({"job_id": job_id})
            return job
            
        except Exception as e:
            self.logger.error(f"Failed to get job status: {e}")
            return None
    
    async def get_active_jobs(self) -> List[Dict[str, Any]]:
        """
        Get list of active crawl jobs.
        
        Returns:
            List[Dict[str, Any]]: List of active jobs
        """
        if not self.database_manager:
            return []
        
        try:
            db = await get_database()
            collection = db.jobs_collection
            
            cursor = collection.find({
                "status": {"$in": [JobStatus.PENDING.value, JobStatus.RUNNING.value]}
            })
            active_jobs = await cursor.to_list(length=100)
            
            return active_jobs
            
        except Exception as e:
            self.logger.error(f"Failed to get active jobs: {e}")
            return []
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on the crawling service.
        
        Returns:
            Dict[str, Any]: Health check results
        """
        health_status = {
            "service": "crawling_service",
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "components": {}
        }
        
        # Check event bus
        try:
            if hasattr(self.event_bus, 'health_check'):
                event_bus_health = await self.event_bus.health_check()
                health_status["components"]["event_bus"] = {
                    "status": "healthy" if event_bus_health.get("is_running", False) else "unhealthy",
                    "details": event_bus_health
                }
            else:
                health_status["components"]["event_bus"] = {
                    "status": "healthy" if self.event_bus else "unhealthy",
                    "details": "Event bus available"
                }
        except Exception as e:
            health_status["components"]["event_bus"] = {
                "status": "unhealthy",
                "error": str(e)
            }
        
        # Check database connection
        try:
            db = await get_database()
            await db.command("ping")
            health_status["components"]["database"] = {
                "status": "healthy",
                "details": "MongoDB connection successful"
            }
        except Exception as e:
            health_status["components"]["database"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["status"] = "degraded"
        

        return health_status