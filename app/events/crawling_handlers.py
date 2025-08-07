"""
Event handlers for the Enhanced Crawling Service

This module provides event handlers that allow the crawling service
to respond to events from other services in the integrated system.
"""

import logging
from datetime import datetime, timezone
from typing import List, Dict, Any

from app.models.pydantic.event_models import (
    SystemEvent,
    EventHandler,
    EventType,
    DocIQProcessingCompletedEvent,
    ExtractionCompletedEvent,
    EmbeddingCompletedEvent,
    ErrorEvent
)
from app.utils.logger import get_logger

logger = get_logger(__name__)


class CrawlingServiceEventHandler(EventHandler):
    """
    Event handler for the crawling service.
    
    Handles events related to DocIQ processing completion,
    extraction results, and system notifications.
    """
    
    def __init__(self, crawling_service=None):
        """
        Initialize the crawling service event handler.
        
        Args:
            crawling_service: Reference to the crawling service
        """
        self.crawling_service = crawling_service
        self.logger = get_logger(self.__class__.__name__)
    
    async def handle_event(self, event: SystemEvent) -> bool:
        """
        Handle system events related to crawling operations.
        
        Args:
            event: The event to handle
            
        Returns:
            bool: True if event was handled successfully, False otherwise
        """
        try:
            if event.event_type == EventType.DOCIQ_PROCESSING_COMPLETED:
                return await self._handle_dociq_processing_completed(event)
            
            elif event.event_type == EventType.EXTRACTION_COMPLETED:
                return await self._handle_extraction_completed(event)
            
            elif event.event_type == EventType.EMBEDDING_COMPLETED:
                return await self._handle_embedding_completed(event)
            
            elif event.event_type == EventType.DOCIQ_PROCESSING_FAILED:
                return await self._handle_dociq_processing_failed(event)
            
            elif event.event_type == EventType.SYSTEM_ERROR:
                return await self._handle_system_error(event)
            
            else:
                self.logger.warning(f"Unhandled event type: {event.event_type}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error handling event {event.event_id}: {e}")
            return False
    
    def get_supported_event_types(self) -> List[EventType]:
        """
        Get the list of event types this handler supports.
        
        Returns:
            List[EventType]: List of supported event types
        """
        return [
            EventType.DOCIQ_PROCESSING_COMPLETED,
            EventType.DOCIQ_PROCESSING_FAILED,
            EventType.EXTRACTION_COMPLETED,
            EventType.EXTRACTION_FAILED,
            EventType.EMBEDDING_COMPLETED,
            EventType.EMBEDDING_FAILED,
            EventType.SYSTEM_ERROR,
            EventType.SYSTEM_WARNING
        ]
    
    async def _handle_dociq_processing_completed(self, event: SystemEvent) -> bool:
        """
        Handle DocIQ processing completion events.
        
        Args:
            event: DocIQ processing completed event
            
        Returns:
            bool: True if handled successfully
        """
        try:
            event_data = event.data
            crawl_job_id = event_data.get('crawl_job_id')
            workflow_id = event_data.get('workflow_id')
            documents_processed = event_data.get('documents_processed', 0)
            
            self.logger.info(
                f"DocIQ processing completed for crawl job {crawl_job_id}: "
                f"workflow {workflow_id}, {documents_processed} documents processed"
            )
            
            # Update crawl job status if crawling service is available
            if self.crawling_service and crawl_job_id:
                await self._update_crawl_job_dociq_status(
                    crawl_job_id,
                    "dociq_completed",
                    {
                        "workflow_id": workflow_id,
                        "documents_processed": documents_processed,
                        "completed_at": event.timestamp.isoformat()
                    }
                )
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error handling DocIQ processing completed event: {e}")
            return False
    
    async def _handle_extraction_completed(self, event: SystemEvent) -> bool:
        """
        Handle extraction completion events.
        
        Args:
            event: Extraction completed event
            
        Returns:
            bool: True if handled successfully
        """
        try:
            event_data = event.data
            document_id = event_data.get('document_id')
            extraction_type = event_data.get('extraction_type')
            confidence_score = event_data.get('confidence_score')
            
            self.logger.info(
                f"Extraction completed for document {document_id}: "
                f"type {extraction_type}, confidence {confidence_score}"
            )
            
            # Log extraction metrics for monitoring
            if self.crawling_service:
                await self._log_extraction_metrics(event_data)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error handling extraction completed event: {e}")
            return False
    
    async def _handle_embedding_completed(self, event: SystemEvent) -> bool:
        """
        Handle embedding completion events.
        
        Args:
            event: Embedding completed event
            
        Returns:
            bool: True if handled successfully
        """
        try:
            event_data = event.data
            document_id = event_data.get('document_id')
            collection_name = event_data.get('collection_name')
            chunk_count = event_data.get('chunk_count', 0)
            
            self.logger.info(
                f"Embedding completed for document {document_id}: "
                f"collection {collection_name}, {chunk_count} chunks"
            )
            
            # Log embedding metrics for monitoring
            if self.crawling_service:
                await self._log_embedding_metrics(event_data)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error handling embedding completed event: {e}")
            return False
    
    async def _handle_dociq_processing_failed(self, event: SystemEvent) -> bool:
        """
        Handle DocIQ processing failure events.
        
        Args:
            event: DocIQ processing failed event
            
        Returns:
            bool: True if handled successfully
        """
        try:
            event_data = event.data
            crawl_job_id = event_data.get('crawl_job_id')
            error_message = event_data.get('error_message')
            
            self.logger.error(
                f"DocIQ processing failed for crawl job {crawl_job_id}: {error_message}"
            )
            
            # Update crawl job status to reflect DocIQ failure
            if self.crawling_service and crawl_job_id:
                await self._update_crawl_job_dociq_status(
                    crawl_job_id,
                    "dociq_failed",
                    {
                        "error_message": error_message,
                        "failed_at": event.timestamp.isoformat()
                    }
                )
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error handling DocIQ processing failed event: {e}")
            return False
    
    async def _handle_system_error(self, event: SystemEvent) -> bool:
        """
        Handle system error events.
        
        Args:
            event: System error event
            
        Returns:
            bool: True if handled successfully
        """
        try:
            event_data = event.data
            component = event_data.get('component')
            error_message = event_data.get('error_message')
            
            self.logger.error(f"System error in {component}: {error_message}")
            
            # If error is related to crawling, take appropriate action
            if component == 'crawling_service' and self.crawling_service:
                await self._handle_crawling_service_error(event_data)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error handling system error event: {e}")
            return False
    
    async def _update_crawl_job_dociq_status(
        self,
        crawl_job_id: str,
        status: str,
        metadata: Dict[str, Any]
    ) -> None:
        """
        Update crawl job with DocIQ processing status.
        
        Args:
            crawl_job_id: ID of the crawl job
            status: DocIQ processing status
            metadata: Additional metadata
        """
        try:
            if not self.crawling_service:
                return
            
            # Get database connection
            from app.db.mongodb import get_database
            db = await get_database()
            collection = db.crawl_jobs
            
            # Update job with DocIQ status
            update_data = {
                "dociq_status": status,
                "dociq_metadata": metadata,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
            
            await collection.update_one(
                {"job_id": crawl_job_id},
                {"$set": update_data}
            )
            
            self.logger.debug(f"Updated crawl job {crawl_job_id} with DocIQ status: {status}")
            
        except Exception as e:
            self.logger.error(f"Failed to update crawl job DocIQ status: {e}")
    
    async def _log_extraction_metrics(self, event_data: Dict[str, Any]) -> None:
        """
        Log extraction metrics for monitoring.
        
        Args:
            event_data: Extraction event data
        """
        try:
            # Log metrics to monitoring system
            metrics = {
                "extraction_completed": 1,
                "extraction_type": event_data.get('extraction_type'),
                "confidence_score": event_data.get('confidence_score'),
                "processing_time": event_data.get('processing_time_seconds')
            }
            
            # In a real implementation, this would send metrics to a monitoring system
            self.logger.info(f"Extraction metrics: {metrics}")
            
        except Exception as e:
            self.logger.error(f"Failed to log extraction metrics: {e}")
    
    async def _log_embedding_metrics(self, event_data: Dict[str, Any]) -> None:
        """
        Log embedding metrics for monitoring.
        
        Args:
            event_data: Embedding event data
        """
        try:
            # Log metrics to monitoring system
            metrics = {
                "embedding_completed": 1,
                "collection_name": event_data.get('collection_name'),
                "chunk_count": event_data.get('chunk_count'),
                "processing_time": event_data.get('processing_time_seconds')
            }
            
            # In a real implementation, this would send metrics to a monitoring system
            self.logger.info(f"Embedding metrics: {metrics}")
            
        except Exception as e:
            self.logger.error(f"Failed to log embedding metrics: {e}")
    
    async def _handle_crawling_service_error(self, event_data: Dict[str, Any]) -> None:
        """
        Handle errors specific to the crawling service.
        
        Args:
            event_data: Error event data
        """
        try:
            error_type = event_data.get('error_type')
            job_id = event_data.get('job_id')
            
            if error_type == 'crawl_timeout' and job_id:
                # Handle crawl timeout
                self.logger.warning(f"Crawl job {job_id} timed out")
                
                # Could implement retry logic or notification here
                
            elif error_type == 'dociq_integration_failure' and job_id:
                # Handle DocIQ integration failure
                self.logger.warning(f"DocIQ integration failed for job {job_id}")
                
                # Could implement fallback processing here
            
        except Exception as e:
            self.logger.error(f"Failed to handle crawling service error: {e}")


class DocIQIntegrationEventHandler(EventHandler):
    """
    Specialized event handler for DocIQ integration events.
    
    This handler focuses specifically on events related to the
    integration between crawling and DocIQ services.
    """
    
    def __init__(self, crawling_service=None, dociq_service=None):
        """
        Initialize the DocIQ integration event handler.
        
        Args:
            crawling_service: Reference to the crawling service
            dociq_service: Reference to the DocIQ service
        """
        self.crawling_service = crawling_service
        self.dociq_service = dociq_service
        self.logger = get_logger(self.__class__.__name__)
    
    async def handle_event(self, event: SystemEvent) -> bool:
        """
        Handle integration-specific events.
        
        Args:
            event: The event to handle
            
        Returns:
            bool: True if event was handled successfully, False otherwise
        """
        try:
            if event.event_type == EventType.FINANCIAL_DOCUMENT_DISCOVERED:
                return await self._handle_financial_document_discovered(event)
            
            elif event.event_type == EventType.CRAWL_JOB_COMPLETED:
                return await self._handle_crawl_job_completed(event)
            
            else:
                return False
                
        except Exception as e:
            self.logger.error(f"Error handling integration event {event.event_id}: {e}")
            return False
    
    def get_supported_event_types(self) -> List[EventType]:
        """
        Get the list of event types this handler supports.
        
        Returns:
            List[EventType]: List of supported event types
        """
        return [
            EventType.FINANCIAL_DOCUMENT_DISCOVERED,
            EventType.CRAWL_JOB_COMPLETED
        ]
    
    async def _handle_financial_document_discovered(self, event: SystemEvent) -> bool:
        """
        Handle financial document discovered events.
        
        Args:
            event: Financial document discovered event
            
        Returns:
            bool: True if handled successfully
        """
        try:
            event_data = event.data
            document_type = event_data.get('document_type')
            confidence_score = event_data.get('confidence_score')
            source_url = event_data.get('source_url')
            
            self.logger.info(
                f"Financial document discovered: {document_type} "
                f"(confidence: {confidence_score}) from {source_url}"
            )
            
            # Could implement additional processing logic here
            # For example, prioritizing high-confidence documents
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error handling financial document discovered event: {e}")
            return False
    
    async def _handle_crawl_job_completed(self, event: SystemEvent) -> bool:
        """
        Handle crawl job completed events.
        
        Args:
            event: Crawl job completed event
            
        Returns:
            bool: True if handled successfully
        """
        try:
            event_data = event.data
            job_id = event_data.get('job_id')
            financial_documents_count = event_data.get('financial_documents_count', 0)
            
            self.logger.info(
                f"Crawl job {job_id} completed with {financial_documents_count} financial documents"
            )
            
            # Could implement post-processing logic here
            # For example, generating reports or notifications
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error handling crawl job completed event: {e}")
            return False