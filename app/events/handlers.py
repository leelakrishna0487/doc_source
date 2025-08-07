"""
Event handlers for the DocIQ-Crawling integration system.

This module provides concrete event handler implementations for
crawling and DocIQ services to enable service-to-service communication.
"""

import logging
from typing import List, Optional, Dict, Any

from app.models.pydantic.event_models import (
    SystemEvent,
    EventHandler,
    EventType,
    CrawlJobEventData,
    DocumentEventData,
    ExtractionEventData,
    EmbeddingEventData,
)

logger = logging.getLogger(__name__)


class BaseEventHandler(EventHandler):
    """
    Base event handler with common functionality.
    
    Provides logging, error handling, and basic event processing
    capabilities that can be extended by specific handlers.
    """
    
    def __init__(self, service_name: str):
        """
        Initialize base event handler.
        
        Args:
            service_name: Name of the service this handler belongs to
        """
        self.service_name = service_name
        self.processed_events = 0
        self.failed_events = 0
    
    async def handle_event(self, event: SystemEvent) -> bool:
        """
        Handle a system event with logging and error tracking.
        
        Args:
            event: The event to handle
            
        Returns:
            bool: True if event was handled successfully, False otherwise
        """
        try:
            logger.info(
                f"{self.service_name} handling event {event.event_type} "
                f"(ID: {event.event_id})"
            )
            
            # Call specific handler method
            success = await self._handle_specific_event(event)
            
            if success:
                self.processed_events += 1
                logger.debug(
                    f"Event {event.event_id} processed successfully by "
                    f"{self.service_name}"
                )
            else:
                self.failed_events += 1
                logger.warning(
                    f"Event {event.event_id} processing failed in "
                    f"{self.service_name}"
                )
            
            return success
            
        except Exception as e:
            self.failed_events += 1
            logger.error(
                f"Error handling event {event.event_id} in {self.service_name}: {e}"
            )
            return False
    
    async def _handle_specific_event(self, event: SystemEvent) -> bool:
        """
        Handle specific event type. Override in subclasses.
        
        Args:
            event: The event to handle
            
        Returns:
            bool: True if event was handled successfully, False otherwise
        """
        logger.warning(
            f"No specific handler for event type {event.event_type} "
            f"in {self.service_name}"
        )
        return True
    
    def get_metrics(self) -> Dict[str, int]:
        """
        Get handler metrics.
        
        Returns:
            Dict[str, int]: Handler metrics
        """
        return {
            "processed_events": self.processed_events,
            "failed_events": self.failed_events,
        }


