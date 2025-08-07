"""
Job Management Models for DocIQ-Crawling Integration

This module contains Pydantic models for job management across both crawling
and DocIQ services, ensuring consistent data structures and enabling model reuse.
Consolidated from app/models/job.py to follow centralized Pydantic architecture.
"""

from pydantic import BaseModel, Field, field_validator, BeforeValidator
from typing import Dict, Any, List, Optional, Union, Annotated, TypeVar, Generic
from datetime import datetime, timezone, time
from enum import Enum
from bson import ObjectId
import uuid
from app.models.pydantic.crawl_models import CrawlType


def validate_object_id(v):
    """Validate ObjectId"""
    if isinstance(v, ObjectId):
        return v
    if isinstance(v, str):
        if ObjectId.is_valid(v):
            return ObjectId(v)
    raise ValueError("Invalid ObjectId")


PyObjectId = Annotated[ObjectId, BeforeValidator(validate_object_id)]


class JobType(str, Enum):
    """High-level job domains"""
    CRAWL_JOB = "crawl_job"
    EXTRACT_JOB = "extract_job"
    INTEGRATION_JOB = "integration_job"


class JobStatus(str, Enum):
    """Job execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"
    SCHEDULED = "scheduled"


class JobPriority(str, Enum):
    """Job priority levels"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class CrawlStrategy(str, Enum):
    """Crawling strategy enumeration"""
    BREADTH_FIRST = "breadth_first"
    DEPTH_FIRST = "depth_first"
    BEST_FIRST = "best_first"
    ADAPTIVE = "adaptive"


class OutputFormat(str, Enum):
    """Output format options"""
    JSON = "json"
    CSV = "csv"
    TABLE = "table"
    XML = "xml"


class FilterType(str, Enum):
    """Filter type enumeration"""
    URL_PATTERN = "url_pattern"
    DOMAIN = "domain"
    CONTENT_TYPE = "content_type"
    CONTENT_RELEVANCE = "content_relevance"
    SEO = "seo"





class ScheduleFrequency(str, Enum):
    """Schedule frequency options"""
    ONCE = "once"
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"


# Filter configurations from job.py
class URLPatternFilter(BaseModel):
    """URL pattern filtering configuration"""
    enabled: bool = True
    include_patterns: List[str] = []
    exclude_patterns: List[str] = []

    case_sensitive: bool = False


class DomainFilter(BaseModel):
    """Domain filtering configuration"""
    enabled: bool = True
    include_domains: List[str] = []
    exclude_domains: List[str] = []
    block_social_media: bool = False
    social_media_domains: List[str] = ["facebook.com", "twitter.com", "instagram.com", "linkedin.com"]
    block_advertising: bool = False
    advertising_domains: List[str] = ["doubleclick.net", "googlesyndication.com", "googleadservices.com"]


class ContentTypeFilter(BaseModel):
    """Content type filtering configuration"""
    enabled: bool = True
    allowed_types: List[str] = ["text/html", "application/pdf", "text/plain"]
    blocked_types: List[str] = ["image/", "video/", "audio/"]
    max_size_mb: int = 50


class ContentRelevanceFilter(BaseModel):
    """Content relevance filtering configuration"""
    enabled: bool = False
    query_text: Optional[str] = None
    keywords: List[str] = []
    priority_keywords: List[str] = []
    min_similarity_score: float = 0.5
    keyword_weight: float = 0.7
    use_semantic_search: bool = True


class SEOFilter(BaseModel):
    """SEO-based filtering configuration"""
    enabled: bool = False
    require_title: bool = True
    require_meta_description: bool = False
    min_title_length: int = 10
    max_title_length: int = 60
    min_description_length: int = 120
    max_description_length: int = 160


class FilterChainConfig(BaseModel):
    """Complete filter chain configuration"""
    url_pattern: Optional[URLPatternFilter] = None
    domain: Optional[DomainFilter] = None
    content_type: Optional[ContentTypeFilter] = None
    content_relevance: Optional[ContentRelevanceFilter] = None
    seo: Optional[SEOFilter] = None


