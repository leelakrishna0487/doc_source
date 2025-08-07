"""
API Response Models for DocIQ-Crawling Integration

This module contains Pydantic models used for API request/response serialization
across the DocIQ-Crawling integration system. These models ensure consistent
data structures and validation for all API endpoints.
"""

from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional, Generic, TypeVar
from datetime import datetime
from enum import Enum

T = TypeVar('T')


class JobStatus(str, Enum):
    """Job execution status enumeration"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class JobPriority(str, Enum):
    """Job priority levels"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class JobSummary(BaseModel):
    """Base job summary model for API responses"""
    job_id: str
    job_name: str
    job_type: str
    status: JobStatus
    priority: JobPriority
    created_at: datetime
    updated_at: datetime
    progress_percentage: float = Field(default=0.0, ge=0.0, le=1.0)
    items_processed: int = Field(default=0, ge=0)
    items_total: int = Field(default=0, ge=0)
    error_message: Optional[str] = None
    
    class Config:
        use_enum_values = True


class CrawlmasterJobSummary(JobSummary):
    """Crawlmaster job summary for API responses"""
    # Crawling-specific fields
    urls_discovered: int = Field(default=0, ge=0)
    urls_crawled: int = Field(default=0, ge=0)
    urls_failed: int = Field(default=0, ge=0)
    pages_processed: int = Field(default=0, ge=0)
    files_downloaded: int = Field(default=0, ge=0)
    total_size_mb: float = Field(default=0.0, ge=0.0)
    
    # Crawling metrics
    domains_crawled: List[str] = Field(default_factory=list)
    current_url: Optional[str] = None
    crawl_depth: int = Field(default=0, ge=0)
    
    @property
    def crawl_success_rate(self) -> float:
        """Calculate crawling success rate"""
        total = self.urls_crawled + self.urls_failed
        if total == 0:
            return 0.0
        return (self.urls_crawled / total) * 100.0


class DocIQJobSummary(JobSummary):
    """DocIQ job summary for API responses"""
    # DocIQ-specific fields
    documents_processed: int = Field(default=0, ge=0)
    documents_extracted: int = Field(default=0, ge=0)
    documents_failed: int = Field(default=0, ge=0)
    extraction_type: str = Field(default="financial")
    
    # DocIQ metrics
    financial_data_points: int = Field(default=0, ge=0)
    validation_errors: int = Field(default=0, ge=0)
    average_confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    current_document: Optional[str] = None
    
    @property
    def extraction_success_rate(self) -> float:
        """Calculate extraction success rate"""
        total = self.documents_extracted + self.documents_failed
        if total == 0:
            return 0.0
        return (self.documents_extracted / total) * 100.0


class IntegrationJobSummary(JobSummary):
    """Integration job summary for API responses"""
    # Integration-specific fields
    crawl_job_id: Optional[str] = None
    dociq_job_id: Optional[str] = None
    crawl_status: Optional[JobStatus] = None
    dociq_status: Optional[JobStatus] = None
    
    # Integration metrics
    documents_transferred: int = Field(default=0, ge=0)
    transfer_errors: int = Field(default=0, ge=0)
    completed_steps: List[str] = Field(default_factory=list)
    current_step: Optional[str] = None
    
    # Combined metrics from both jobs
    total_urls_crawled: int = Field(default=0, ge=0)
    total_documents_extracted: int = Field(default=0, ge=0)
    
    @property
    def overall_success_rate(self) -> float:
        """Calculate overall integration success rate"""
        if self.items_total == 0:
            return 0.0
        return (self.items_processed / self.items_total) * 100.0


