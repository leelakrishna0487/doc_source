"""
Configuration Models for System Settings and Generation

This module contains Pydantic models for system configuration, settings,
and AI-powered configuration generation across the DocIQ-Crawling system.
"""

from datetime import datetime, timezone
from typing import Optional, List, Dict, Any, Union
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class ConfigurationType(str, Enum):
    """Types of configuration that can be generated"""
    # Crawlmaster configurations
    CRAWL_JOB = "crawl_job"
    DEEP_CRAWL = "deep_crawl"
    SCHEDULED_CRAWL = "scheduled_crawl"
    CRAWLMASTER_EXECUTION = "crawlmaster_execution"
    
    # DocIQ configurations
    DOCIQ_WORKFLOW = "dociq_workflow"
    DOCIQ_EXTRACTION = "dociq_extraction"
    FINANCIAL_EXTRACTION = "financial_extraction"
    DOCIQ_PROCESSING = "dociq_processing"
    
    # Integration configurations
    INTEGRATION_JOB = "integration_job"
    CRAWL_TO_DOCIQ = "crawl_to_dociq"
    BATCH_INTEGRATION = "batch_integration"
    INTEGRATION_WORKFLOW = "integration_workflow"
    
    # System configurations
    SYSTEM_SETTINGS = "system_settings"
    FILTER_CHAIN = "filter_chain"


class ConfigurationComplexity(str, Enum):
    """Complexity levels for configuration generation"""
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    EXPERT = "expert"