class ExclusionConfig(BaseModel):
    """Content exclusion configuration"""
    enabled: bool = True
    min_word_count: int = 50
    max_word_count: Optional[int] = None
    excluded_tags: List[str] = ["script", "style", "nav", "footer", "aside"]
    excluded_classes: List[str] = ["advertisement", "sidebar", "navigation"]
    excluded_ids: List[str] = ["header", "footer", "nav"]
    exclude_external_links: bool = False
    exclude_social_links: bool = True
    social_link_patterns: List[str] = ["facebook.com", "twitter.com", "instagram.com"]
    exclude_external_images: bool = False
    exclude_large_images: bool = True
    max_image_size_mb: int = 5
    excluded_domains: List[str] = []
    excluded_subdomains: List[str] = []


class CrawlConfig(BaseModel):
    """Comprehensive crawling configuration"""
    max_depth: int = 3
    max_urls: int = 1000
    strategy: CrawlStrategy = CrawlStrategy.BREADTH_FIRST
    request_timeout: int = 30
    delay_between_requests: int = 1
    max_concurrent_requests: int = 5
    headers: Optional[Dict[str, str]] = None
    cookies: Optional[Dict[str, str]] = None
    proxy: Optional[str] = None
    follow_redirects: bool = True
    respect_robots_txt: bool = True
    extract_media: bool = False
    extract_links: bool = True
    extract_text: bool = True
    extract_metadata: bool = True
    output_format: OutputFormat = OutputFormat.JSON
    exclusion_config: Optional[ExclusionConfig] = None


class ScheduleConfig(BaseModel):
    """Schedule configuration for automated jobs"""
    enabled: bool = False
    frequency: ScheduleFrequency = ScheduleFrequency.ONCE
    start_time: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    timezone: str = "UTC"
    interval_minutes: Optional[int] = None
    days_of_week: Optional[List[int]] = None  # 0-6, Monday=0
    day_of_month: Optional[int] = None
    months: Optional[List[int]] = None  # 1-12
    max_retries: int = 3
    retry_delay_minutes: int = 5


class NotificationConfig(BaseModel):
    """Notification configuration for job completion/failure"""
    enabled: bool = False
    email_enabled: bool = False
    email_recipients: List[str] = []
    notify_on_success: bool = True
    notify_on_failure: bool = True
    notify_on_start: bool = False
    webhook_enabled: bool = False
    webhook_url: Optional[str] = None
    webhook_headers: Dict[str, str] = {}
    slack_enabled: bool = False
    slack_webhook_url: Optional[str] = None
    slack_channel: Optional[str] = None


class JobMetadata(BaseModel):
    """Job metadata and tracking information"""
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None
    last_modified: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    modified_by: Optional[str] = None
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    total_runs: int = 0
    successful_runs: int = 0
    failed_runs: int = 0
    average_duration_seconds: Optional[float] = None
    last_duration_seconds: Optional[float] = None
    total_urls_crawled: int = 0
    total_documents_extracted: int = 0
    average_memory_mb: Optional[float] = None
    peak_memory_mb: Optional[float] = None
    tags: List[str] = []
    category: Optional[str] = None


class JobProgress(BaseModel):
    """Job progress information"""
    job_id: str
    current_step: str
    total_steps: int = Field(ge=1)
    completed_steps: int = Field(ge=0)
    progress_percentage: float = Field(ge=0.0, le=1.0)
    estimated_completion_time: Optional[datetime] = None
    current_operation: Optional[str] = None
    
    @field_validator('completed_steps')
    @classmethod
    def validate_completed_steps(cls, v, info):
        """Ensure completed steps doesn't exceed total steps"""
        if 'total_steps' in info.data and v > info.data['total_steps']:
            raise ValueError('completed_steps cannot exceed total_steps')
        return v


# Job execution progress tracking
class ExecutionProgress(BaseModel):
    """Job execution progress tracking"""
    urls_discovered: int = 0
    urls_processed: int = 0
    urls_remaining: int = 0
    files_downloaded: int = 0
    errors: int = 0
    current_url: Optional[str] = None
    percentage: float = 0.0


class ExecutionResults(BaseModel):
    """Job execution results"""
    documents_extracted: int = 0
    files_downloaded: int = 0
    total_size_mb: float = 0.0
    processing_time_seconds: float = 0.0
    success_rate: float = 0.0
    error_summary: Dict[str, int] = {}


