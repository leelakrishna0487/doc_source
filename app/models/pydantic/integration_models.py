"""
Enhanced Configuration Models for DocIQ-Crawling Integration

This module provides enhanced configuration models that support the integration
between the AI-enabled crawling system and DocIQ™ financial document intelligence.
These models extend existing crawling and DocIQ configurations to enable
seamless integration workflows.
"""

from pydantic import BaseModel, Field, field_validator, model_validator
from typing import List, Optional, Dict, Any, Union
from enum import Enum
from datetime import datetime
import re
from urllib.parse import urlparse

# Import existing models to extend
from app.models.pydantic.crawl_models import (
    CrawlJobConfig as BaseCrawlJobConfig,
    CrawlStrategy,
    OutputFormat,
    ScheduleConfig,
    NotificationConfig,
    JobMetadata,
    ContentFilters
)
from app.models.pydantic.job_models import (
    JobType,
    JobStatus,
    JobPriority,
    JobConfiguration,
    JobResult
)
from app.models.pydantic.dociq_settings_models import (
    DocIQLLMConfig,
    DocIQProcessingConfig,
    DocIQValidationConfig,
    DocIQEmbeddingConfig
)


class DocumentSourceType(str, Enum):
    """Types of document sources for DocIQ processing"""
    CRAWL_JOB = "crawl_job"
    DIRECT_UPLOAD = "direct_upload"
    URL = "url"
    FILE_PATH = "file_path"


class DocIQWorkflowType(str, Enum):
    """Types of DocIQ workflows"""
    BATCH_EXTRACTION = "batch_extraction"
    REAL_TIME_EXTRACTION = "real_time_extraction"
    SCHEDULED_EXTRACTION = "scheduled_extraction"
    COMPARATIVE_ANALYSIS = "comparative_analysis"


class FinancialDocumentType(str, Enum):
    """Types of financial documents for filtering"""
    ANNUAL_REPORT = "annual_report"
    QUARTERLY_REPORT = "quarterly_report"
    EARNINGS_REPORT = "earnings_report"
    SEC_10K = "10-K"
    SEC_10Q = "10-Q"
    SEC_8K = "8-K"
    PROXY_STATEMENT = "proxy_statement"
    PROSPECTUS = "prospectus"
    FINANCIAL_STATEMENT = "financial_statement"
    BALANCE_SHEET = "balance_sheet"
    INCOME_STATEMENT = "income_statement"
    CASH_FLOW = "cash_flow"
    UNKNOWN = "unknown"


class ExtractionSchema(str, Enum):
    """Available extraction schemas for financial documents"""
    BALANCE_SHEET = "balance_sheet"
    INCOME_STATEMENT = "income_statement"
    CASH_FLOW_STATEMENT = "cash_flow"
    COMPREHENSIVE_FINANCIAL = "comprehensive_financial"
    EARNINGS_METRICS = "earnings_metrics"
    RATIOS_ANALYSIS = "ratios_analysis"
    GOVERNANCE_DATA = "governance_data"


class ExtractionConfig(BaseModel):
    """Configuration for document extraction processes"""
    
    # Extraction schemas to apply
    schemas: List[ExtractionSchema] = Field(
        default_factory=lambda: [ExtractionSchema.COMPREHENSIVE_FINANCIAL],
        description="Extraction schemas to apply to documents"
    )
    
    # Processing options
    enable_embeddings: bool = Field(
        default=True,
        description="Generate embeddings for extracted content"
    )
    enable_change_detection: bool = Field(
        default=True,
        description="Enable change detection for extracted data"
    )
    enable_qa: bool = Field(
        default=True,
        description="Enable Q&A capabilities for extracted content"
    )
    
    # Quality settings
    confidence_threshold: float = Field(
        default=0.8,
        ge=0.0,
        le=1.0,
        description="Minimum confidence threshold for extractions"
    )
    
    # Processing limits
    timeout_seconds: int = Field(
        default=300,
        gt=0,
        description="Timeout for extraction processes in seconds"
    )
    max_retries: int = Field(
        default=3,
        ge=0,
        le=5,
        description="Maximum retry attempts for failed extractions"
    )
    
    # Output options
    include_raw_text: bool = Field(
        default=True,
        description="Include raw text in extraction results"
    )
    include_metadata: bool = Field(
        default=True,
        description="Include document metadata in extraction results"
    )
    generate_summary: bool = Field(
        default=True,
        description="Generate summary of extracted content"
    )
    
    @classmethod
    def from_integration_config(cls, integration_config: "DocIQIntegrationConfig") -> "ExtractionConfig":
        """Create ExtractionConfig from DocIQIntegrationConfig"""
        return cls(
            schemas=integration_config.extraction_schemas,
            enable_embeddings=integration_config.enable_embeddings,
            enable_change_detection=integration_config.enable_change_detection,
            enable_qa=integration_config.enable_qa,
            confidence_threshold=integration_config.min_confidence_threshold,
            timeout_seconds=integration_config.extraction_timeout,
            max_retries=integration_config.max_retry_attempts if integration_config.retry_failed_extractions else 0,
            include_raw_text=integration_config.store_raw_content,
            generate_summary=integration_config.generate_summaries
        )