class CrawlingServiceEventHandler(BaseEventHandler):
    """
    Event handler for the crawling service.
    
    Handles events related to DocIQ processing requests and
    coordinates with the DocIQ service for document processing.
    """
    
    def __init__(self, crawling_service=None):
        """
        Initialize crawling service event handler.
        
        Args:
            crawling_service: Reference to the crawling service instance
        """
        super().__init__("CrawlingService")
        self.crawling_service = crawling_service
    
    def get_supported_event_types(self) -> List[EventType]:
        """Get the list of event types this handler supports."""
        return [
            EventType.DOCIQ_PROCESSING_REQUESTED,
            EventType.DOCIQ_PROCESSING_COMPLETED,
            EventType.DOCIQ_PROCESSING_FAILED,
            EventType.EXTRACTION_COMPLETED,
            EventType.EMBEDDING_COMPLETED,
        ]
    
    async def _handle_specific_event(self, event: SystemEvent) -> bool:
        """Handle specific event types for the crawling service."""
        
        if event.event_type == EventType.DOCIQ_PROCESSING_REQUESTED:
            return await self._handle_dociq_processing_requested(event)
        
        elif event.event_type == EventType.DOCIQ_PROCESSING_COMPLETED:
            return await self._handle_dociq_processing_completed(event)
        
        elif event.event_type == EventType.DOCIQ_PROCESSING_FAILED:
            return await self._handle_dociq_processing_failed(event)
        
        elif event.event_type == EventType.EXTRACTION_COMPLETED:
            return await self._handle_extraction_completed(event)
        
        elif event.event_type == EventType.EMBEDDING_COMPLETED:
            return await self._handle_embedding_completed(event)
        
        return False
    
    async def _handle_dociq_processing_requested(self, event: SystemEvent) -> bool:
        """Handle DocIQ processing request events."""
        try:
            # Extract request data
            request_data = event.data
            crawl_job_id = request_data.get("crawl_job_id")
            document_ids = request_data.get("document_ids", [])
            
            logger.info(
                f"DocIQ processing requested for crawl job {crawl_job_id} "
                f"with {len(document_ids)} documents"
            )
            
            # If crawling service is available, trigger DocIQ processing
            if self.crawling_service:
                await self.crawling_service.trigger_dociq_processing(
                    crawl_job_id, document_ids
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle DocIQ processing request: {e}")
            return False
    
    async def _handle_dociq_processing_completed(self, event: SystemEvent) -> bool:
        """Handle DocIQ processing completion events."""
        try:
            # Extract completion data
            completion_data = event.data
            crawl_job_id = completion_data.get("crawl_job_id")
            extraction_results = completion_data.get("extraction_results", {})
            
            logger.info(
                f"DocIQ processing completed for crawl job {crawl_job_id}"
            )
            
            # Update crawl job status if crawling service is available
            if self.crawling_service:
                await self.crawling_service.update_job_dociq_status(
                    crawl_job_id, "completed", extraction_results
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle DocIQ processing completion: {e}")
            return False
    
    async def _handle_dociq_processing_failed(self, event: SystemEvent) -> bool:
        """Handle DocIQ processing failure events."""
        try:
            # Extract failure data
            failure_data = event.data
            crawl_job_id = failure_data.get("crawl_job_id")
            error_message = failure_data.get("error_message")
            
            logger.warning(
                f"DocIQ processing failed for crawl job {crawl_job_id}: "
                f"{error_message}"
            )
            
            # Update crawl job status if crawling service is available
            if self.crawling_service:
                await self.crawling_service.update_job_dociq_status(
                    crawl_job_id, "failed", {"error": error_message}
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle DocIQ processing failure: {e}")
            return False
    
    async def _handle_extraction_completed(self, event: SystemEvent) -> bool:
        """Handle extraction completion events."""
        try:
            extraction_data = ExtractionEventData(**event.data)
            
            logger.info(
                f"Extraction completed for document {extraction_data.document_id}"
            )
            
            # Update document status if crawling service is available
            if self.crawling_service:
                await self.crawling_service.update_document_extraction_status(
                    extraction_data.document_id,
                    extraction_data.status,
                    extraction_data.confidence_score
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle extraction completion: {e}")
            return False
    
    async def _handle_embedding_completed(self, event: SystemEvent) -> bool:
        """Handle embedding completion events."""
        try:
            embedding_data = EmbeddingEventData(**event.data)
            
            logger.info(
                f"Embedding completed for document {embedding_data.document_id}"
            )
            
            # Update document status if crawling service is available
            if self.crawling_service:
                await self.crawling_service.update_document_embedding_status(
                    embedding_data.document_id,
                    embedding_data.collection_name,
                    embedding_data.chunk_count
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle embedding completion: {e}")
            return False


class DocIQServiceEventHandler(BaseEventHandler):
    """
    Event handler for the DocIQ service.
    
    Handles events related to document discovery and crawl job completion
    to automatically process financial documents.
    """
    
    def __init__(self, dociq_service=None):
        """
        Initialize DocIQ service event handler.
        
        Args:
            dociq_service: Reference to the DocIQ service instance
        """
        super().__init__("DocIQService")
        self.dociq_service = dociq_service
    
    def get_supported_event_types(self) -> List[EventType]:
        """Get the list of event types this handler supports."""
        return [
            EventType.FINANCIAL_DOCUMENT_DISCOVERED,
            EventType.CRAWL_JOB_COMPLETED,
            EventType.CRAWL_JOB_FAILED,
        ]
    
    async def _handle_specific_event(self, event: SystemEvent) -> bool:
        """Handle specific event types for the DocIQ service."""
        
        if event.event_type == EventType.FINANCIAL_DOCUMENT_DISCOVERED:
            return await self._handle_financial_document_discovered(event)
        
        elif event.event_type == EventType.CRAWL_JOB_COMPLETED:
            return await self._handle_crawl_job_completed(event)
        
        elif event.event_type == EventType.CRAWL_JOB_FAILED:
            return await self._handle_crawl_job_failed(event)
        
        return False
    
    async def _handle_financial_document_discovered(self, event: SystemEvent) -> bool:
        """Handle financial document discovery events."""
        try:
            document_data = DocumentEventData(**event.data)
            
            logger.info(
                f"Financial document discovered: {document_data.document_type} "
                f"from {document_data.source_url}"
            )
            
            # Auto-process discovered financial documents if DocIQ service is available
            if self.dociq_service:
                await self.dociq_service.process_discovered_document(
                    document_data.document_id,
                    document_data.document_type,
                    document_data.file_path,
                    {
                        "source_url": document_data.source_url,
                        "company_name": document_data.company_name,
                        "filing_date": document_data.filing_date,
                        "confidence_score": document_data.confidence_score,
                    }
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle financial document discovery: {e}")
            return False
    
    async def _handle_crawl_job_completed(self, event: SystemEvent) -> bool:
        """Handle crawl job completion events."""
        try:
            crawl_data = CrawlJobEventData(**event.data)
            
            logger.info(
                f"Crawl job {crawl_data.job_id} completed."
            )
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle crawl job completion: {e}")
            return False
    
    async def _handle_crawl_job_failed(self, event: SystemEvent) -> bool:
        """Handle crawl job failure events."""
        try:
            crawl_data = CrawlJobEventData(**event.data)
            
            logger.warning(
                f"Crawl job {crawl_data.job_id} failed: {crawl_data.error_message}"
            )
            
            # Log failure for monitoring and alerting
            if self.dociq_service:
                await self.dociq_service.handle_crawl_job_failure(
                    crawl_data.job_id,
                    crawl_data.error_message
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle crawl job failure: {e}")
            return False


class SystemMonitoringEventHandler(BaseEventHandler):
    """
    Event handler for system monitoring and health checks.
    
    Handles system-wide events for monitoring, alerting, and
    health check coordination.
    """
    
    def __init__(self, monitoring_service=None):
        """
        Initialize system monitoring event handler.
        
        Args:
            monitoring_service: Reference to the monitoring service instance
        """
        super().__init__("SystemMonitoring")
        self.monitoring_service = monitoring_service
    
    def get_supported_event_types(self) -> List[EventType]:
        """Get the list of event types this handler supports."""
        return [
            EventType.SYSTEM_ERROR,
            EventType.SYSTEM_WARNING,
            EventType.SYSTEM_HEALTH_CHECK,
            EventType.SYSTEM_INFO,
        ]
    
    async def _handle_specific_event(self, event: SystemEvent) -> bool:
        """Handle specific event types for system monitoring."""
        
        if event.event_type == EventType.SYSTEM_ERROR:
            return await self._handle_system_error(event)
        
        elif event.event_type == EventType.SYSTEM_WARNING:
            return await self._handle_system_warning(event)
        
        elif event.event_type == EventType.SYSTEM_HEALTH_CHECK:
            return await self._handle_health_check(event)
        
        elif event.event_type == EventType.SYSTEM_INFO:
            return await self._handle_system_info(event)
        
        return False
    
    async def _handle_system_error(self, event: SystemEvent) -> bool:
        """Handle system error events."""
        try:
            error_data = event.data
            component = error_data.get("component", "unknown")
            error_message = error_data.get("error_message", "No message")
            
            logger.error(
                f"System error in {component}: {error_message}"
            )
            
            # Send alerts if monitoring service is available
            if self.monitoring_service:
                await self.monitoring_service.send_error_alert(
                    component, error_message, event.correlation_id
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle system error event: {e}")
            return False
    
    async def _handle_system_warning(self, event: SystemEvent) -> bool:
        """Handle system warning events."""
        try:
            warning_data = event.data
            component = warning_data.get("component", "unknown")
            warning_message = warning_data.get("warning_message", "No message")
            
            logger.warning(
                f"System warning in {component}: {warning_message}"
            )
            
            # Log warning for monitoring
            if self.monitoring_service:
                await self.monitoring_service.log_warning(
                    component, warning_message, event.correlation_id
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle system warning event: {e}")
            return False
    
    async def _handle_health_check(self, event: SystemEvent) -> bool:
        """Handle health check events."""
        try:
            health_data = event.data
            component = health_data.get("component", "unknown")
            status = health_data.get("status", "unknown")
            
            logger.debug(f"Health check for {component}: {status}")
            
            # Update health status if monitoring service is available
            if self.monitoring_service:
                await self.monitoring_service.update_component_health(
                    component, status, health_data
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle health check event: {e}")
            return False
    
    async def _handle_system_info(self, event: SystemEvent) -> bool:
        """Handle system info events."""
        try:
            info_data = event.data
            component = info_data.get("component", "unknown")
            message = info_data.get("message", "No message")
            
            logger.info(f"System info from {component}: {message}")
            
            # Log info for monitoring
            if self.monitoring_service:
                await self.monitoring_service.log_info(
                    component, message, event.correlation_id
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to handle system info event: {e}")
            return False