class Job(BaseModel):
    """Main Job model with comprehensive configuration"""
    id: Optional[str] = Field(default=None, alias="_id", description="MongoDB document ID")
    job_id: str = Field(..., description="Unique job identifier")
    job_name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    job_type: JobType = JobType.CRAWL_JOB
    crawl_type: Optional[CrawlType] = Field(default=None, description="Crawl strategy type (required for crawl_job)")
    status: JobStatus = JobStatus.PENDING
    priority: JobPriority = JobPriority.NORMAL
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    urls: List[str] = Field(..., min_items=1)
    schedule: Optional[ScheduleConfig] = None
    crawl_config: CrawlConfig = Field(default_factory=CrawlConfig)
    filter_chain: Optional[FilterChainConfig] = None
    notifications: Optional[NotificationConfig] = None
    metadata: JobMetadata = Field(default_factory=JobMetadata)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True


class JobExecution(BaseModel):
    """Job execution tracking"""
    id: Optional[str] = Field(default=None, alias="_id", description="MongoDB document ID")
    execution_id: str = Field(..., description="Unique execution identifier")
    job_id: str = Field(..., description="Associated job ID")
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: Optional[datetime] = None
    status: JobStatus = JobStatus.PENDING
    progress: ExecutionProgress = Field(default_factory=ExecutionProgress)
    results: Optional[ExecutionResults] = None
    error_message: Optional[str] = None
    logs: List[str] = []
    result_id: Optional[str] = Field(default=None, description="Linked crawl result ID")

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True


class BaseJobConfiguration(BaseModel):
    """Base job configuration with common fields"""
    job_name: str = Field(min_length=1, max_length=200)
    job_type: JobType
    priority: JobPriority = JobPriority.NORMAL
    description: Optional[str] = Field(default=None, max_length=1000)
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # Execution settings
    timeout_seconds: int = Field(default=3600, gt=0)
    retry_attempts: int = Field(default=3, ge=0, le=10)
    max_concurrent_operations: int = Field(default=5, gt=0, le=20)
    
    # Scheduling
    schedule_enabled: bool = False
    schedule_cron: Optional[str] = None
    
    @field_validator('tags')
    @classmethod
    def validate_tags(cls, v):
        """Validate tags format"""
        for tag in v:
            if not tag.strip():
                raise ValueError('Tags cannot be empty')
            if len(tag.strip()) > 50:
                raise ValueError(f'Tag too long (max 50 chars): {tag}')
        return [tag.strip().lower() for tag in v]


class CrawlmasterJobConfiguration(BaseJobConfiguration):
    """Configuration for crawlmaster domain jobs"""
    # Crawling-specific fields
    urls: List[str] = Field(..., min_items=1, description="URLs to crawl")
    crawl_type: 'CrawlType' = Field(..., description="Crawl strategy type (single_page, deep_crawl, adaptive)")
    crawl_config: CrawlConfig = Field(default_factory=CrawlConfig)
    filter_chain: Optional[FilterChainConfig] = None
    exclusion_config: Optional[ExclusionConfig] = None
    
    # Crawlmaster-specific execution settings
    max_depth: int = Field(default=3, ge=1, le=10)
    max_urls: int = Field(default=1000, ge=1, le=100000)
    respect_robots_txt: bool = True
    follow_redirects: bool = True
    
    @field_validator('urls')
    @classmethod
    def validate_urls(cls, v):
        """Validate URL format"""
        import re
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
        for url in v:
            if not url_pattern.match(url):
                raise ValueError(f'Invalid URL format: {url}')
        return v


class DocIQJobConfiguration(BaseJobConfiguration):
    """Configuration for DocIQ domain jobs"""
    # DocIQ-specific fields
    document_sources: List[str] = Field(..., min_items=1, description="Document sources (paths, URLs, or IDs)")
    extraction_type: str = Field(default="financial", description="Type of extraction to perform")
    processing_config: Dict[str, Any] = Field(default_factory=dict)
    
    # DocIQ-specific execution settings
    use_ai_extraction: bool = True
    confidence_threshold: float = Field(default=0.7, ge=0.0, le=1.0)
    enable_validation: bool = True
    output_format: str = Field(default="json", pattern="^(json|csv|xml)$")
    
    @field_validator('document_sources')
    @classmethod
    def validate_document_sources(cls, v):
        """Validate document sources"""
        for source in v:
            if not source.strip():
                raise ValueError('Document source cannot be empty')
        return [source.strip() for source in v]