class DocumentFilters(BaseModel):
    """Document filtering configuration for DocIQ integration"""
    
    # Document type filtering
    document_types: List[FinancialDocumentType] = Field(
        default_factory=lambda: [
            FinancialDocumentType.ANNUAL_REPORT,
            FinancialDocumentType.QUARTERLY_REPORT,
            FinancialDocumentType.SEC_10K,
            FinancialDocumentType.SEC_10Q
        ],
        description="Types of financial documents to process"
    )
    
    # Content filtering
    min_confidence_threshold: float = Field(
        default=0.8,
        ge=0.0,
        le=1.0,
        description="Minimum confidence threshold for document classification"
    )
    
    # File filtering
    allowed_extensions: List[str] = Field(
        default=[".pdf", ".html", ".htm", ".doc", ".docx"],
        description="Allowed file extensions"
    )
    max_file_size_mb: float = Field(
        default=100.0,
        gt=0,
        le=500,
        description="Maximum file size in MB"
    )
    
    # Content patterns
    required_keywords: List[str] = Field(
        default_factory=lambda: [
            "financial", "statement", "balance sheet", "income", "cash flow",
            "earnings", "revenue", "assets", "liabilities", "equity"
        ],
        description="Keywords that must be present in documents"
    )
    exclude_keywords: List[str] = Field(
        default_factory=lambda: [
            "advertisement", "marketing", "social media", "blog"
        ],
        description="Keywords that exclude documents from processing"
    )
    
    # Date filtering
    min_document_date: Optional[datetime] = Field(
        default=None,
        description="Minimum document date for processing"
    )
    max_document_date: Optional[datetime] = Field(
        default=None,
        description="Maximum document date for processing"
    )
    
    @field_validator('allowed_extensions')
    @classmethod
    def validate_extensions(cls, v):
        """Validate file extensions format"""
        for ext in v:
            if not ext.startswith('.'):
                raise ValueError(f'File extension must start with dot: {ext}')
            if len(ext) < 2:
                raise ValueError(f'Invalid file extension: {ext}')
        return [ext.lower() for ext in v]
    
    @field_validator('required_keywords', 'exclude_keywords')
    @classmethod
    def validate_keywords(cls, v):
        """Validate keywords"""
        for keyword in v:
            if not keyword.strip():
                raise ValueError('Keywords cannot be empty')
            if len(keyword.strip()) > 100:
                raise ValueError(f'Keyword too long (max 100 chars): {keyword[:50]}...')
        return [k.strip().lower() for k in v]
    
    @model_validator(mode='after')
    def validate_date_range(self):
        """Validate date range consistency"""
        if (self.min_document_date and self.max_document_date and 
            self.min_document_date >= self.max_document_date):
            raise ValueError('min_document_date must be before max_document_date')
        return self


class DocumentSource(BaseModel):
    """Document source configuration for DocIQ workflows"""
    
    source_type: DocumentSourceType = Field(
        description="Type of document source"
    )
    source_id: str = Field(
        description="Source identifier (crawl_job_id, file_path, or URL)"
    )
    filters: Optional[DocumentFilters] = Field(
        default=None,
        description="Document filtering configuration"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata for the source"
    )
    
    @field_validator('source_id')
    @classmethod
    def validate_source_id(cls, v, info):
        """Validate source_id based on source_type"""
        if not v.strip():
            raise ValueError('source_id cannot be empty')
        
        # Get source_type from the model context
        source_type = info.data.get('source_type')
        
        if source_type == DocumentSourceType.URL:
            # Validate URL format
            try:
                parsed = urlparse(v)
                if not parsed.scheme or not parsed.netloc:
                    raise ValueError(f'Invalid URL format: {v}')
            except Exception:
                raise ValueError(f'Invalid URL format: {v}')
        
        elif source_type == DocumentSourceType.FILE_PATH:
            # Basic file path validation
            if not v.startswith('/') and not re.match(r'^[A-Za-z]:', v):
                raise ValueError(f'Invalid file path format: {v}')
        
        return v.strip()