class JobExecutionLog(BaseModel):
    """Job execution log entry"""
    log_id: str
    job_id: str
    timestamp: datetime
    level: str = Field(description="Log level: DEBUG, INFO, WARNING, ERROR")
    message: str
    context: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class JobMetrics(BaseModel):
    """Job performance metrics"""
    job_id: str
    processing_time_seconds: float = Field(ge=0.0)
    documents_processed: int = Field(ge=0)
    documents_failed: int = Field(ge=0)
    average_processing_time_per_document: float = Field(ge=0.0)
    memory_usage_mb: float = Field(ge=0.0)
    cpu_usage_percent: float = Field(ge=0.0, le=100.0)
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage"""
        total = self.documents_processed + self.documents_failed
        if total == 0:
            return 0.0
        return (self.documents_processed / total) * 100.0


class JobAuditTrail(BaseModel):
    """Job audit trail entry"""
    audit_id: str
    job_id: str
    timestamp: datetime
    action: str = Field(description="Action performed: created, started, paused, completed, etc.")
    user: Optional[str] = Field(default=None, description="User who performed the action")
    details: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class JobStatusResponse(BaseModel):
    """Unified job status response across all domains"""
    job_id: str
    job_type: str
    status: JobStatus
    progress_percentage: float = Field(ge=0.0, le=1.0)
    current_step: Optional[str] = None
    steps_completed: int = Field(default=0, ge=0)
    total_steps: int = Field(default=0, ge=0)
    started_at: Optional[datetime] = None
    estimated_completion: Optional[datetime] = None
    error_message: Optional[str] = None
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class CrawlmasterStatusResponse(JobStatusResponse):
    """Crawlmaster-specific status response"""
    urls_discovered: int = Field(default=0, ge=0)
    urls_processed: int = Field(default=0, ge=0)
    urls_failed: int = Field(default=0, ge=0)
    current_url: Optional[str] = None
    current_depth: int = Field(default=0, ge=0)
    files_downloaded: int = Field(default=0, ge=0)
    total_size_mb: float = Field(default=0.0, ge=0.0)


class DocIQStatusResponse(JobStatusResponse):
    """DocIQ-specific status response"""
    documents_processed: int = Field(default=0, ge=0)
    documents_failed: int = Field(default=0, ge=0)
    current_document: Optional[str] = None
    extraction_type: str = Field(default="financial")
    financial_data_points: int = Field(default=0, ge=0)
    validation_errors: int = Field(default=0, ge=0)
    average_confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)


class IntegrationStatusResponse(JobStatusResponse):
    """Integration-specific status response"""
    crawl_status: Optional[CrawlmasterStatusResponse] = None
    dociq_status: Optional[DocIQStatusResponse] = None
    crawl_job_id: Optional[str] = None
    dociq_job_id: Optional[str] = None
    documents_transferred: int = Field(default=0, ge=0)
    transfer_errors: int = Field(default=0, ge=0)
    completed_workflow_steps: List[str] = Field(default_factory=list)
    current_workflow_step: Optional[str] = None


class SystemHealthMetrics(BaseModel):
    """System health metrics"""
    overall_status: str = Field(description="Overall system status: healthy, degraded, unhealthy")
    timestamp: datetime
    active_jobs: int = Field(ge=0)
    queued_jobs: int = Field(ge=0)
    failed_jobs: int = Field(ge=0)
    system_load: float = Field(ge=0.0, le=1.0)
    memory_usage_percent: float = Field(ge=0.0, le=100.0)
    disk_usage_percent: float = Field(ge=0.0, le=100.0)
    database_status: str = Field(description="Database connection status")
    service_status: Dict[str, str] = Field(default_factory=dict)
    
    # Domain-specific health metrics
    crawlmaster_health: Dict[str, Any] = Field(default_factory=dict)
    dociq_health: Dict[str, Any] = Field(default_factory=dict)
    integration_health: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class DocumentMetadata(BaseModel):
    """Document metadata for API responses"""
    document_id: str
    filename: str
    file_path: Optional[str] = None
    file_size_bytes: int = Field(ge=0)
    content_type: Optional[str] = None
    document_type: Optional[str] = None
    confidence_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    source_url: Optional[str] = None
    source_type: str = Field(description="Source type: crawl_job, direct_upload, url, file_path")
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class SearchResult(BaseModel):
    """Individual search result"""
    
    # Document identification
    document_id: str
    document_type: str
    title: Optional[str] = None
    source_url: Optional[str] = None
    
    # Content
    content_snippet: Optional[str] = Field(default=None, max_length=500)
    extracted_data: Optional[Dict[str, Any]] = None
    
    # Metadata
    company: Optional[str] = None
    filing_date: Optional[datetime] = None
    document_date: Optional[datetime] = None
    
    # Scoring
    relevance_score: float = Field(ge=0.0, le=1.0)
    confidence_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    
    # Source information
    source_type: str
    crawl_job_id: Optional[str] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class SearchResults(BaseModel):
    """Search results response"""
    
    # Results
    results: List[SearchResult]
    
    # Metadata
    total_count: int = Field(ge=0)
    query: str
    search_type: str = Field(description="Type of search performed: semantic, metadata, hybrid")
    
    # Performance
    search_time_ms: float = Field(ge=0.0)
    
    # Aggregations
    document_type_counts: Dict[str, int] = Field(default_factory=dict)
    company_counts: Dict[str, int] = Field(default_factory=dict)
    
    # Pagination
    limit: int = Field(ge=1)
    offset: int = Field(ge=0)
    has_more: bool


class APIError(BaseModel):
    """Standard API error response"""
    error: str = Field(description="Error type or code")
    message: str = Field(description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional error details")
    correlation_id: Optional[str] = Field(default=None, description="Request correlation ID for debugging")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class CrawlmasterError(APIError):
    """Crawlmaster-specific error response"""
    failed_urls: List[str] = Field(default_factory=list)
    crawl_depth: Optional[int] = None
    robots_txt_violations: List[str] = Field(default_factory=list)
    timeout_urls: List[str] = Field(default_factory=list)


class DocIQError(APIError):
    """DocIQ-specific error response"""
    failed_documents: List[str] = Field(default_factory=list)
    extraction_errors: Dict[str, str] = Field(default_factory=dict)
    validation_failures: List[Dict[str, Any]] = Field(default_factory=list)
    confidence_threshold_failures: int = Field(default=0, ge=0)


class IntegrationError(APIError):
    """Integration-specific error response"""
    failed_workflow_steps: List[str] = Field(default_factory=list)
    crawl_errors: Optional[CrawlmasterError] = None
    dociq_errors: Optional[DocIQError] = None
    data_transfer_errors: List[str] = Field(default_factory=list)
    coordination_failures: List[str] = Field(default_factory=list)


class APIResponse(BaseModel):
    """Generic API response wrapper"""
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[APIError] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated API response"""
    items: List[T]
    total_count: int = Field(ge=0)
    page: int = Field(ge=1)
    limit: int = Field(ge=1)
    has_next: bool
    has_previous: bool
    
    @classmethod
    def create(
        cls,
        items: List[T],
        total_count: int,
        page: int,
        limit: int
    ) -> "PaginatedResponse[T]":
        """Create paginated response from items"""
        return cls(
            items=items,
            total_count=total_count,
            page=page,
            limit=limit,
            has_next=(page * limit) < total_count,
            has_previous=page > 1
        )