class IntegrationJobConfiguration(BaseJobConfiguration):
    """Configuration for integration domain jobs"""
    # Integration-specific fields
    crawl_config: CrawlmasterJobConfiguration
    dociq_config: DocIQJobConfiguration
    workflow_steps: List[str] = Field(default_factory=lambda: ["crawl", "extract", "process"])
    
    # Integration-specific execution settings
    auto_start_dociq: bool = True
    wait_for_crawl_completion: bool = True
    parallel_processing: bool = False
    data_transfer_format: str = Field(default="json", pattern="^(json|csv|parquet)$")
    
    # Cross-domain coordination
    crawl_job_id: Optional[str] = None
    dociq_job_id: Optional[str] = None
    
    @field_validator('workflow_steps')
    @classmethod
    def validate_workflow_steps(cls, v):
        """Validate workflow steps"""
        valid_steps = {"crawl", "extract", "process", "validate", "export"}
        for step in v:
            if step not in valid_steps:
                raise ValueError(f'Invalid workflow step: {step}. Valid steps: {valid_steps}')
        return v


# Backward compatibility alias
JobConfiguration = BaseJobConfiguration


class BaseJobResult(BaseModel):
    """Base job execution result"""
    job_id: str
    status: JobStatus
    started_at: datetime
    completed_at: Optional[datetime] = None
    processing_time_seconds: Optional[float] = None
    
    # Results
    items_processed: int = Field(default=0, ge=0)
    items_successful: int = Field(default=0, ge=0)
    items_failed: int = Field(default=0, ge=0)
    
    # Output
    output_data: Dict[str, Any] = Field(default_factory=dict)
    output_files: List[str] = Field(default_factory=list)
    
    # Error information
    error_message: Optional[str] = None
    error_details: Dict[str, Any] = Field(default_factory=dict)
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage"""
        total = self.items_successful + self.items_failed
        if total == 0:
            return 0.0
        return (self.items_successful / total) * 100.0
    
    @property
    def is_successful(self) -> bool:
        """Check if job completed successfully"""
        return self.status == JobStatus.COMPLETED and self.items_failed == 0


class CrawlmasterJobResult(BaseJobResult):
    """Crawlmaster job execution result"""
    # Crawling-specific results
    urls_discovered: int = Field(default=0, ge=0)
    urls_crawled: int = Field(default=0, ge=0)
    urls_failed: int = Field(default=0, ge=0)
    pages_processed: int = Field(default=0, ge=0)
    files_downloaded: int = Field(default=0, ge=0)
    total_size_mb: float = Field(default=0.0, ge=0.0)
    
    # Crawling metrics
    average_response_time_ms: Optional[float] = Field(default=None, ge=0.0)
    robots_txt_respected: bool = True
    redirects_followed: int = Field(default=0, ge=0)
    
    # Domain analysis
    domains_crawled: List[str] = Field(default_factory=list)
    content_types_found: Dict[str, int] = Field(default_factory=dict)
    
    @property
    def crawl_success_rate(self) -> float:
        """Calculate crawling success rate"""
        total = self.urls_crawled + self.urls_failed
        if total == 0:
            return 0.0
        return (self.urls_crawled / total) * 100.0


class DocIQJobResult(BaseJobResult):
    """DocIQ job execution result"""
    # DocIQ-specific results
    documents_processed: int = Field(default=0, ge=0)
    documents_extracted: int = Field(default=0, ge=0)
    documents_failed: int = Field(default=0, ge=0)
    extraction_accuracy: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    
    # Extraction metrics
    financial_data_points: int = Field(default=0, ge=0)
    validation_errors: int = Field(default=0, ge=0)
    confidence_scores: List[float] = Field(default_factory=list)
    
    # Output details
    extracted_entities: Dict[str, int] = Field(default_factory=dict)
    document_types_processed: Dict[str, int] = Field(default_factory=dict)
    
    @property
    def extraction_success_rate(self) -> float:
        """Calculate extraction success rate"""
        total = self.documents_extracted + self.documents_failed
        if total == 0:
            return 0.0
        return (self.documents_extracted / total) * 100.0
    
    @property
    def average_confidence(self) -> float:
        """Calculate average confidence score"""
        if not self.confidence_scores:
            return 0.0
        return sum(self.confidence_scores) / len(self.confidence_scores)


class IntegrationJobResult(BaseJobResult):
    """Integration job execution result"""
    # Integration-specific results
    crawl_result: Optional[CrawlmasterJobResult] = None
    dociq_result: Optional[DocIQJobResult] = None
    
    # Integration metrics
    data_transfer_time_seconds: Optional[float] = Field(default=None, ge=0.0)
    documents_transferred: int = Field(default=0, ge=0)
    transfer_errors: int = Field(default=0, ge=0)
    
    # Workflow tracking
    completed_steps: List[str] = Field(default_factory=list)
    failed_steps: List[str] = Field(default_factory=list)
    current_step: Optional[str] = None
    
    @property
    def overall_success_rate(self) -> float:
        """Calculate overall integration success rate"""
        crawl_rate = self.crawl_result.success_rate if self.crawl_result else 0.0
        dociq_rate = self.dociq_result.extraction_success_rate if self.dociq_result else 0.0
        
        if self.crawl_result and self.dociq_result:
            return (crawl_rate + dociq_rate) / 2
        elif self.crawl_result:
            return crawl_rate
        elif self.dociq_result:
            return dociq_rate
        else:
            return 0.0
    
    @property
    def is_integration_successful(self) -> bool:
        """Check if integration completed successfully"""
        return (
            self.status == JobStatus.COMPLETED and
            len(self.failed_steps) == 0 and
            self.transfer_errors == 0
        )


# Backward compatibility alias
JobResult = BaseJobResult


# Request/Response models
class JobCreateRequest(BaseModel):
    """Request model for creating jobs"""
    job_name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    job_type: JobType = JobType.CRAWL_JOB
    crawl_type: Optional[CrawlType] = Field(default=None, description="Crawl strategy type (required for crawl_job)")
    priority: JobPriority = JobPriority.NORMAL
    urls: List[str] = Field(..., min_items=1)
    schedule: Optional[ScheduleConfig] = None
    crawl_config: CrawlConfig = Field(default_factory=CrawlConfig)
    filter_chain: Optional[FilterChainConfig] = None
    notifications: Optional[NotificationConfig] = None
    tags: List[str] = []
    category: Optional[str] = None


class JobUpdateRequest(BaseModel):
    """Request model for updating jobs"""
    job_name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    job_type: Optional[JobType] = None
    crawl_type: Optional[CrawlType] = Field(default=None, description="Crawl strategy type (required for crawl_job)")
    priority: Optional[JobPriority] = None
    urls: Optional[List[str]] = Field(None, min_items=1)
    schedule: Optional[ScheduleConfig] = None
    crawl_config: Optional[CrawlConfig] = None
    filter_chain: Optional[FilterChainConfig] = None
    notifications: Optional[NotificationConfig] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = None


class JobFilters(BaseModel):
    """Filters for job queries"""
    status: Optional[JobStatus] = None
    job_type: Optional[JobType] = None
    priority: Optional[JobPriority] = None
    search: Optional[str] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = None


class PaginationParams(BaseModel):
    """Pagination parameters"""
    page: int = Field(1, ge=1)
    limit: int = Field(10, ge=1, le=100)


T = TypeVar('T')

class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response"""
    items: List[T]
    total: int
    page: int
    limit: int
    pages: int
    has_next: bool
    has_prev: bool