class DocIQIntegrationConfig(BaseModel):
    """Configuration for DocIQ integration within crawling jobs"""
    
    enabled: bool = Field(
        default=True,
        description="Enable DocIQ integration for this crawl job"
    )
    
    # Processing options
    auto_process_financial_docs: bool = Field(
        default=True,
        description="Automatically process discovered financial documents"
    )
    
    # Extraction configuration
    extraction_schemas: List[ExtractionSchema] = Field(
        default_factory=lambda: [
            ExtractionSchema.BALANCE_SHEET,
            ExtractionSchema.INCOME_STATEMENT,
            ExtractionSchema.CASH_FLOW_STATEMENT
        ],
        description="Extraction schemas to apply to documents"
    )
    
    # Processing settings
    enable_embeddings: bool = Field(
        default=True,
        description="Generate embeddings for processed documents"
    )
    enable_change_detection: bool = Field(
        default=True,
        description="Enable change detection for processed documents"
    )
    enable_qa: bool = Field(
        default=True,
        description="Enable Q&A capabilities for processed documents"
    )
    
    # Document filtering
    document_type_filters: List[FinancialDocumentType] = Field(
        default_factory=lambda: [
            FinancialDocumentType.SEC_10K,
            FinancialDocumentType.SEC_10Q,
            FinancialDocumentType.ANNUAL_REPORT,
            FinancialDocumentType.QUARTERLY_REPORT
        ],
        description="Types of financial documents to process"
    )
    
    # Confidence and quality settings
    min_confidence_threshold: float = Field(
        default=0.8,
        ge=0.0,
        le=1.0,
        description="Minimum confidence threshold for document processing"
    )
    
    # Processing limits
    max_concurrent_extractions: int = Field(
        default=3,
        gt=0,
        le=10,
        description="Maximum concurrent extraction processes"
    )
    extraction_timeout: int = Field(
        default=1800,
        gt=0,
        description="Timeout for extraction processes in seconds"
    )
    
    # Retry configuration
    retry_failed_extractions: bool = Field(
        default=True,
        description="Retry failed extraction attempts"
    )
    max_retry_attempts: int = Field(
        default=3,
        ge=0,
        le=5,
        description="Maximum retry attempts for failed extractions"
    )
    
    # Output configuration
    store_raw_content: bool = Field(
        default=True,
        description="Store raw document content alongside extracted data"
    )
    generate_summaries: bool = Field(
        default=True,
        description="Generate document summaries"
    )
    
    @model_validator(mode='after')
    def validate_integration_config(self):
        """Validate integration configuration consistency"""
        if self.enabled:
            if not self.extraction_schemas:
                raise ValueError('At least one extraction schema must be specified when integration is enabled')
            
            if not self.document_type_filters:
                raise ValueError('At least one document type filter must be specified when integration is enabled')
            
            if self.max_concurrent_extractions > 10:
                raise ValueError('max_concurrent_extractions cannot exceed 10')
        
        return self


class CrawlJobConfig(BaseCrawlJobConfig):
    """Enhanced crawling job configuration with DocIQ integration support"""
    
    # DocIQ Integration (Optional)
    dociq_integration: Optional[DocIQIntegrationConfig] = Field(
        default=None,
        description="DocIQ integration configuration"
    )
    
    # Enhanced metadata for integration tracking
    integration_job_id: Optional[str] = Field(
        default=None,
        description="Integration job ID for tracking related DocIQ workflows"
    )
    
    @model_validator(mode='after')
    def validate_enhanced_config(self):
        """Validate enhanced configuration"""
        # Additional validation for DocIQ integration
        if self.dociq_integration and self.dociq_integration.enabled:
            # Ensure content filters are compatible with financial document processing
            if hasattr(self, 'content_filters') and self.content_filters:
                # Add financial document patterns if not present
                financial_patterns = [
                    "*.pdf", "*annual*report*", "*quarterly*report*",
                    "*10-k*", "*10-q*", "*earnings*", "*financial*"
                ]
                
                if hasattr(self.content_filters, 'include_patterns'):
                    existing_patterns = getattr(self.content_filters, 'include_patterns', [])
                    if not any(pattern in existing_patterns for pattern in financial_patterns):
                        # Log warning that financial patterns should be included
                        pass
        
        return self


