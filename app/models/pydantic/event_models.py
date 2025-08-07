"""
Event System Models for Service Coordination

This module contains Pydantic models for the event-driven communication system
that enables loose coupling between crawling and DocIQ services through
publish-subscribe patterns with proper error handling and event persistence.
"""

from datetime import datetime, timezone
from typing import Optional, List, Dict, Any, Union
from enum import Enum
from pydantic import BaseModel, Field, field_validator
from abc import ABC, abstractmethod
import uuid


class EventType(str, Enum):
    """Types of system events"""
    
    # Crawling events
    CRAWL_JOB_CREATED = "crawl_job_created"
    CRAWL_JOB_STARTED = "crawl_job_started"
    CRAWL_JOB_COMPLETED = "crawl_job_completed"
    CRAWL_JOB_FAILED = "crawl_job_failed"
    CRAWL_JOB_CANCELLED = "crawl_job_cancelled"
    
    # Document discovery events
    DOCUMENT_DISCOVERED = "document_discovered"
    FINANCIAL_DOCUMENT_DISCOVERED = "financial_document_discovered"
    DOCUMENT_PROCESSED = "document_processed"
    DOCUMENT_FAILED = "document_failed"
    
    # DocIQ processing events
    DOCIQ_JOB_CREATED = "dociq_job_created"
    DOCIQ_JOB_STARTED = "dociq_job_started"
    DOCIQ_JOB_COMPLETED = "dociq_job_completed"
    DOCIQ_JOB_FAILED = "dociq_job_failed"
    DOCIQ_PROCESSING_REQUESTED = "dociq_processing_requested"
    DOCIQ_PROCESSING_STARTED = "dociq_processing_started"
    DOCIQ_PROCESSING_COMPLETED = "dociq_processing_completed"
    DOCIQ_PROCESSING_FAILED = "dociq_processing_failed"
    
    # Integration events
    INTEGRATION_WORKFLOW_STARTED = "integration_workflow_started"
    INTEGRATION_WORKFLOW_COMPLETED = "integration_workflow_completed"
    INTEGRATION_WORKFLOW_FAILED = "integration_workflow_failed"
    
    # Extraction Events
    EXTRACTION_STARTED = "extraction_started"
    EXTRACTION_COMPLETED = "extraction_completed"
    EXTRACTION_FAILED = "extraction_failed"
    
    # Embedding Events
    EMBEDDING_STARTED = "embedding_started"
    EMBEDDING_COMPLETED = "embedding_completed"
    EMBEDDING_FAILED = "embedding_failed"
    
    # Change Detection Events
    CHANGE_DETECTION_STARTED = "change_detection_started"
    CHANGE_DETECTION_COMPLETED = "change_detection_completed"
    CHANGE_DETECTION_FAILED = "change_detection_failed"
    
    # System events
    SYSTEM_STARTUP = "system_startup"
    SYSTEM_SHUTDOWN = "system_shutdown"
    SYSTEM_ERROR = "system_error"
    SYSTEM_WARNING = "system_warning"
    SYSTEM_INFO = "system_info"
    
    # Health and monitoring events
    HEALTH_CHECK_PASSED = "health_check_passed"
    HEALTH_CHECK_FAILED = "health_check_failed"
    SYSTEM_HEALTH_CHECK = "system_health_check"
    PERFORMANCE_ALERT = "performance_alert"
    RESOURCE_THRESHOLD_EXCEEDED = "resource_threshold_exceeded"


class EventPriority(str, Enum):
    """Event priority levels"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class EventStatus(str, Enum):
    """Event processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"
    RETRYING = "retrying"
    DEAD_LETTER = "dead_letter"