# Configuration generation
class ConfigGenerationRequest(BaseModel):
    """Request for AI-powered configuration generation"""
    description: str = Field(..., min_length=10, max_length=1000)
    urls: List[str] = Field(..., min_items=1)
    requirements: Optional[List[str]] = None
    constraints: Optional[List[str]] = None


class GeneratedConfig(BaseModel):
    """Generated configuration response"""
    job_config: JobCreateRequest
    explanation: str
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    suggestions: List[str] = []


# Analytics models
class JobStats(BaseModel):
    """Job statistics"""
    total_jobs: int = 0
    active_jobs: int = 0
    completed_runs: int = 0
    failed_runs: int = 0
    documents_processed: int = 0
    average_run_time: float = 0.0
    success_rate: float = 0.0
    total_storage_mb: float = 0.0


class SystemAnalytics(BaseModel):
    """System analytics"""
    job_stats: JobStats
    performance_metrics: Dict[str, float] = {}
    error_rates: Dict[str, float] = {}
    trending_domains: List[Dict[str, Any]] = []


class JobSchedule(BaseModel):
    """Job scheduling configuration (for backward compatibility)"""
    enabled: bool = False
    cron_expression: Optional[str] = None
    timezone: str = "UTC"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    max_runs: Optional[int] = Field(default=None, gt=0)
    
    # Execution history
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    total_runs: int = Field(default=0, ge=0)
    successful_runs: int = Field(default=0, ge=0)
    failed_runs: int = Field(default=0, ge=0)