class DocIQWorkflowConfig(BaseModel):
    """Enhanced DocIQ workflow configuration with multiple document source support"""
    
    # Basic workflow information
    workflow_name: str = Field(
        description="Name of the DocIQ workflow"
    )
    workflow_type: DocIQWorkflowType = Field(
        default=DocIQWorkflowType.BATCH_EXTRACTION,
        description="Type of DocIQ workflow"
    )
    
    # Document sources
    document_sources: List[DocumentSource] = Field(
        description="List of document sources to process"
    )
    
    # Processing configuration
    extraction_config: "ExtractionConfig" = Field(
        description="Extraction configuration for the workflow"
    )
    embedding_config: Optional[DocIQEmbeddingConfig] = Field(
        default=None,
        description="Embedding configuration for the workflow"
    )
    
    # Integration settings
    source_crawl_job_id: Optional[str] = Field(
        default=None,
        description="ID of the originating crawl job (if applicable)"
    )
    
    # Processing options
    parallel_processing: bool = Field(
        default=True,
        description="Enable parallel processing of documents"
    )
    max_concurrent_documents: int = Field(
        default=5,
        gt=0,
        le=20,
        description="Maximum documents to process concurrently"
    )
    
    # Quality and validation
    validation_config: Optional[DocIQValidationConfig] = Field(
        default=None,
        description="Validation configuration for extracted data"
    )
    
    # Output configuration
    output_format: OutputFormat = Field(
        default=OutputFormat.JSON,
        description="Output format for extracted data"
    )
    store_intermediate_results: bool = Field(
        default=True,
        description="Store intermediate processing results"
    )
    
    # Scheduling (for scheduled workflows)
    schedule_config: Optional[ScheduleConfig] = Field(
        default=None,
        description="Schedule configuration for automated workflows"
    )
    
    # Notifications
    notification_config: Optional[NotificationConfig] = Field(
        default=None,
        description="Notification configuration for workflow completion"
    )
    
    # Metadata
    created_by: Optional[str] = Field(
        default=None,
        description="User who created the workflow"
    )
    tags: List[str] = Field(
        default_factory=list,
        description="Tags for workflow categorization"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional workflow metadata"
    )
    
    @field_validator('workflow_name')
    @classmethod
    def validate_workflow_name(cls, v):
        """Validate workflow name"""
        if not v.strip():
            raise ValueError('Workflow name cannot be empty')
        if len(v.strip()) > 200:
            raise ValueError('Workflow name too long (max 200 characters)')
        return v.strip()
    
    @field_validator('document_sources')
    @classmethod
    def validate_document_sources(cls, v):
        """Validate document sources"""
        if not v:
            raise ValueError('At least one document source must be specified')
        if len(v) > 50:
            raise ValueError('Too many document sources (max 50)')
        return v
    
    @field_validator('tags')
    @classmethod
    def validate_tags(cls, v):
        """Validate tags"""
        for tag in v:
            if not tag.strip():
                raise ValueError('Tags cannot be empty')
            if len(tag.strip()) > 50:
                raise ValueError(f'Tag too long (max 50 chars): {tag}')
        return [tag.strip().lower() for tag in v]
    
    @model_validator(mode='after')
    def validate_workflow_config(self):
        """Validate workflow configuration consistency"""
        # Validate workflow type specific requirements
        if self.workflow_type == DocIQWorkflowType.SCHEDULED_EXTRACTION:
            if not self.schedule_config or not self.schedule_config.enabled:
                raise ValueError('Schedule configuration required for scheduled workflows')
        
        if self.workflow_type == DocIQWorkflowType.COMPARATIVE_ANALYSIS:
            if len(self.document_sources) < 2:
                raise ValueError('Comparative analysis requires at least 2 document sources')
        
        # Validate concurrent processing limits
        if self.max_concurrent_documents > len(self.document_sources):
            self.max_concurrent_documents = len(self.document_sources)
        
        return self
    
    @classmethod
    def from_crawl_job(
        cls,
        crawl_job_config: CrawlJobConfig,
        workflow_name: Optional[str] = None
    ) -> "DocIQWorkflowConfig":
        """Create DocIQ workflow config from crawl job config"""
        if not crawl_job_config.dociq_integration or not crawl_job_config.dociq_integration.enabled:
            raise ValueError('Crawl job must have DocIQ integration enabled')
        
        integration = crawl_job_config.dociq_integration
        
        # Create document source from crawl job
        document_source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id=crawl_job_config.job_name,  # Use job name as identifier
            filters=DocumentFilters(
                document_types=integration.document_type_filters,
                min_confidence_threshold=integration.min_confidence_threshold
            )
        )
        
        # Create extraction config
        extraction_config = ExtractionConfig(
            schemas=integration.extraction_schemas,
            enable_embeddings=integration.enable_embeddings,
            enable_change_detection=integration.enable_change_detection,
            enable_qa=integration.enable_qa
        )
        
        return cls(
            workflow_name=workflow_name or f"Auto-processing for {crawl_job_config.job_name}",
            workflow_type=DocIQWorkflowType.BATCH_EXTRACTION,
            document_sources=[document_source],
            extraction_config=extraction_config,
            source_crawl_job_id=crawl_job_config.job_name,
            parallel_processing=True,
            max_concurrent_documents=integration.max_concurrent_extractions,
            created_by=crawl_job_config.metadata.created_by if crawl_job_config.metadata else None,
            tags=crawl_job_config.metadata.tags if crawl_job_config.metadata else [],
            metadata={
                "auto_generated": True,
                "source_crawl_job": crawl_job_config.job_name,
                "integration_enabled": True
            }
        )