class SystemEvent(BaseModel):
    """Base system event model for event-driven communication"""
    
    # Event identification
    event_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique event identifier"
    )
    event_type: EventType = Field(description="Type of event")
    event_version: str = Field(default="1.0", description="Event schema version")
    
    # Event metadata
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Event creation timestamp"
    )
    source_service: str = Field(description="Service that generated the event")
    source_component: Optional[str] = Field(
        default=None,
        description="Specific component within the service"
    )
    correlation_id: Optional[str] = Field(
        default=None,
        description="Correlation ID for tracking related events"
    )
    
    # Event properties
    priority: EventPriority = Field(
        default=EventPriority.NORMAL,
        description="Event priority level"
    )
    status: EventStatus = Field(
        default=EventStatus.PENDING,
        description="Event processing status"
    )
    
    # Event data
    data: Dict[str, Any] = Field(
        default_factory=dict,
        description="Event-specific data payload"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional event metadata"
    )
    
    # Processing information
    retry_count: int = Field(default=0, ge=0, description="Number of retry attempts")
    max_retries: int = Field(default=3, ge=0, description="Maximum retry attempts")
    next_retry_at: Optional[datetime] = Field(
        default=None,
        description="Next retry timestamp"
    )
    
    # Tracing and debugging
    trace_id: Optional[str] = Field(
        default=None,
        description="Distributed tracing ID"
    )
    span_id: Optional[str] = Field(
        default=None,
        description="Tracing span ID"
    )
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    @field_validator('data')
    @classmethod
    def validate_data(cls, v):
        """Ensure data is serializable"""
        # Basic check for common non-serializable types
        def check_serializable(obj):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    if not isinstance(key, str):
                        raise ValueError(f"Dictionary keys must be strings, got {type(key)}")
                    check_serializable(value)
            elif isinstance(obj, list):
                for item in obj:
                    check_serializable(item)
            elif not isinstance(obj, (str, int, float, bool, type(None))):
                # Allow datetime objects as they have custom encoder
                if not isinstance(obj, datetime):
                    raise ValueError(f"Non-serializable type in event data: {type(obj)}")
        
        check_serializable(v)
        return v


class EventHandler(ABC):
    """
    Abstract base class for event handlers.
    
    All event handlers must implement the handle_event method to process
    events of specific types.
    """
    
    @abstractmethod
    async def handle_event(self, event: SystemEvent) -> bool:
        """
        Handle a system event.
        
        Args:
            event: The event to handle
            
        Returns:
            bool: True if event was handled successfully, False otherwise
        """
        pass
    
    @abstractmethod
    def get_supported_event_types(self) -> List[EventType]:
        """
        Get the list of event types this handler supports.
        
        Returns:
            List[EventType]: List of supported event types
        """
        pass


class CrawlJobEventData(BaseModel):
    """Event data for crawl job events"""
    
    job_id: str = Field(description="Crawl job identifier")
    job_name: str = Field(description="Crawl job name")
    job_type: str = Field(description="Type of crawl job")
    status: str = Field(description="Current job status")
    
    # Job configuration summary
    urls: List[str] = Field(description="URLs being crawled")
    max_depth: int = Field(description="Maximum crawl depth")
    strategy: str = Field(description="Crawling strategy")
    
    # Progress information
    urls_discovered: int = Field(default=0, description="Number of URLs discovered")
    urls_processed: int = Field(default=0, description="Number of URLs processed")
    documents_extracted: int = Field(default=0, description="Number of documents extracted")
    

    # Timing information
    started_at: Optional[datetime] = Field(default=None, description="Job start time")
    completed_at: Optional[datetime] = Field(default=None, description="Job completion time")
    duration_seconds: Optional[float] = Field(default=None, description="Job duration")
    processing_time_seconds: Optional[float] = Field(default=None, description="Processing time")
    
    # Error information
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    error_details: Dict[str, Any] = Field(
        default_factory=dict,
        description="Detailed error information"
    )


class DocumentEventData(BaseModel):
    """Event data for document-related events"""
    
    document_id: str = Field(description="Document identifier")
    document_url: str = Field(description="Document URL")
    document_type: str = Field(description="Type of document")
    file_path: Optional[str] = Field(default=None, description="Local file path")
    source_url: str = Field(description="Source URL")
    
    # Document metadata
    title: Optional[str] = Field(default=None, description="Document title")
    content_type: Optional[str] = Field(default=None, description="MIME content type")
    file_size_bytes: Optional[int] = Field(default=None, description="File size in bytes")
    
    # Financial document specific
    is_financial_document: bool = Field(
        default=False,
        description="Whether this is a financial document"
    )
    financial_document_type: Optional[str] = Field(
        default=None,
        description="Type of financial document (10-K, 10-Q, etc.)"
    )
    confidence_score: Optional[float] = Field(
        default=None,
        ge=0.0, le=1.0,
        description="Confidence score for document classification"
    )
    
    # Company information
    company_name: Optional[str] = Field(default=None, description="Company name")
    filing_date: Optional[datetime] = Field(default=None, description="Filing date")
    
    # Source information
    source_job_id: str = Field(description="ID of the job that discovered this document")
    discovered_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="When the document was discovered"
    )
    
    # Processing information
    processing_requested: bool = Field(
        default=False,
        description="Whether DocIQ processing was requested"
    )
    processing_job_id: Optional[str] = Field(
        default=None,
        description="ID of the DocIQ processing job"
    )