class JobDependency(BaseModel):
    """Job dependency configuration"""
    depends_on_job_id: str
    dependency_type: str = Field(default="completion")  # completion, success, failure
    wait_for_completion: bool = True
    timeout_seconds: Optional[int] = Field(default=None, gt=0)


class JobNotification(BaseModel):
    """Job notification configuration"""
    enabled: bool = False
    notify_on_start: bool = False
    notify_on_completion: bool = True
    notify_on_failure: bool = True
    
    # Notification channels
    email_recipients: List[str] = Field(default_factory=list)
    webhook_url: Optional[str] = None
    slack_channel: Optional[str] = None


class JobTemplate(BaseModel):
    """Job template for creating similar jobs"""
    template_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    template_name: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    job_type: JobType
    
    # Template configuration
    default_config: JobConfiguration
    configurable_fields: List[str] = Field(default_factory=list)
    
    # Metadata
    created_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    version: str = "1.0"
    tags: List[str] = Field(default_factory=list)


class JobQueue(BaseModel):
    """Job queue information"""
    queue_name: str
    priority_level: JobPriority
    max_concurrent_jobs: int = Field(gt=0)
    current_jobs: int = Field(ge=0)
    pending_jobs: int = Field(ge=0)
    
    # Queue statistics
    total_processed: int = Field(default=0, ge=0)
    total_successful: int = Field(default=0, ge=0)
    total_failed: int = Field(default=0, ge=0)
    average_processing_time: Optional[float] = Field(default=None, ge=0.0)


class JobResource(BaseModel):
    """Job resource requirements and usage"""
    job_id: str
    
    # Resource requirements
    required_memory_mb: Optional[int] = Field(default=None, gt=0)
    required_cpu_cores: Optional[float] = Field(default=None, gt=0.0)
    required_disk_gb: Optional[float] = Field(default=None, gt=0.0)
    
    # Actual resource usage
    peak_memory_mb: Optional[float] = Field(default=None, ge=0.0)
    average_cpu_percent: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    disk_usage_gb: Optional[float] = Field(default=None, ge=0.0)
    
    # Network usage
    network_bytes_sent: Optional[int] = Field(default=None, ge=0)
    network_bytes_received: Optional[int] = Field(default=None, ge=0)


# Factory functions for creating common job configurations

def create_crawl_job_config(
    job_name: str,
    urls: List[str],
    crawl_type: CrawlType = CrawlType.SINGLE_PAGE,
    crawl_config: Optional[CrawlConfig] = None,
    **kwargs
) -> CrawlmasterJobConfiguration:
    """Create configuration for a single-page or generic crawling job. Requires crawl_type."""
    return CrawlmasterJobConfiguration(
        job_name=job_name,
        job_type=JobType.CRAWL_JOB,
        urls=urls,
        crawl_type=crawl_type,
        crawl_config=crawl_config or CrawlConfig(),
        **kwargs
    )


def create_deep_crawl_job_config(
    job_name: str,
    urls: List[str],
    max_depth: int = 5,
    max_urls: int = 10000,
    crawl_type: CrawlType = CrawlType.DEEP_CRAWL,
    **kwargs
) -> CrawlmasterJobConfiguration:
    """Create configuration for a deep crawling job. Requires crawl_type."""
    crawl_config = CrawlConfig(
        max_depth=max_depth,
        max_urls=max_urls,
        strategy=CrawlStrategy.DEPTH_FIRST
    )
    return CrawlmasterJobConfiguration(
        job_name=job_name,
        job_type=JobType.CRAWL_JOB,
        urls=urls,
        crawl_type=crawl_type,
        crawl_config=crawl_config,
        max_depth=max_depth,
        max_urls=max_urls,
        **kwargs
    )