# Forward reference resolution
DocIQWorkflowConfig.model_rebuild()


class IntegrationJobConfig(BaseModel):
    """Configuration for integrated crawling and DocIQ processing jobs"""
    
    # Job identification
    job_id: str = Field(
        description="Unique identifier for the integration job"
    )
    job_name: str = Field(
        description="Human-readable name for the integration job"
    )
    
    # Component configurations
    crawl_config: CrawlJobConfig = Field(
        description="Crawling job configuration"
    )
    dociq_config: DocIQWorkflowConfig = Field(
        description="DocIQ workflow configuration"
    )
    
    # Integration settings
    auto_trigger_dociq: bool = Field(
        default=True,
        description="Automatically trigger DocIQ processing when crawling completes"
    )
    wait_for_crawl_completion: bool = Field(
        default=True,
        description="Wait for crawl job to complete before starting DocIQ processing"
    )
    
    # Error handling
    continue_on_crawl_errors: bool = Field(
        default=True,
        description="Continue with DocIQ processing even if some crawl operations fail"
    )
    continue_on_dociq_errors: bool = Field(
        default=True,
        description="Continue processing other documents if some DocIQ extractions fail"
    )
    
    # Resource management
    max_total_processing_time: int = Field(
        default=7200,  # 2 hours
        gt=0,
        description="Maximum total processing time in seconds"
    )
    
    # Metadata
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Job creation timestamp"
    )
    created_by: Optional[str] = Field(
        default=None,
        description="User who created the integration job"
    )
    
    @field_validator('job_id')
    @classmethod
    def validate_job_id(cls, v):
        """Validate job ID format"""
        if not v.strip():
            raise ValueError('Job ID cannot be empty')
        if not re.match(r'^[a-zA-Z0-9_-]+$', v):
            raise ValueError('Job ID can only contain letters, numbers, underscores, and hyphens')
        return v.strip()
    
    @field_validator('job_name')
    @classmethod
    def validate_job_name(cls, v):
        """Validate job name"""
        if not v.strip():
            raise ValueError('Job name cannot be empty')
        if len(v.strip()) > 200:
            raise ValueError('Job name too long (max 200 characters)')
        return v.strip()
    
    @model_validator(mode='after')
    def validate_integration_consistency(self):
        """Validate integration job consistency"""
        # Ensure crawl job has DocIQ integration enabled
        if not self.crawl_config.dociq_integration or not self.crawl_config.dociq_integration.enabled:
            raise ValueError('Crawl job must have DocIQ integration enabled for integration jobs')
        
        # Ensure DocIQ workflow references the crawl job
        if self.dociq_config.source_crawl_job_id != self.crawl_config.job_name:
            self.dociq_config.source_crawl_job_id = self.crawl_config.job_name
        
        return self


# Response models for API endpoints
class CrawlJobResponse(BaseModel):
    """Response model for crawl job creation"""
    job_id: str
    job_name: str
    status: str
    created_at: datetime
    estimated_completion_time: Optional[datetime] = None
    dociq_integration_enabled: Optional[bool] = Field(default=False, description="Whether DocIQ integration is enabled for this job")


class DocIQWorkflowResponse(BaseModel):
    """Response model for DocIQ workflow creation"""
    workflow_id: str
    workflow_name: str
    workflow_type: str  # Changed from DocIQWorkflowType to str for API compatibility
    status: str
    document_count: int
    created_at: datetime
    estimated_completion_time: Optional[datetime] = None


class IntegrationJobResponse(BaseModel):
    """Response model for integration job creation"""
    integration_job_id: str
    crawl_job_id: str
    dociq_workflow_id: str
    status: str
    created_at: datetime
    estimated_completion_time: Optional[datetime] = None


# Status models
class IntegrationJobStatus(BaseModel):
    """Status model for integration jobs"""
    integration_job_id: str
    overall_status: str
    crawl_job_status: str
    dociq_workflow_status: str
    progress_percentage: float
    documents_discovered: int
    documents_processed: int
    documents_failed: int
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None