class LLMProvider(str, Enum):
    """Supported LLM providers for configuration generation"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    LOCAL = "local"


class TaskType(str, Enum):
    """Supported task types"""
    FINANCIAL_REPORTS = "financial_reports"
    EXECUTIVE_CONTACTS = "executive_contacts"
    PRODUCT_INFORMATION = "product_information"
    NEWS_ARTICLES = "news_articles"
    JOB_POSTINGS = "job_postings"
    REAL_ESTATE = "real_estate"
    GENERAL_CONTENT = "general_content"


class CrawlStrategy(str, Enum):
    """Crawling strategies"""
    BREADTH_FIRST = "breadth_first"
    DEPTH_FIRST = "depth_first"
    BEST_FIRST = "best_first"
    FOCUSED = "focused"


class FieldType(str, Enum):
    """Field types for schema generation"""
    STRING = "string"
    NUMBER = "number"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"
    DATE = "date"
    URL = "url"
    EMAIL = "email"


class QualityLevel(str, Enum):
    """Quality assessment levels"""
    EXCELLENT = "Excellent"
    GOOD = "Good"
    FAIR = "Fair"
    NEEDS_IMPROVEMENT = "Needs Improvement"


class LLMConfigModel(BaseModel):
    """Configuration for LLM-based config generation"""
    
    # Provider settings
    provider: LLMProvider = LLMProvider.OPENAI
    model_name: str = Field(default="gpt-4", description="LLM model to use")
    api_key: Optional[str] = Field(default=None, description="API key for the provider")
    base_url: Optional[str] = Field(default=None, description="Custom base URL for API")
    
    # Generation parameters
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Creativity level")
    max_tokens: int = Field(default=2000, gt=0, le=8000, description="Maximum tokens to generate")
    top_p: float = Field(default=0.9, ge=0.0, le=1.0, description="Nucleus sampling parameter")
    frequency_penalty: float = Field(default=0.0, ge=-2.0, le=2.0, description="Frequency penalty")
    presence_penalty: float = Field(default=0.0, ge=-2.0, le=2.0, description="Presence penalty")
    
    # Timeout and retry settings
    timeout_seconds: int = Field(default=30, gt=0, description="Request timeout")
    max_retries: int = Field(default=3, ge=0, le=10, description="Maximum retry attempts")
    retry_delay_seconds: float = Field(default=1.0, ge=0.0, description="Delay between retries")
    
    # Validation settings
    validate_output: bool = Field(default=True, description="Validate generated configuration")
    strict_validation: bool = Field(default=False, description="Use strict validation rules")
    
    @field_validator('temperature')
    @classmethod
    def validate_temperature(cls, v):
        """Validate temperature parameter"""
        if v < 0.0 or v > 2.0:
            raise ValueError('Temperature must be between 0.0 and 2.0')
        return v


class FieldDefinition(BaseModel):
    """Definition of an output field"""
    name: str = Field(..., description="Field name in snake_case")
    field_type: FieldType = Field(..., description="Type of the field")
    description: str = Field(..., description="Description of what this field contains")
    required: bool = Field(False, description="Whether this field is required")
    examples: List[str] = Field(default_factory=list, description="Example values for this field")
    validation_pattern: Optional[str] = Field(None, description="Regex pattern for validation")
    
    @field_validator('name')
    @classmethod
    def validate_field_name(cls, v):
        import re
        if not re.match(r'^[a-z][a-z0-9_]*$', v):
            raise ValueError('Field name must be snake_case (lowercase with underscores)')
        return v


class ContentFilter(BaseModel):
    """Content filtering configuration"""
    url_include_patterns: List[str] = Field(default_factory=list)
    url_exclude_patterns: List[str] = Field(default_factory=list)
    content_types: List[str] = Field(default_factory=lambda: ["text/html"])
    keywords: List[str] = Field(default_factory=list)
    priority_keywords: List[str] = Field(default_factory=list)
    max_file_size_mb: float = Field(10.0, ge=0.1, le=100.0)
    
    @field_validator('content_types')
    @classmethod
    def validate_content_types(cls, v):
        valid_types = [
            'text/html', 'text/plain', 'application/pdf', 
            'application/json', 'application/xml', 'text/xml'
        ]
        for content_type in v:
            if content_type not in valid_types:
                raise ValueError(f'Invalid content type: {content_type}')
        return v


class ExtractionConfig(BaseModel):
    """Configuration for content extraction"""
    extract_text: bool = Field(True, description="Extract text content")
    extract_metadata: bool = Field(True, description="Extract page metadata")
    extract_links: bool = Field(True, description="Extract links from pages")
    output_format: str = Field("json", description="Output format for extracted data")
    
    @field_validator('output_format')
    @classmethod
    def validate_output_format(cls, v):
        if v not in ['json', 'csv', 'xml']:
            raise ValueError('Output format must be json, csv, or xml')
        return v


class CrawlConfiguration(BaseModel):
    """Complete crawling configuration"""
    url_patterns: List[str] = Field(..., description="URL patterns to match")
    depth: int = Field(2, ge=1, le=5, description="Maximum crawling depth")
    max_urls: int = Field(1000, ge=1, le=10000, description="Maximum URLs to crawl")
    crawl_strategy: CrawlStrategy = Field(CrawlStrategy.BEST_FIRST)
    content_filters: ContentFilter = Field(default_factory=ContentFilter)
    extraction_config: ExtractionConfig = Field(default_factory=ExtractionConfig)
    timeout_seconds: int = Field(3600, ge=60, le=7200, description="Total timeout in seconds")
    target_domains: List[str] = Field(default_factory=list)
    target_urls: Optional[List[str]] = Field(None, description="Specific starting URLs")


class TaskAnalysisResult(BaseModel):
    """Result from task analysis"""
    task_type: TaskType
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    keywords: List[str] = Field(default_factory=list)
    priority_keywords: List[str] = Field(default_factory=list)
    target_domains: List[str] = Field(default_factory=list)
    url_patterns: List[str] = Field(default_factory=list)
    content_types: List[str] = Field(default_factory=lambda: ["text/html"])
    crawl_strategy: CrawlStrategy = Field(CrawlStrategy.BEST_FIRST)
    crawl_depth: int = Field(2, ge=1, le=5)
    reasoning: str = Field(..., description="Explanation of the analysis")
    complexity_score: int = Field(0, ge=0, le=5)
    estimated_time_minutes: int = Field(10, ge=1)


class OutputSchema(BaseModel):
    """Output schema definition"""
    format: str = Field("json", description="Output format")
    fields: List[FieldDefinition] = Field(..., description="Field definitions")
    validation_results: List[Dict[str, Any]] = Field(default_factory=list)
    examples: Dict[str, List[str]] = Field(default_factory=dict)
    reasoning: str = Field(..., description="Explanation of schema design")
    
    @field_validator('format')
    @classmethod
    def validate_format(cls, v):
        if v not in ['json', 'csv', 'xml']:
            raise ValueError('Format must be json, csv, or xml')
        return v


class QualityAssessmentResult(BaseModel):
    """Quality assessment of the configuration"""
    quality_score: float = Field(..., ge=0.0, le=10.0)
    max_score: float = Field(10.0)
    quality_percentage: float = Field(..., ge=0.0, le=100.0)
    quality_level: QualityLevel
    issues: List[str] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    overall_assessment: str = Field(..., description="Overall assessment summary")
    
    @field_validator('quality_percentage')
    @classmethod
    def calculate_percentage(cls, v, values):
        if 'quality_score' in values and 'max_score' in values:
            return (values['quality_score'] / values['max_score']) * 100
        return v


class CompleteConfiguration(BaseModel):
    """Complete configuration with all components"""
    task_analysis: TaskAnalysisResult
    output_schema: OutputSchema
    crawl_config: CrawlConfiguration
    quality_assessment: QualityAssessmentResult
    user_instructions: str = Field(..., description="Instructions for the user")
    generated_at: datetime = Field(default_factory=datetime.now)
    version: str = Field("1.0", description="Configuration version")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ConfigGenerationRequest(BaseModel):
    """Request model for AI-powered configuration generation"""
    
    # Basic request information
    description: str = Field(
        ..., 
        min_length=10, 
        max_length=2000,
        description="Natural language description of desired configuration"
    )
    configuration_type: ConfigurationType = Field(
        description="Type of configuration to generate"
    )
    complexity_level: ConfigurationComplexity = Field(
        default=ConfigurationComplexity.MODERATE,
        description="Desired complexity level"
    )
    
    # Context information
    urls: Optional[List[str]] = Field(
        default=None,
        description="URLs to crawl (for crawl job configurations)"
    )
    document_types: Optional[List[str]] = Field(
        default=None,
        description="Expected document types to process"
    )
    target_data: Optional[List[str]] = Field(
        default=None,
        description="Specific data fields to extract"
    )
    
    # Requirements and constraints
    requirements: Optional[List[str]] = Field(
        default=None,
        description="Specific requirements for the configuration"
    )
    constraints: Optional[List[str]] = Field(
        default=None,
        description="Constraints or limitations to consider"
    )
    performance_requirements: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Performance requirements (speed, memory, etc.)"
    )
    
    # User preferences
    user_experience_level: str = Field(
        default="intermediate",
        description="User's experience level: beginner, intermediate, advanced, expert"
    )
    preferred_settings: Optional[Dict[str, Any]] = Field(
        default=None,
        description="User's preferred default settings"
    )
    
    # Generation settings
    llm_config: Optional[LLMConfigModel] = Field(
        default=None,
        description="LLM configuration for generation"
    )
    include_explanations: bool = Field(
        default=True,
        description="Include explanations for generated settings"
    )
    include_alternatives: bool = Field(
        default=False,
        description="Include alternative configuration options"
    )
    
    @field_validator('urls')
    @classmethod
    def validate_urls(cls, v):
        """Validate URL format"""
        if v is not None:
            import re
            url_pattern = re.compile(
                r'^https?://'  # http:// or https://
                r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+' # domain...
                r'(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|'  # host...
                r'localhost|'  # localhost...
                r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
                r'(?::\d+)?'  # optional port
                r'(?:/?|[/?]\S+)$', re.IGNORECASE)
            
            for url in v:
                if not url_pattern.match(url):
                    raise ValueError(f'Invalid URL format: {url}')
        return v


class ConfigGenerationResponse(BaseModel):
    """Response model for configuration generation"""
    
    # Generation metadata
    request_id: str = Field(description="Unique request identifier")
    generated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Generation timestamp"
    )
    generation_time_ms: float = Field(
        description="Time taken to generate configuration (milliseconds)"
    )
    
    # Generated configuration
    configuration: Dict[str, Any] = Field(
        description="Generated configuration object"
    )
    configuration_type: ConfigurationType = Field(
        description="Type of configuration generated"
    )
    
    # Quality metrics
    confidence_score: float = Field(
        ge=0.0, le=1.0,
        description="Confidence score for generated configuration"
    )
    complexity_score: float = Field(
        ge=0.0, le=1.0,
        description="Complexity score of generated configuration"
    )
    completeness_score: float = Field(
        ge=0.0, le=1.0,
        description="Completeness score of generated configuration"
    )
    
    # Explanations and suggestions
    explanation: str = Field(
        description="Explanation of the generated configuration"
    )
    key_decisions: List[str] = Field(
        default_factory=list,
        description="Key decisions made during generation"
    )
    suggestions: List[str] = Field(
        default_factory=list,
        description="Suggestions for optimization or improvement"
    )
    warnings: List[str] = Field(
        default_factory=list,
        description="Warnings about potential issues"
    )
    
    # Alternative configurations
    alternatives: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="Alternative configuration options"
    )
    
    # Validation results
    validation_passed: bool = Field(
        description="Whether the configuration passed validation"
    )
    validation_errors: List[str] = Field(
        default_factory=list,
        description="Validation errors if any"
    )
    validation_warnings: List[str] = Field(
        default_factory=list,
        description="Validation warnings if any"
    )


class ConfigGenerationError(BaseModel):
    """Error information for failed configuration generation"""
    error_type: str
    error_message: str
    error_details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ConfigGenerationStatus(BaseModel):
    """Status of configuration generation process"""
    status: str = Field(..., description="Current status")
    progress_percentage: float = Field(0.0, ge=0.0, le=100.0)
    current_step: str = Field("", description="Current processing step")
    estimated_completion_seconds: Optional[int] = Field(None)
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v):
        valid_statuses = ['pending', 'analyzing', 'generating_schema', 'assessing', 'complete', 'error']
        if v not in valid_statuses:
            raise ValueError(f'Status must be one of: {valid_statuses}')
        return v


# Domain-specific configuration models

class CrawlmasterConfiguration(BaseModel):
    """Configuration for crawlmaster module"""
    # Execution settings
    max_concurrent_jobs: int = Field(default=5, ge=1, le=20)
    default_timeout_seconds: int = Field(default=3600, ge=60, le=7200)
    default_retry_attempts: int = Field(default=3, ge=0, le=10)
    
    # Crawling defaults
    default_max_depth: int = Field(default=3, ge=1, le=10)
    default_max_urls: int = Field(default=1000, ge=1, le=100000)
    default_strategy: CrawlStrategy = CrawlStrategy.BEST_FIRST
    
    # Resource limits
    max_memory_mb: int = Field(default=2048, ge=512, le=8192)
    max_disk_usage_gb: float = Field(default=10.0, ge=1.0, le=100.0)
    
    # Network settings
    respect_robots_txt: bool = True
    follow_redirects: bool = True
    max_redirects: int = Field(default=5, ge=0, le=20)
    
    # Content filtering
    allowed_content_types: List[str] = Field(
        default_factory=lambda: ["text/html", "application/pdf", "text/plain"]
    )
    max_file_size_mb: float = Field(default=50.0, ge=0.1, le=500.0)
    


class DocIQConfiguration(BaseModel):
    """Configuration for DocIQ module"""
    # Processing settings
    max_concurrent_jobs: int = Field(default=3, ge=1, le=10)
    default_timeout_seconds: int = Field(default=1800, ge=300, le=7200)
    default_retry_attempts: int = Field(default=2, ge=0, le=5)
    
    # AI/ML settings
    default_confidence_threshold: float = Field(default=0.7, ge=0.0, le=1.0)
    use_ai_extraction: bool = True
    enable_validation: bool = True
    
    # Document processing
    supported_formats: List[str] = Field(
        default_factory=lambda: ["pdf", "docx", "txt", "html", "json"]
    )
    max_document_size_mb: float = Field(default=100.0, ge=1.0, le=1000.0)
    
    # Output settings
    default_output_format: str = Field(default="json", pattern="^(json|csv|xml)$")
    include_metadata: bool = True
    include_confidence_scores: bool = True
    
    # Financial extraction specific
    financial_extraction_enabled: bool = True
    financial_validation_rules: Dict[str, Any] = Field(default_factory=dict)
    
    @field_validator('supported_formats')
    @classmethod
    def validate_formats(cls, v):
        valid_formats = ["pdf", "docx", "txt", "html", "json", "xml", "csv"]
        for fmt in v:
            if fmt.lower() not in valid_formats:
                raise ValueError(f'Unsupported format: {fmt}')
        return [fmt.lower() for fmt in v]


class IntegrationConfiguration(BaseModel):
    """Configuration for integration module"""
    # Workflow settings
    max_concurrent_workflows: int = Field(default=2, ge=1, le=5)
    default_timeout_seconds: int = Field(default=7200, ge=1800, le=14400)
    auto_retry_failed_steps: bool = True
    max_retry_attempts: int = Field(default=2, ge=0, le=5)
    
    # Data transfer settings
    data_transfer_format: str = Field(default="json", pattern="^(json|csv|parquet)$")
    batch_size: int = Field(default=100, ge=1, le=1000)
    enable_compression: bool = True
    
    # Coordination settings
    wait_for_crawl_completion: bool = True
    auto_start_dociq: bool = True
    parallel_processing: bool = False
    
    # Monitoring settings
    enable_cross_system_monitoring: bool = True
    health_check_interval_seconds: int = Field(default=30, ge=10, le=300)
    alert_on_failures: bool = True
    
    # Resource management
    max_memory_mb: int = Field(default=4096, ge=1024, le=16384)
    max_storage_gb: float = Field(default=50.0, ge=10.0, le=500.0)
    
    @field_validator('data_transfer_format')
    @classmethod
    def validate_transfer_format(cls, v):
        if v not in ['json', 'csv', 'parquet']:
            raise ValueError('Transfer format must be json, csv, or parquet')
        return v


class SystemConfiguration(BaseModel):
    """Overall system configuration"""
    # Module configurations
    crawlmaster: CrawlmasterConfiguration = Field(default_factory=CrawlmasterConfiguration)
    dociq: DocIQConfiguration = Field(default_factory=DocIQConfiguration)
    integration: IntegrationConfiguration = Field(default_factory=IntegrationConfiguration)
    
    # Global settings
    environment: str = Field(default="production", pattern="^(development|staging|production)$")
    debug_mode: bool = False
    log_level: str = Field(default="INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")
    
    # Database settings
    database_pool_size: int = Field(default=10, ge=1, le=50)
    database_timeout_seconds: int = Field(default=30, ge=5, le=300)
    
    # API settings
    api_rate_limit_per_minute: int = Field(default=1000, ge=100, le=10000)
    api_timeout_seconds: int = Field(default=30, ge=5, le=300)
    enable_cors: bool = True
    
    # Security settings
    enable_authentication: bool = True
    session_timeout_minutes: int = Field(default=60, ge=15, le=480)
    max_login_attempts: int = Field(default=5, ge=3, le=10)
    
    @field_validator('environment')
    @classmethod
    def validate_environment(cls, v):
        if v not in ['development', 'staging', 'production']:
            raise ValueError('Environment must be development, staging, or production')
        return v


# Factory functions for common configurations

def create_llm_config(
    provider: LLMProvider = LLMProvider.OPENAI,
    model_name: str = "gpt-4",
    temperature: float = 0.7,
    **kwargs
) -> LLMConfigModel:
    """Create LLM configuration with common defaults"""
    return LLMConfigModel(
        provider=provider,
        model_name=model_name,
        temperature=temperature,
        **kwargs
    )


def create_config_generation_request(
    description: str,
    config_type: ConfigurationType,
    urls: Optional[List[str]] = None,
    **kwargs
) -> ConfigGenerationRequest:
    """Create configuration generation request"""
    return ConfigGenerationRequest(
        description=description,
        configuration_type=config_type,
        urls=urls,
        **kwargs
    )


def create_crawlmaster_config(
    max_concurrent_jobs: int = 5,
    default_max_depth: int = 3,
    **kwargs
) -> CrawlmasterConfiguration:
    """Create crawlmaster configuration with defaults"""
    return CrawlmasterConfiguration(
        max_concurrent_jobs=max_concurrent_jobs,
        default_max_depth=default_max_depth,
        **kwargs
    )


def create_dociq_config(
    max_concurrent_jobs: int = 3,
    default_confidence_threshold: float = 0.7,
    **kwargs
) -> DocIQConfiguration:
    """Create DocIQ configuration with defaults"""
    return DocIQConfiguration(
        max_concurrent_jobs=max_concurrent_jobs,
        default_confidence_threshold=default_confidence_threshold,
        **kwargs
    )


def create_integration_config(
    max_concurrent_workflows: int = 2,
    auto_start_dociq: bool = True,
    **kwargs
) -> IntegrationConfiguration:
    """Create integration configuration with defaults"""
    return IntegrationConfiguration(
        max_concurrent_workflows=max_concurrent_workflows,
        auto_start_dociq=auto_start_dociq,
        **kwargs
    )


def create_system_config(
    environment: str = "production",
    debug_mode: bool = False,
    **kwargs
) -> SystemConfiguration:
    """Create system configuration with defaults"""
    return SystemConfiguration(
        environment=environment,
        debug_mode=debug_mode,
        **kwargs
    )


# Export commonly used models
__all__ = [
    # Enums
    "ConfigurationType",
    "ConfigurationComplexity",
    "LLMProvider",
    "TaskType",
    "CrawlStrategy",
    "FieldType",
    "QualityLevel",
    
    # LLM and generation models
    "LLMConfigModel",
    "FieldDefinition",
    "ContentFilter",
    "ExtractionConfig",
    "CrawlConfiguration",
    "TaskAnalysisResult",
    "OutputSchema",
    "QualityAssessmentResult",
    "CompleteConfiguration",
    
    # Request/Response models
    "ConfigGenerationRequest",
    "ConfigGenerationResponse",
    "ConfigGenerationError",
    "ConfigGenerationStatus",
    
    # Domain-specific configuration models
    "CrawlmasterConfiguration",
    "DocIQConfiguration",
    "IntegrationConfiguration",
    "SystemConfiguration",
    
    # Factory functions
    "create_llm_config",
    "create_config_generation_request",
    "create_crawlmaster_config",
    "create_dociq_config",
    "create_integration_config",
    "create_system_config"
]