def create_dociq_job_config(
    job_name: str,
    document_sources: List[str],
    extraction_type: str = "financial",
    **kwargs
) -> DocIQJobConfiguration:
    """Create configuration for a DocIQ extraction job"""
    return DocIQJobConfiguration(
        job_name=job_name,
        job_type=JobType.EXTRACT_JOB,
        document_sources=document_sources,
        extraction_type=extraction_type,
        **kwargs
    )


def create_financial_extraction_job_config(
    job_name: str,
    document_sources: List[str],
    confidence_threshold: float = 0.8,
    **kwargs
) -> DocIQJobConfiguration:
    """Create configuration for a financial extraction job"""
    return DocIQJobConfiguration(
        job_name=job_name,
        job_type=JobType.EXTRACT_JOB,
        document_sources=document_sources,
        extraction_type="financial",
        confidence_threshold=confidence_threshold,
        enable_validation=True,
        **kwargs
    )


def create_integration_job_config(
    job_name: str,
    crawl_urls: List[str],
    extraction_type: str = "financial",
    **kwargs
) -> IntegrationJobConfiguration:
    """Create configuration for an integration job"""
    crawl_config = create_crawl_job_config(
        job_name=f"{job_name}_crawl",
        urls=crawl_urls
    )
    dociq_config = create_dociq_job_config(
        job_name=f"{job_name}_dociq",
        document_sources=[],  # Will be populated from crawl results
        extraction_type=extraction_type
    )
    
    return IntegrationJobConfiguration(
        job_name=job_name,
        job_type=JobType.INTEGRATION_JOB,
        crawl_config=crawl_config,
        dociq_config=dociq_config,
        **kwargs
    )


def create_crawl_to_dociq_job_config(
    job_name: str,
    crawl_urls: List[str],
    extraction_type: str = "financial",
    auto_start_dociq: bool = True,
    **kwargs
) -> IntegrationJobConfiguration:
    """Create configuration for a crawl-to-DocIQ integration job"""
    return create_integration_job_config(
        job_name=job_name,
        crawl_urls=crawl_urls,
        extraction_type=extraction_type,
        
        auto_start_dociq=auto_start_dociq,
        **kwargs
    )


# Export commonly used models
__all__ = [
    # Enums
    "JobType",
    "JobStatus", 
    "JobPriority",
    "CrawlStrategy",
    "OutputFormat",
    "FilterType",

    "ScheduleFrequency",
    
    # Filter configurations
    "URLPatternFilter",
    "DomainFilter",
    "ContentTypeFilter",
    "ContentRelevanceFilter",
    "SEOFilter",
    "FilterChainConfig",
    "ExclusionConfig",
    
    # Core configurations
    "CrawlConfig",
    "ScheduleConfig",
    "NotificationConfig",
    "JobMetadata",
    
    # Progress and execution
    "JobProgress",
    "ExecutionProgress",
    "ExecutionResults",
    
    # Main models
    "Job",
    "JobExecution",
    "BaseJobConfiguration",
    "CrawlmasterJobConfiguration", 
    "DocIQJobConfiguration",
    "IntegrationJobConfiguration",
    "JobConfiguration",  # Backward compatibility alias
    "BaseJobResult",
    "CrawlmasterJobResult",
    "DocIQJobResult", 
    "IntegrationJobResult",
    "JobResult",  # Backward compatibility alias
    "JobSchedule",
    "JobDependency",
    "JobNotification",
    "JobTemplate",
    "JobQueue",
    "JobResource",
    
    # Request/Response models
    "JobCreateRequest",
    "JobUpdateRequest",
    "JobFilters",
    "PaginationParams",
    "PaginatedResponse",
    
    # Configuration generation
    "ConfigGenerationRequest",
    "GeneratedConfig",
    
    # Analytics
    "JobStats",
    "SystemAnalytics",
    
    # Factory functions
    "create_crawl_job_config",
    "create_deep_crawl_job_config",
    "create_dociq_job_config",
    "create_financial_extraction_job_config",
    "create_integration_job_config",
    "create_crawl_to_dociq_job_config"
]