class DocIQJobEventData(BaseModel):
    """Event data for DocIQ job events"""
    
    job_id: str = Field(description="DocIQ job identifier")
    job_type: str = Field(description="Type of DocIQ job")
    status: str = Field(description="Current job status")
    
    # Document information
    document_ids: List[str] = Field(
        default_factory=list,
        description="IDs of documents being processed"
    )
    document_count: int = Field(default=0, description="Number of documents")
    
    # Processing configuration
    extraction_schemas: List[str] = Field(
        default_factory=list,
        description="Extraction schemas being used"
    )
    enable_embeddings: bool = Field(
        default=False,
        description="Whether embeddings are enabled"
    )
    
    # Progress information
    documents_processed: int = Field(default=0, description="Documents processed")
    documents_successful: int = Field(default=0, description="Successfully processed")
    documents_failed: int = Field(default=0, description="Failed to process")
    
    # Integration information
    source_crawl_job_id: Optional[str] = Field(
        default=None,
        description="ID of the originating crawl job"
    )
    workflow_id: Optional[str] = Field(
        default=None,
        description="ID of the associated workflow"
    )
    
    # Timing information
    started_at: Optional[datetime] = Field(default=None, description="Job start time")
    completed_at: Optional[datetime] = Field(default=None, description="Job completion time")
    duration_seconds: Optional[float] = Field(default=None, description="Job duration")
    
    # Results summary
    extraction_results: Dict[str, Any] = Field(
        default_factory=dict,
        description="Summary of extraction results"
    )
    
    # Error information
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    error_details: Dict[str, Any] = Field(
        default_factory=dict,
        description="Detailed error information"
    )


class IntegrationWorkflowEventData(BaseModel):
    """Event data for integration workflow events"""
    
    workflow_id: str = Field(description="Workflow identifier")
    workflow_name: str = Field(description="Workflow name")
    workflow_type: str = Field(description="Type of workflow")
    status: str = Field(description="Current workflow status")
    
    # Component job information
    crawl_job_id: Optional[str] = Field(
        default=None,
        description="ID of the crawling job"
    )
    dociq_job_ids: List[str] = Field(
        default_factory=list,
        description="IDs of DocIQ processing jobs"
    )
    
    # Progress information
    total_steps: int = Field(description="Total workflow steps")
    completed_steps: int = Field(default=0, description="Completed steps")
    current_step: str = Field(description="Current workflow step")
    
    # Document flow
    documents_discovered: int = Field(default=0, description="Documents discovered")
    documents_processed: int = Field(default=0, description="Documents processed")
    financial_documents_extracted: int = Field(
        default=0,
        description="Financial documents extracted"
    )
    
    # Timing information
    started_at: Optional[datetime] = Field(default=None, description="Workflow start time")
    completed_at: Optional[datetime] = Field(default=None, description="Workflow completion time")
    duration_seconds: Optional[float] = Field(default=None, description="Workflow duration")
    
    # Configuration
    configuration: Dict[str, Any] = Field(
        default_factory=dict,
        description="Workflow configuration"
    )
    
    # Error information
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    failed_step: Optional[str] = Field(default=None, description="Step that failed")
    error_details: Dict[str, Any] = Field(
        default_factory=dict,
        description="Detailed error information"
    )


class ExtractionEventData(BaseModel):
    """Data payload for extraction events."""
    
    extraction_id: str
    document_id: str
    extraction_type: str
    status: str
    confidence_score: Optional[float] = Field(
        default=None,
        ge=0.0, le=1.0,
        description="Confidence score for extraction"
    )
    processing_time_seconds: Optional[float] = None
    error_message: Optional[str] = None