class WorkflowStatusResponse(BaseModel):
    """Integration workflow status response"""
    workflow_id: str
    workflow_name: str
    status: JobStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Workflow steps
    total_steps: int = Field(ge=1)
    completed_steps: int = Field(ge=0)
    current_step: Optional[str] = None
    failed_steps: List[str] = Field(default_factory=list)
    
    # Associated jobs
    crawl_job_id: Optional[str] = None
    dociq_job_id: Optional[str] = None
    
    # Progress metrics
    progress_percentage: float = Field(ge=0.0, le=1.0)
    estimated_completion: Optional[datetime] = None
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class CrossSystemMonitoringResponse(BaseModel):
    """Cross-system monitoring response"""
    timestamp: datetime
    overall_health: str = Field(description="Overall system health: healthy, degraded, unhealthy")
    
    # System-wide metrics
    total_active_jobs: int = Field(ge=0)
    total_queued_jobs: int = Field(ge=0)
    total_failed_jobs: int = Field(ge=0)
    
    # Domain-specific metrics
    crawlmaster_metrics: Dict[str, Any] = Field(default_factory=dict)
    dociq_metrics: Dict[str, Any] = Field(default_factory=dict)
    integration_metrics: Dict[str, Any] = Field(default_factory=dict)
    
    # Resource utilization
    system_resources: Dict[str, float] = Field(default_factory=dict)
    database_connections: Dict[str, int] = Field(default_factory=dict)
    
    # Alerts and warnings
    active_alerts: List[Dict[str, Any]] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str = Field(description="Service status: healthy, degraded, unhealthy")
    timestamp: datetime
    version: str
    uptime_seconds: float = Field(ge=0.0)
    checks: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# Validation helpers

def validate_job_id(job_id: str) -> str:
    """Validate job ID format"""
    if not job_id or not job_id.strip():
        raise ValueError("Job ID cannot be empty")
    
    # Basic UUID format validation
    import re
    uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
    if not re.match(uuid_pattern, job_id.lower()):
        raise ValueError("Job ID must be a valid UUID")
    
    return job_id.strip()


def validate_document_id(document_id: str) -> str:
    """Validate document ID format"""
    if not document_id or not document_id.strip():
        raise ValueError("Document ID cannot be empty")
    
    return document_id.strip()


# Export commonly used models
__all__ = [
    # Enums
    "JobStatus",
    "JobPriority",
    
    # Job summary models
    "JobSummary",
    "CrawlmasterJobSummary",
    "DocIQJobSummary", 
    "IntegrationJobSummary",
    
    # Status response models
    "JobStatusResponse",
    "CrawlmasterStatusResponse",
    "DocIQStatusResponse",
    "IntegrationStatusResponse",
    
    # Workflow and monitoring models
    "WorkflowStatusResponse",
    "CrossSystemMonitoringResponse",
    
    # Execution and audit models
    "JobExecutionLog",
    "JobMetrics",
    "JobAuditTrail",
    
    # System health models
    "SystemHealthMetrics",
    "HealthCheckResponse",
    
    # Document and search models
    "DocumentMetadata",
    "SearchResult",
    "SearchResults",
    
    # Error models
    "APIError",
    "CrawlmasterError",
    "DocIQError",
    "IntegrationError",
    
    # Response wrappers
    "APIResponse",
    "PaginatedResponse",
    
    # Validation helpers
    "validate_job_id",
    "validate_document_id"
]