class EmbeddingEventData(BaseModel):
    """Data payload for embedding events."""
    
    embedding_id: str
    document_id: str
    collection_name: str
    chunk_count: int = 0
    processing_time_seconds: Optional[float] = None
    error_message: Optional[str] = None


class SystemEventData(BaseModel):
    """Event data for system-level events"""
    
    component: str = Field(description="System component")
    message: str = Field(description="Event message")
    level: str = Field(description="Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL")
    
    # System metrics
    cpu_usage_percent: Optional[float] = Field(
        default=None,
        ge=0.0, le=100.0,
        description="CPU usage percentage"
    )
    memory_usage_percent: Optional[float] = Field(
        default=None,
        ge=0.0, le=100.0,
        description="Memory usage percentage"
    )
    disk_usage_percent: Optional[float] = Field(
        default=None,
        ge=0.0, le=100.0,
        description="Disk usage percentage"
    )
    
    # Service status
    active_jobs: Optional[int] = Field(
        default=None,
        ge=0,
        description="Number of active jobs"
    )
    queued_jobs: Optional[int] = Field(
        default=None,
        ge=0,
        description="Number of queued jobs"
    )
    
    # Error information
    error_code: Optional[str] = Field(default=None, description="Error code")
    stack_trace: Optional[str] = Field(default=None, description="Stack trace")
    
    # Additional context
    context: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional context information"
    )


class HealthCheckEventData(BaseModel):
    """Data payload for health check events."""
    
    component: str
    status: str
    response_time_ms: Optional[float] = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class EventSubscription(BaseModel):
    """Event subscription configuration"""
    
    subscription_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique subscription identifier"
    )
    subscriber_id: str = Field(description="Subscriber identifier")
    event_types: List[EventType] = Field(description="Event types to subscribe to")
    
    # Filtering
    event_filters: Dict[str, Any] = Field(
        default_factory=dict,
        description="Filters to apply to events"
    )
    
    # Delivery configuration
    delivery_mode: str = Field(
        default="async",
        description="Delivery mode: async, sync, batch"
    )
    batch_size: int = Field(
        default=1,
        gt=0,
        description="Batch size for batch delivery"
    )
    max_delivery_attempts: int = Field(
        default=3,
        gt=0,
        description="Maximum delivery attempts"
    )
    
    # Subscription metadata
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    active: bool = Field(default=True, description="Whether subscription is active")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# Specific Event Types (for backward compatibility)

class CrawlJobCompletedEvent(SystemEvent):
    """Event published when a crawl job completes successfully."""
    
    event_type: EventType = Field(default=EventType.CRAWL_JOB_COMPLETED)
    
    def __init__(self, **data):
        super().__init__(**data)
        self.event_type = EventType.CRAWL_JOB_COMPLETED


class FinancialDocumentDiscoveredEvent(SystemEvent):
    """Event published when a financial document is discovered during crawling."""
    
    event_type: EventType = Field(default=EventType.FINANCIAL_DOCUMENT_DISCOVERED)
    
    def __init__(self, **data):
        super().__init__(**data)
        self.event_type = EventType.FINANCIAL_DOCUMENT_DISCOVERED


class DocIQProcessingRequestedEvent(SystemEvent):
    """Event published when DocIQ processing is requested."""
    
    event_type: EventType = Field(default=EventType.DOCIQ_PROCESSING_REQUESTED)
    
    def __init__(self, **data):
        super().__init__(**data)
        self.event_type = EventType.DOCIQ_PROCESSING_REQUESTED


class DocIQProcessingCompletedEvent(SystemEvent):
    """Event published when DocIQ processing completes successfully."""
    
    event_type: EventType = Field(default=EventType.DOCIQ_PROCESSING_COMPLETED)
    
    def __init__(self, **data):
        super().__init__(**data)
        self.event_type = EventType.DOCIQ_PROCESSING_COMPLETED


class ExtractionCompletedEvent(SystemEvent):
    """Event published when document extraction completes."""
    
    event_type: EventType = Field(default=EventType.EXTRACTION_COMPLETED)
    
    def __init__(self, **data):
        super().__init__(**data)
        self.event_type = EventType.EXTRACTION_COMPLETED


class EmbeddingCompletedEvent(SystemEvent):
    """Event published when document embedding generation completes."""
    
    event_type: EventType = Field(default=EventType.EMBEDDING_COMPLETED)
    
    def __init__(self, **data):
        super().__init__(**data)
        self.event_type = EventType.EMBEDDING_COMPLETED


class ChangeDetectionCompletedEvent(SystemEvent):
    """Event published when change detection analysis completes."""
    
    event_type: EventType = Field(default=EventType.CHANGE_DETECTION_COMPLETED)
    
    def __init__(self, **data):
        super().__init__(**data)
        self.event_type = EventType.CHANGE_DETECTION_COMPLETED


class SystemHealthEvent(SystemEvent):
    """Event published for system health monitoring."""
    
    event_type: EventType = Field(default=EventType.SYSTEM_HEALTH_CHECK)
    
    def __init__(self, **data):
        super().__init__(**data)
        self.event_type = EventType.SYSTEM_HEALTH_CHECK


class ErrorEvent(SystemEvent):
    """Event published when system errors occur."""
    
    event_type: EventType = Field(default=EventType.SYSTEM_ERROR)
    priority: EventPriority = Field(default=EventPriority.HIGH)
    
    def __init__(self, **data):
        super().__init__(**data)
        self.event_type = EventType.SYSTEM_ERROR
        if "priority" not in data:
            self.priority = EventPriority.HIGH


# Factory functions for creating common events

def create_crawl_job_event(
    event_type: EventType,
    job_data: CrawlJobEventData,
    source_service: str = "crawling_service",
    **kwargs
) -> SystemEvent:
    """Create a crawl job event"""
    return SystemEvent(
        event_type=event_type,
        source_service=source_service,
        data=job_data.dict(),
        **kwargs
    )


def create_document_event(
    event_type: EventType,
    document_data: DocumentEventData,
    source_service: str = "crawling_service",
    **kwargs
) -> SystemEvent:
    """Create a document event"""
    return SystemEvent(
        event_type=event_type,
        source_service=source_service,
        data=document_data.dict(),
        **kwargs
    )


def create_dociq_job_event(
    event_type: EventType,
    job_data: DocIQJobEventData,
    source_service: str = "dociq_service",
    **kwargs
) -> SystemEvent:
    """Create a DocIQ job event"""
    return SystemEvent(
        event_type=event_type,
        source_service=source_service,
        data=job_data.dict(),
        **kwargs
    )


def create_integration_workflow_event(
    event_type: EventType,
    workflow_data: IntegrationWorkflowEventData,
    source_service: str = "integration_service",
    **kwargs
) -> SystemEvent:
    """Create an integration workflow event"""
    return SystemEvent(
        event_type=event_type,
        source_service=source_service,
        data=workflow_data.dict(),
        **kwargs
    )


def create_system_event(
    event_type: EventType,
    system_data: SystemEventData,
    source_service: str,
    **kwargs
) -> SystemEvent:
    """Create a system event"""
    return SystemEvent(
        event_type=event_type,
        source_service=source_service,
        data=system_data.dict(),
        **kwargs
    )


# Export commonly used models
__all__ = [
    "EventType",
    "EventPriority",
    "EventStatus",
    "SystemEvent",
    "EventHandler",
    "CrawlJobEventData",
    "DocumentEventData",
    "DocIQJobEventData",
    "IntegrationWorkflowEventData",
    "ExtractionEventData",
    "EmbeddingEventData",
    "SystemEventData",
    "HealthCheckEventData",
    "EventSubscription",
    "CrawlJobCompletedEvent",
    "FinancialDocumentDiscoveredEvent",
    "DocIQProcessingRequestedEvent",
    "DocIQProcessingCompletedEvent",
    "ExtractionCompletedEvent",
    "EmbeddingCompletedEvent",
    "ChangeDetectionCompletedEvent",
    "SystemHealthEvent",
    "ErrorEvent",
    "create_crawl_job_event",
    "create_document_event",
    "create_dociq_job_event",
    "create_integration_workflow_event",
    "create_system_event"
]