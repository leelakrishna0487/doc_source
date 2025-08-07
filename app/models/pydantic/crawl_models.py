# Crawling configuration Pydantic models
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import List, Optional, Dict, Any, Union
from enum import Enum
from urllib.parse import urlparse
import re
from datetime import datetime, time
from datetime import datetime, time
from datetime import datetime, time
from typing import Union

class CrawlType(str, Enum):
    """CrawlMaster crawl strategy type"""
    SINGLE_PAGE = "single_page"
    DEEP_CRAWL = "deep_crawl"
    ADAPTIVE = "adaptive"

class CrawlStrategy(str, Enum):
    """Crawling strategy enumeration"""
    BREADTH_FIRST = "breadth_first"
    DEPTH_FIRST = "depth_first"
    BEST_FIRST = "best_first"
    ADAPTIVE = "adaptive"

class OutputFormat(str, Enum):
    """Output format enumeration"""
    JSON = "json"
    CSV = "csv"
    TABLE = "table"

class FilterType(str, Enum):
    """Filter types for Crawl4AI FilterChain"""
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

class JobStatus(str, Enum):
    """Job execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    SCHEDULED = "scheduled"

class JobPriority(str, Enum):
    """Job priority levels"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class URLPatternFilter(BaseModel):
    """URL pattern filtering configuration for Crawl4AI FilterChain"""
    enabled: bool = Field(default=True, description="Enable URL pattern filtering")
    include_patterns: List[str] = Field(
        default_factory=list,
        description="URL patterns to include (wildcard or regex)"
    )
    exclude_patterns: List[str] = Field(
        default_factory=list,
        description="URL patterns to exclude (wildcard or regex)"
    )

    case_sensitive: bool = Field(
        default=False,
        description="Whether pattern matching is case sensitive"
    )
    
    @field_validator('include_patterns', 'exclude_patterns')
    @classmethod
    def validate_patterns(cls, v):
        """Validate URL patterns"""
        for pattern in v:
            if not pattern.strip():
                raise ValueError('Pattern cannot be empty')
            # Basic validation for regex patterns
            if '(?P<' in pattern:  # Named groups
                try:
                    re.compile(pattern)
                except re.error as e:
                    raise ValueError(f'Invalid regex pattern "{pattern}": {str(e)}')
        return v

class DomainFilter(BaseModel):
    """Domain filtering configuration for Crawl4AI FilterChain"""
    enabled: bool = Field(default=True, description="Enable domain filtering")
    include_domains: List[str] = Field(
        default_factory=list,
        description="Domains to include (empty = allow all)"
    )
    exclude_domains: List[str] = Field(
        default_factory=list,
        description="Domains to exclude"
    )
    block_social_media: bool = Field(
        default=True,
        description="Block common social media domains"
    )
    social_media_domains: List[str] = Field(
        default=[
            "facebook.com", "twitter.com", "instagram.com", "linkedin.com",
            "youtube.com", "tiktok.com", "snapchat.com", "pinterest.com",
            "reddit.com", "tumblr.com", "discord.com", "telegram.org"
        ],
        description="List of social media domains to block"
    )
    block_advertising: bool = Field(
        default=True,
        description="Block advertising and tracking domains"
    )
    advertising_domains: List[str] = Field(
        default=[
            "googleadservices.com", "googlesyndication.com", "doubleclick.net",
            "amazon-adsystem.com", "adsystem.amazon.com", "facebook.com/tr",
            "google-analytics.com", "googletagmanager.com"
        ],
        description="List of advertising domains to block"
    )
    
    @field_validator('include_domains', 'exclude_domains', 'social_media_domains', 'advertising_domains')
    @classmethod
    def validate_domains(cls, v):
        """Validate domain formats"""
        for domain in v:
            if not domain.strip():
                raise ValueError('Domain cannot be empty')
            # Basic domain validation
            domain_clean = domain.strip().lower()
            if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain_clean):
                # Allow paths for specific blocking (e.g., facebook.com/tr)
                if '/' not in domain_clean:
                    raise ValueError(f'Invalid domain format: {domain}')
        return [d.strip().lower() for d in v]

class ContentTypeFilter(BaseModel):
    """Content type filtering configuration for Crawl4AI FilterChain"""
    enabled: bool = Field(default=True, description="Enable content type filtering")
    allowed_types: List[str] = Field(
        default=[
            "text/html", "text/plain", "application/pdf",
            "application/msword", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        ],
        description="Allowed MIME content types"
    )
    blocked_types: List[str] = Field(
        default=[
            "image/*", "video/*", "audio/*", "application/zip",
            "application/x-executable", "application/octet-stream"
        ],
        description="Blocked MIME content types (supports wildcards)"
    )
    max_size_mb: float = Field(
        default=50.0,
        gt=0,
        le=500,
        description="Maximum content size in MB"
    )
    
    @field_validator('allowed_types', 'blocked_types')
    @classmethod
    def validate_content_types(cls, v):
        """Validate content type formats"""
        for content_type in v:
            if not content_type.strip():
                raise ValueError('Content type cannot be empty')
            if '/' not in content_type and not content_type.endswith('*'):
                raise ValueError(f'Invalid content type format: {content_type}')
        return v

class ContentRelevanceFilter(BaseModel):
    """Content relevance filtering configuration for Crawl4AI FilterChain"""
    enabled: bool = Field(default=False, description="Enable content relevance filtering")
    query_text: Optional[str] = Field(
        default=None,
        description="Text query for similarity matching"
    )
    keywords: List[str] = Field(
        default_factory=list,
        description="Keywords for relevance scoring"
    )
    priority_keywords: List[str] = Field(
        default_factory=list,
        description="High priority keywords (weighted higher)"
    )
    min_similarity_score: float = Field(
        default=0.3,
        ge=0.0,
        le=1.0,
        description="Minimum similarity score (0.0-1.0)"
    )
    keyword_weight: float = Field(
        default=0.7,
        ge=0.0,
        le=1.0,
        description="Weight for keyword matching vs semantic similarity"
    )
    use_semantic_search: bool = Field(
        default=True,
        description="Use semantic similarity (requires embeddings)"
    )
    
    @field_validator('keywords', 'priority_keywords')
    @classmethod
    def validate_keywords(cls, v):
        """Validate keywords"""
        for keyword in v:
            if not keyword.strip():
                raise ValueError('Keyword cannot be empty')
            if len(keyword.strip()) > 100:
                raise ValueError(f'Keyword too long (max 100 chars): {keyword[:50]}...')
        return [k.strip().lower() for k in v]

class SEOFilter(BaseModel):
    """SEO-based filtering configuration for Crawl4AI FilterChain"""
    enabled: bool = Field(default=False, description="Enable SEO-based filtering")
    require_title: bool = Field(
        default=True,
        description="Require pages to have title tags"
    )
    require_meta_description: bool = Field(
        default=False,
        description="Require pages to have meta descriptions"
    )
    min_word_count: int = Field(
        default=100,
        ge=0,
        description="Minimum word count for content"
    )
    max_word_count: Optional[int] = Field(
        default=None,
        description="Maximum word count for content (None = no limit)"
    )
    require_headings: bool = Field(
        default=False,
        description="Require pages to have heading tags (h1-h6)"
    )
    penalize_duplicate_content: bool = Field(
        default=True,
        description="Penalize pages with duplicate or near-duplicate content"
    )
    boost_structured_data: bool = Field(
        default=True,
        description="Boost pages with structured data (JSON-LD, microdata)"
    )
    language_filter: Optional[str] = Field(
        default=None,
        description="Filter by language code (e.g., 'en', 'es')"
    )

class ExclusionConfig(BaseModel):
    """Content exclusion configuration"""
    enabled: bool = Field(default=True, description="Enable content exclusion")
    
    # Word count thresholds
    min_word_count: int = Field(
        default=50,
        ge=0,
        description="Minimum words per content block"
    )
    max_word_count: Optional[int] = Field(
        default=None,
        description="Maximum words per content block (None = no limit)"
    )
    
    # Tag exclusions
    excluded_tags: List[str] = Field(
        default=["form", "header", "footer", "nav", "aside", "script", "style", "noscript"],
        description="HTML tags to exclude from content extraction"
    )
    excluded_classes: List[str] = Field(
        default_factory=list,
        description="CSS classes to exclude (e.g., ['advertisement', 'sidebar'])"
    )
    excluded_ids: List[str] = Field(
        default_factory=list,
        description="Element IDs to exclude (e.g., ['header', 'footer'])"
    )
    
    # Link filtering
    exclude_external_links: bool = Field(
        default=False,
        description="Exclude external links from extraction"
    )
    exclude_social_links: bool = Field(
        default=True,
        description="Exclude social media links"
    )
    social_link_patterns: List[str] = Field(
        default=[
            r".*facebook\.com.*", r".*twitter\.com.*", r".*instagram\.com.*",
            r".*linkedin\.com.*", r".*youtube\.com.*", r".*tiktok\.com.*"
        ],
        description="Patterns for social media links to exclude"
    )
    
    # Media filtering
    exclude_external_images: bool = Field(
        default=True,
        description="Exclude external images"
    )
    exclude_large_images: bool = Field(
        default=True,
        description="Exclude large images (based on file size)"
    )
    max_image_size_mb: float = Field(
        default=5.0,
        gt=0,
        description="Maximum image size in MB"
    )
    
    # Domain exclusions
    excluded_domains: List[str] = Field(
        default_factory=list,
        description="Domains to completely exclude"
    )
    excluded_subdomains: List[str] = Field(
        default=["ads.", "analytics.", "tracking.", "cdn."],
        description="Subdomains to exclude"
    )
    
    @field_validator('excluded_tags', 'excluded_classes', 'excluded_ids')
    @classmethod
    def validate_selectors(cls, v):
        """Validate HTML selectors"""
        for selector in v:
            if not selector.strip():
                raise ValueError('Selector cannot be empty')
        return [s.strip().lower() for s in v]
    
    @field_validator('social_link_patterns')
    @classmethod
    def validate_patterns(cls, v):
        """Validate regex patterns"""
        for pattern in v:
            try:
                re.compile(pattern)
            except re.error as e:
                raise ValueError(f'Invalid regex pattern "{pattern}": {str(e)}')
        return v

class ScheduleConfig(BaseModel):
    """Schedule configuration for automated crawling jobs"""
    enabled: bool = Field(default=False, description="Enable scheduled execution")
    frequency: ScheduleFrequency = Field(
        default=ScheduleFrequency.DAILY,
        description="How often to run the job"
    )
    start_time: Optional[time] = Field(
        default=None,
        description="Time of day to start execution (HH:MM format)"
    )
    start_date: Optional[datetime] = Field(
        default=None,
        description="Date to start scheduled execution"
    )
    end_date: Optional[datetime] = Field(
        default=None,
        description="Date to stop scheduled execution (None = run indefinitely)"
    )
    timezone: str = Field(
        default="UTC",
        description="Timezone for schedule execution"
    )
    
    # Advanced scheduling options
    interval_minutes: Optional[int] = Field(
        default=None,
        ge=1,
        le=1440,
        description="Custom interval in minutes (for hourly frequency)"
    )
    days_of_week: Optional[List[int]] = Field(
        default=None,
        description="Days of week to run (0=Monday, 6=Sunday) for weekly frequency"
    )
    day_of_month: Optional[int] = Field(
        default=None,
        ge=1,
        le=31,
        description="Day of month to run (for monthly frequency)"
    )
    months: Optional[List[int]] = Field(
        default=None,
        description="Months to run (1-12) for yearly frequency"
    )
    
    # Retry and failure handling
    max_retries: int = Field(
        default=3,
        ge=0,
        le=10,
        description="Maximum retry attempts for failed scheduled jobs"
    )
    retry_delay_minutes: int = Field(
        default=30,
        ge=1,
        le=1440,
        description="Delay between retries in minutes"
    )
    
    @field_validator('days_of_week')
    @classmethod
    def validate_days_of_week(cls, v):
        """Validate days of week are in valid range"""
        if v is not None:
            for day in v:
                if not 0 <= day <= 6:
                    raise ValueError('Days of week must be between 0 (Monday) and 6 (Sunday)')
        return v
    
    @field_validator('months')
    @classmethod
    def validate_months(cls, v):
        """Validate months are in valid range"""
        if v is not None:
            for month in v:
                if not 1 <= month <= 12:
                    raise ValueError('Months must be between 1 and 12')
        return v
    
    @model_validator(mode='after')
    def validate_schedule_consistency(self):
        """Validate schedule configuration consistency"""
        if self.enabled:
            if self.frequency == ScheduleFrequency.HOURLY and self.interval_minutes is None:
                self.interval_minutes = 60  # Default to every hour
            
            if self.frequency == ScheduleFrequency.WEEKLY and not self.days_of_week:
                self.days_of_week = [0]  # Default to Monday
            
            if self.frequency == ScheduleFrequency.MONTHLY and self.day_of_month is None:
                self.day_of_month = 1  # Default to first day of month
            
            if self.frequency == ScheduleFrequency.YEARLY and not self.months:
                self.months = [1]  # Default to January
            
            # Validate date consistency
            if self.start_date and self.end_date and self.start_date >= self.end_date:
                raise ValueError('start_date must be before end_date')
        
        return self

class NotificationConfig(BaseModel):
    """Notification configuration for job completion/failure"""
    enabled: bool = Field(default=False, description="Enable notifications")
    
    # Email notifications
    email_enabled: bool = Field(default=False, description="Enable email notifications")
    email_recipients: List[str] = Field(
        default_factory=list,
        description="Email addresses to notify"
    )
    notify_on_success: bool = Field(default=False, description="Notify on successful completion")
    notify_on_failure: bool = Field(default=True, description="Notify on job failure")
    notify_on_start: bool = Field(default=False, description="Notify when job starts")
    
    # Webhook notifications
    webhook_enabled: bool = Field(default=False, description="Enable webhook notifications")
    webhook_url: Optional[str] = Field(default=None, description="Webhook URL for notifications")
    webhook_headers: Dict[str, str] = Field(
        default_factory=dict,
        description="Custom headers for webhook requests"
    )
    
    # Slack notifications
    slack_enabled: bool = Field(default=False, description="Enable Slack notifications")
    slack_webhook_url: Optional[str] = Field(default=None, description="Slack webhook URL")
    slack_channel: Optional[str] = Field(default=None, description="Slack channel to notify")
    
    @field_validator('email_recipients')
    @classmethod
    def validate_email_recipients(cls, v):
        """Validate email addresses"""
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        for email in v:
            if not re.match(email_pattern, email):
                raise ValueError(f'Invalid email address: {email}')
        return v

class JobMetadata(BaseModel):
    """Job metadata and tracking information"""
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Job creation timestamp")
    created_by: Optional[str] = Field(default=None, description="User who created the job")
    last_modified: datetime = Field(default_factory=datetime.utcnow, description="Last modification timestamp")
    modified_by: Optional[str] = Field(default=None, description="User who last modified the job")
    
    # Execution tracking
    last_run: Optional[datetime] = Field(default=None, description="Last execution timestamp")
    next_run: Optional[datetime] = Field(default=None, description="Next scheduled execution")
    total_runs: int = Field(default=0, description="Total number of executions")
    successful_runs: int = Field(default=0, description="Number of successful executions")
    failed_runs: int = Field(default=0, description="Number of failed executions")
    
    # Performance metrics
    average_duration_seconds: Optional[float] = Field(default=None, description="Average execution duration")
    last_duration_seconds: Optional[float] = Field(default=None, description="Last execution duration")
    total_urls_crawled: int = Field(default=0, description="Total URLs crawled across all runs")
    total_documents_extracted: int = Field(default=0, description="Total documents extracted")
    
    # Resource usage
    average_memory_mb: Optional[float] = Field(default=None, description="Average memory usage in MB")
    peak_memory_mb: Optional[float] = Field(default=None, description="Peak memory usage in MB")
    
    # Tags and categorization
    tags: List[str] = Field(default_factory=list, description="Tags for job categorization")
    category: Optional[str] = Field(default=None, description="Job category")
    
    @field_validator('tags')
    @classmethod
    def validate_tags(cls, v):
        """Validate tags format"""
        for tag in v:
            if not tag.strip():
                raise ValueError('Tags cannot be empty')
            if len(tag) > 50:
                raise ValueError(f'Tag too long (max 50 chars): {tag}')
        return [tag.strip().lower() for tag in v]

class ScheduleConfig(BaseModel):
    """Schedule configuration for automated crawling jobs"""
    enabled: bool = Field(default=False, description="Enable scheduled execution")
    frequency: ScheduleFrequency = Field(
        default=ScheduleFrequency.DAILY,
        description="How often to run the job"
    )
    start_time: Optional[time] = Field(
        default=None,
        description="Time of day to start execution (HH:MM format)"
    )
    start_date: Optional[datetime] = Field(
        default=None,
        description="Date to start scheduled execution"
    )
    end_date: Optional[datetime] = Field(
        default=None,
        description="Date to stop scheduled execution (None = run indefinitely)"
    )
    timezone: str = Field(
        default="UTC",
        description="Timezone for schedule execution"
    )
    
    # Advanced scheduling options
    interval_minutes: Optional[int] = Field(
        default=None,
        ge=1,
        le=1440,
        description="Custom interval in minutes (for hourly frequency)"
    )
    days_of_week: Optional[List[int]] = Field(
        default=None,
        description="Days of week to run (0=Monday, 6=Sunday) for weekly frequency"
    )
    day_of_month: Optional[int] = Field(
        default=None,
        ge=1,
        le=31,
        description="Day of month to run (for monthly frequency)"
    )
    months: Optional[List[int]] = Field(
        default=None,
        description="Months to run (1-12) for yearly frequency"
    )
    
    # Retry and failure handling
    max_retries: int = Field(
        default=3,
        ge=0,
        le=10,
        description="Maximum retry attempts for failed scheduled jobs"
    )
    retry_delay_minutes: int = Field(
        default=30,
        ge=1,
        le=1440,
        description="Delay between retries in minutes"
    )
    
    @field_validator('days_of_week')
    @classmethod
    def validate_days_of_week(cls, v):
        """Validate days of week are in valid range"""
        if v is not None:
            for day in v:
                if not 0 <= day <= 6:
                    raise ValueError('Days of week must be between 0 (Monday) and 6 (Sunday)')
        return v
    
    @field_validator('months')
    @classmethod
    def validate_months(cls, v):
        """Validate months are in valid range"""
        if v is not None:
            for month in v:
                if not 1 <= month <= 12:
                    raise ValueError('Months must be between 1 and 12')
        return v
    
    @model_validator(mode='after')
    def validate_schedule_consistency(self):
        """Validate schedule configuration consistency"""
        if self.enabled:
            if self.frequency == ScheduleFrequency.HOURLY and self.interval_minutes is None:
                self.interval_minutes = 60  # Default to every hour
            
            if self.frequency == ScheduleFrequency.WEEKLY and not self.days_of_week:
                self.days_of_week = [0]  # Default to Monday
            
            if self.frequency == ScheduleFrequency.MONTHLY and self.day_of_month is None:
                self.day_of_month = 1  # Default to first day of month
            
            if self.frequency == ScheduleFrequency.YEARLY and not self.months:
                self.months = [1]  # Default to January
            
            # Validate date consistency
            if self.start_date and self.end_date and self.start_date >= self.end_date:
                raise ValueError('start_date must be before end_date')
        
        return self

class NotificationConfig(BaseModel):
    """Notification configuration for job completion/failure"""
    enabled: bool = Field(default=False, description="Enable notifications")
    
    # Email notifications
    email_enabled: bool = Field(default=False, description="Enable email notifications")
    email_recipients: List[str] = Field(
        default_factory=list,
        description="Email addresses to notify"
    )
    notify_on_success: bool = Field(default=False, description="Notify on successful completion")
    notify_on_failure: bool = Field(default=True, description="Notify on job failure")
    notify_on_start: bool = Field(default=False, description="Notify when job starts")
    
    # Webhook notifications
    webhook_enabled: bool = Field(default=False, description="Enable webhook notifications")
    webhook_url: Optional[str] = Field(default=None, description="Webhook URL for notifications")
    webhook_headers: Dict[str, str] = Field(
        default_factory=dict,
        description="Custom headers for webhook requests"
    )
    
    # Slack notifications
    slack_enabled: bool = Field(default=False, description="Enable Slack notifications")
    slack_webhook_url: Optional[str] = Field(default=None, description="Slack webhook URL")
    slack_channel: Optional[str] = Field(default=None, description="Slack channel to notify")
    
    @field_validator('email_recipients')
    @classmethod
    def validate_email_recipients(cls, v):
        """Validate email addresses"""
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        for email in v:
            if not re.match(email_pattern, email):
                raise ValueError(f'Invalid email address: {email}')
        return v

class JobMetadata(BaseModel):
    """Job metadata and tracking information"""
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Job creation timestamp")
    created_by: Optional[str] = Field(default=None, description="User who created the job")
    last_modified: datetime = Field(default_factory=datetime.utcnow, description="Last modification timestamp")
    modified_by: Optional[str] = Field(default=None, description="User who last modified the job")
    
    # Execution tracking
    last_run: Optional[datetime] = Field(default=None, description="Last execution timestamp")
    next_run: Optional[datetime] = Field(default=None, description="Next scheduled execution")
    total_runs: int = Field(default=0, description="Total number of executions")
    successful_runs: int = Field(default=0, description="Number of successful executions")
    failed_runs: int = Field(default=0, description="Number of failed executions")
    
    # Performance metrics
    average_duration_seconds: Optional[float] = Field(default=None, description="Average execution duration")
    last_duration_seconds: Optional[float] = Field(default=None, description="Last execution duration")
    total_urls_crawled: int = Field(default=0, description="Total URLs crawled across all runs")
    total_documents_extracted: int = Field(default=0, description="Total documents extracted")
    
    # Resource usage
    average_memory_mb: Optional[float] = Field(default=None, description="Average memory usage in MB")
    peak_memory_mb: Optional[float] = Field(default=None, description="Peak memory usage in MB")
    
    # Tags and categorization
    tags: List[str] = Field(default_factory=list, description="Tags for job categorization")
    category: Optional[str] = Field(default=None, description="Job category")
    
    @field_validator('tags')
    @classmethod
    def validate_tags(cls, v):
        """Validate tags format"""
        for tag in v:
            if not tag.strip():
                raise ValueError('Tags cannot be empty')
            if len(tag) > 50:
                raise ValueError(f'Tag too long (max 50 chars): {tag}')
        return [tag.strip().lower() for tag in v]

class ScheduleConfig(BaseModel):
    """Schedule configuration for automated crawling jobs"""
    enabled: bool = Field(default=False, description="Enable scheduled execution")
    frequency: ScheduleFrequency = Field(
        default=ScheduleFrequency.DAILY,
        description="How often to run the job"
    )
    start_time: Optional[time] = Field(
        default=None,
        description="Time of day to start execution (HH:MM format)"
    )
    start_date: Optional[datetime] = Field(
        default=None,
        description="Date to start scheduled execution"
    )
    end_date: Optional[datetime] = Field(
        default=None,
        description="Date to stop scheduled execution (None = run indefinitely)"
    )
    timezone: str = Field(
        default="UTC",
        description="Timezone for schedule execution"
    )
    
    # Advanced scheduling options
    interval_minutes: Optional[int] = Field(
        default=None,
        ge=1,
        le=1440,
        description="Custom interval in minutes (for hourly frequency)"
    )
    days_of_week: Optional[List[int]] = Field(
        default=None,
        description="Days of week to run (0=Monday, 6=Sunday) for weekly frequency"
    )
    day_of_month: Optional[int] = Field(
        default=None,
        ge=1,
        le=31,
        description="Day of month to run (for monthly frequency)"
    )
    months: Optional[List[int]] = Field(
        default=None,
        description="Months to run (1-12) for yearly frequency"
    )
    
    # Retry and failure handling
    max_retries: int = Field(
        default=3,
        ge=0,
        le=10,
        description="Maximum retry attempts for failed scheduled jobs"
    )
    retry_delay_minutes: int = Field(
        default=30,
        ge=1,
        le=1440,
        description="Delay between retries in minutes"
    )
    
    @field_validator('days_of_week')
    @classmethod
    def validate_days_of_week(cls, v):
        """Validate days of week are in valid range"""
        if v is not None:
            for day in v:
                if not 0 <= day <= 6:
                    raise ValueError('Days of week must be between 0 (Monday) and 6 (Sunday)')
        return v
    
    @field_validator('months')
    @classmethod
    def validate_months(cls, v):
        """Validate months are in valid range"""
        if v is not None:
            for month in v:
                if not 1 <= month <= 12:
                    raise ValueError('Months must be between 1 and 12')
        return v
    
    @model_validator(mode='after')
    def validate_schedule_consistency(self):
        """Validate schedule configuration consistency"""
        if self.enabled:
            if self.frequency == ScheduleFrequency.HOURLY and self.interval_minutes is None:
                self.interval_minutes = 60  # Default to every hour
            
            if self.frequency == ScheduleFrequency.WEEKLY and not self.days_of_week:
                self.days_of_week = [0]  # Default to Monday
            
            if self.frequency == ScheduleFrequency.MONTHLY and self.day_of_month is None:
                self.day_of_month = 1  # Default to first day of month
            
            if self.frequency == ScheduleFrequency.YEARLY and not self.months:
                self.months = [1]  # Default to January
            
            # Validate date consistency
            if self.start_date and self.end_date and self.start_date >= self.end_date:
                raise ValueError('start_date must be before end_date')
        
        return self

class NotificationConfig(BaseModel):
    """Notification configuration for job completion/failure"""
    enabled: bool = Field(default=False, description="Enable notifications")
    
    # Email notifications
    email_enabled: bool = Field(default=False, description="Enable email notifications")
    email_recipients: List[str] = Field(
        default_factory=list,
        description="Email addresses to notify"
    )
    notify_on_success: bool = Field(default=False, description="Notify on successful completion")
    notify_on_failure: bool = Field(default=True, description="Notify on job failure")
    notify_on_start: bool = Field(default=False, description="Notify when job starts")
    
    # Webhook notifications
    webhook_enabled: bool = Field(default=False, description="Enable webhook notifications")
    webhook_url: Optional[str] = Field(default=None, description="Webhook URL for notifications")
    webhook_headers: Dict[str, str] = Field(
        default_factory=dict,
        description="Custom headers for webhook requests"
    )
    
    # Slack notifications
    slack_enabled: bool = Field(default=False, description="Enable Slack notifications")
    slack_webhook_url: Optional[str] = Field(default=None, description="Slack webhook URL")
    slack_channel: Optional[str] = Field(default=None, description="Slack channel to notify")
    
    @field_validator('email_recipients')
    @classmethod
    def validate_email_recipients(cls, v):
        """Validate email addresses"""
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        for email in v:
            if not re.match(email_pattern, email):
                raise ValueError(f'Invalid email address: {email}')
        return v

class JobMetadata(BaseModel):
    """Job metadata and tracking information"""
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Job creation timestamp")
    created_by: Optional[str] = Field(default=None, description="User who created the job")
    last_modified: datetime = Field(default_factory=datetime.utcnow, description="Last modification timestamp")
    modified_by: Optional[str] = Field(default=None, description="User who last modified the job")
    
    # Execution tracking
    last_run: Optional[datetime] = Field(default=None, description="Last execution timestamp")
    next_run: Optional[datetime] = Field(default=None, description="Next scheduled execution")
    total_runs: int = Field(default=0, description="Total number of executions")
    successful_runs: int = Field(default=0, description="Number of successful executions")
    failed_runs: int = Field(default=0, description="Number of failed executions")
    
    # Performance metrics
    average_duration_seconds: Optional[float] = Field(default=None, description="Average execution duration")
    last_duration_seconds: Optional[float] = Field(default=None, description="Last execution duration")
    total_urls_crawled: int = Field(default=0, description="Total URLs crawled across all runs")
    total_documents_extracted: int = Field(default=0, description="Total documents extracted")
    
    # Resource usage
    average_memory_mb: Optional[float] = Field(default=None, description="Average memory usage in MB")
    peak_memory_mb: Optional[float] = Field(default=None, description="Peak memory usage in MB")
    
    # Tags and categorization
    tags: List[str] = Field(default_factory=list, description="Tags for job categorization")
    category: Optional[str] = Field(default=None, description="Job category")
    
    @field_validator('tags')
    @classmethod
    def validate_tags(cls, v):
        """Validate tags format"""
        for tag in v:
            if not tag.strip():
                raise ValueError('Tags cannot be empty')
            if len(tag) > 50:
                raise ValueError(f'Tag too long (max 50 chars): {tag}')
        return [tag.strip().lower() for tag in v]

class FilterChainConfig(BaseModel):
    """Comprehensive FilterChain configuration for Crawl4AI"""
    enabled: bool = Field(default=True, description="Enable FilterChain processing")
    
    # Individual filter configurations
    url_pattern_filter: URLPatternFilter = Field(
        default_factory=URLPatternFilter,
        description="URL pattern filtering configuration"
    )
    domain_filter: DomainFilter = Field(
        default_factory=DomainFilter,
        description="Domain filtering configuration"
    )
    content_type_filter: ContentTypeFilter = Field(
        default_factory=ContentTypeFilter,
        description="Content type filtering configuration"
    )
    content_relevance_filter: ContentRelevanceFilter = Field(
        default_factory=ContentRelevanceFilter,
        description="Content relevance filtering configuration"
    )
    seo_filter: SEOFilter = Field(
        default_factory=SEOFilter,
        description="SEO-based filtering configuration"
    )
    exclusion_config: ExclusionConfig = Field(
        default_factory=ExclusionConfig,
        description="Content exclusion configuration"
    )
    
    # Filter execution order
    filter_order: List[FilterType] = Field(
        default=[
            FilterType.DOMAIN,
            FilterType.URL_PATTERN,
            FilterType.CONTENT_TYPE,
            FilterType.CONTENT_RELEVANCE,
            FilterType.SEO
        ],
        description="Order in which filters are applied"
    )
    
    # Performance settings
    parallel_processing: bool = Field(
        default=True,
        description="Enable parallel filter processing where possible"
    )
    cache_results: bool = Field(
        default=True,
        description="Cache filter results for performance"
    )
    cache_ttl_seconds: int = Field(
        default=3600,
        ge=60,
        description="Cache time-to-live in seconds"
    )

class ContentFilters(BaseModel):
    """Legacy content filtering configuration - maintained for backward compatibility"""
    url_include_patterns: List[str] = Field(
        default_factory=list, 
        description="Regex patterns for URLs to include (legacy - use FilterChainConfig instead)"
    )
    url_exclude_patterns: List[str] = Field(
        default_factory=list, 
        description="Regex patterns for URLs to exclude (legacy - use FilterChainConfig instead)"
    )
    content_types: List[str] = Field(
        default=["text/html", "application/pdf"], 
        description="Allowed MIME content types (legacy - use FilterChainConfig instead)"
    )
    keywords: List[str] = Field(
        default_factory=list, 
        description="Keywords for content filtering (legacy - use FilterChainConfig instead)"
    )
    priority_keywords: List[str] = Field(
        default_factory=list, 
        description="High priority keywords for URL ranking (legacy - use FilterChainConfig instead)"
    )
    max_file_size_mb: float = Field(
        default=10.0, 
        gt=0, 
        le=100, 
        description="Maximum file size in MB (legacy - use FilterChainConfig instead)"
    )
    
    @field_validator('url_include_patterns', 'url_exclude_patterns')
    @classmethod
    def validate_regex_patterns(cls, v):
        """Validate that URL patterns are valid regex"""
        for pattern in v:
            try:
                re.compile(pattern)
            except re.error as e:
                raise ValueError(f'Invalid regex pattern "{pattern}": {str(e)}')
        return v
    
    @field_validator('content_types')
    @classmethod
    def validate_content_types(cls, v):
        """Validate content types format"""
        valid_types = {
            'text/html', 'text/plain', 'text/css', 'text/javascript',
            'application/pdf', 'application/json', 'application/xml',
            'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        }
        for content_type in v:
            if '/' not in content_type:
                raise ValueError(f'Invalid content type format: {content_type}')
            # Allow wildcard patterns like 'text/*'
            if not content_type.endswith('*') and content_type not in valid_types:
                # Still allow it but warn it might not be recognized
                pass
        return v

class ExtractionConfig(BaseModel):
    """Content extraction configuration with comprehensive options"""
    extract_text: bool = Field(default=True, description="Extract text content")
    extract_metadata: bool = Field(default=True, description="Extract page metadata")
    extract_links: bool = Field(default=True, description="Extract links from pages")
    extract_images: bool = Field(default=False, description="Extract image information")
    extract_tables: bool = Field(default=False, description="Extract table data")
    extract_forms: bool = Field(default=False, description="Extract form information")
    output_format: OutputFormat = Field(default=OutputFormat.JSON, description="Output format")
    custom_selectors: Dict[str, str] = Field(
        default_factory=dict, 
        description="Custom CSS selectors for specific content extraction"
    )
    
    @field_validator('custom_selectors')
    @classmethod
    def validate_selectors(cls, v):
        """Basic validation for CSS selectors"""
        for name, selector in v.items():
            if not selector.strip():
                raise ValueError(f'Empty selector for "{name}"')
            # Basic check for obviously invalid selectors
            if selector.count('(') != selector.count(')'):
                raise ValueError(f'Unbalanced parentheses in selector "{name}": {selector}')
        return v

class CrawlConfig(BaseModel):
    """Base configuration for crawling operations with comprehensive validation"""
    
    # Basic crawling settings
    max_depth: int = Field(
        default=2, 
        ge=1, 
        le=10, 
        description="Maximum crawling depth (1-10)"
    )
    max_urls: int = Field(
        default=1000, 
        ge=1, 
        le=10000, 
        description="Maximum URLs to crawl"
    )
    strategy: CrawlStrategy = Field(
        default=CrawlStrategy.BEST_FIRST, 
        description="Crawling strategy to use"
    )
    timeout_seconds: int = Field(
        default=3600, 
        ge=60, 
        le=86400, 
        description="Total job timeout in seconds (1 min - 24 hours)"
    )
    request_timeout: int = Field(
        default=30, 
        ge=5, 
        le=300, 
        description="Individual request timeout in seconds"
    )
    
    # Content filtering (legacy - maintained for backward compatibility)
    content_filters: ContentFilters = Field(
        default_factory=ContentFilters,
        description="Legacy content filtering configuration (use filter_chain for new implementations)"
    )
    
    # Advanced filtering with Crawl4AI FilterChain
    filter_chain: FilterChainConfig = Field(
        default_factory=FilterChainConfig,
        description="Advanced FilterChain configuration for Crawl4AI"
    )
    
    # Extraction settings
    extraction_config: ExtractionConfig = Field(
        default_factory=ExtractionConfig,
        description="Content extraction configuration"
    )
    
    # Network settings
    user_agent: str = Field(
        default="Mozilla/5.0 (compatible; DocumentSourcingBot/1.0)",
        description="User agent string for requests"
    )
    max_concurrent_requests: int = Field(
        default=5, 
        ge=1, 
        le=20, 
        description="Maximum concurrent requests"
    )
    delay_between_requests: float = Field(
        default=1.0, 
        ge=0.1, 
        le=10.0, 
        description="Delay between requests in seconds"
    )
    
    # Retry settings
    max_retries: int = Field(
        default=3, 
        ge=0, 
        le=10, 
        description="Maximum retry attempts for failed requests"
    )
    retry_delay: float = Field(
        default=2.0, 
        ge=0.5, 
        le=30.0, 
        description="Delay between retries in seconds"
    )
    
    @field_validator('max_depth')
    @classmethod
    def validate_max_depth(cls, v):
        """Validate crawling depth is within reasonable bounds"""
        if v < 1 or v > 10:
            raise ValueError('max_depth must be between 1 and 10')
        return v
    
    
    @model_validator(mode='after')
    def validate_timeout_consistency(self):
        """Ensure timeout values are consistent"""
        if self.request_timeout >= self.timeout_seconds:
            raise ValueError('request_timeout must be less than timeout_seconds')
        return self

class DeepCrawlConfig(CrawlConfig):
    """Configuration for deep crawling operations with additional settings"""
    
    # Deep crawling specific settings
    include_external_domains: bool = Field(
        default=False, 
        description="Allow crawling external domains"
    )
    follow_redirects: bool = Field(
        default=True, 
        description="Follow HTTP redirects"
    )
    respect_robots_txt: bool = Field(
        default=True, 
        description="Respect robots.txt files"
    )
    allowed_domains: List[str] = Field(
        default_factory=list, 
        description="Specific domains to allow (empty = allow all)"
    )
    blocked_domains: List[str] = Field(
        default_factory=list, 
        description="Domains to block"
    )
    
    @field_validator('allowed_domains', 'blocked_domains')
    @classmethod
    def validate_domains(cls, v):
        """Validate domain formats"""
        for domain in v:
            if not domain.strip():
                raise ValueError('Domain cannot be empty')
            # Basic domain validation
            if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain.strip()):
                raise ValueError(f'Invalid domain format: {domain}')
        return [d.strip().lower() for d in v]

class SinglePageConfig(BaseModel):
    """Configuration for single page crawling with focused options"""
    
    extraction_config: ExtractionConfig = Field(
        default_factory=ExtractionConfig,
        description="Content extraction configuration"
    )
    timeout_seconds: int = Field(
        default=300, 
        ge=30, 
        le=1800, 
        description="Request timeout in seconds"
    )
    follow_redirects: bool = Field(
        default=True, 
        description="Follow HTTP redirects"
    )
    

class PDFExtractionConfig(BaseModel):
    """Configuration for PDF content extraction"""
    
    extract_text: bool = Field(default=True, description="Extract text content from PDF")
    extract_metadata: bool = Field(default=True, description="Extract PDF metadata")
    extract_tables: bool = Field(default=False, description="Extract table data from PDF")
    extract_images: bool = Field(default=False, description="Extract image information from PDF")
    page_range: Optional[tuple] = Field(default=None, description="Page range to extract (start, end)")
    ocr_enabled: bool = Field(default=False, description="Enable OCR for scanned PDFs")
    
    @field_validator('page_range')
    @classmethod
    def validate_page_range(cls, v):
        """Validate page range format"""
        if v is not None:
            if not isinstance(v, (tuple, list)) or len(v) != 2:
                raise ValueError('page_range must be a tuple of (start, end)')
            start, end = v
            if not isinstance(start, int) or not isinstance(end, int):
                raise ValueError('page_range values must be integers')
            if start < 1 or end < start:
                raise ValueError('Invalid page range: start must be >= 1 and end >= start')
        return v

class CrawlJobConfig(BaseModel):
    """Configuration for a complete crawling job with scheduling and metadata.
    job_type: high-level job domain (e.g., 'crawl_job')
    crawl_type: crawl strategy (e.g., 'single_page', 'deep_crawl', 'adaptive')
    """
    
    # Basic job configuration
    urls: List[str] = Field(..., min_length=1, description="URLs to crawl")
    job_type: str = Field(default="crawl_job", description="High-level job type (e.g., crawl_job)")
    crawl_type: Optional[str] = Field(default=None, description="Crawl strategy type (e.g., single_page, deep_crawl, adaptive)")
    
    # Job identification and description
    job_name: str = Field(..., min_length=1, max_length=200, description="Human-readable job name")
    description: Optional[str] = Field(
        default=None, 
        max_length=1000, 
        description="Detailed job description"
    )
    
    # Job priority and status
    priority: JobPriority = Field(default=JobPriority.NORMAL, description="Job priority level")
    status: JobStatus = Field(default=JobStatus.PENDING, description="Current job status")
    
    # Configuration options
    crawl_config: Optional[CrawlConfig] = Field(default=None, description="Base crawl configuration")
    deep_crawl_config: Optional[DeepCrawlConfig] = Field(default=None, description="Deep crawl configuration")
    single_page_config: Optional[SinglePageConfig] = Field(default=None, description="Single page configuration")

    # Scheduling configuration
    schedule: ScheduleConfig = Field(
        default_factory=ScheduleConfig,
        description="Schedule configuration for automated execution"
    )
    
    # Notification configuration
    notifications: NotificationConfig = Field(
        default_factory=NotificationConfig,
        description="Notification settings for job events"
    )
    
    # Job metadata and tracking
    metadata: JobMetadata = Field(
        default_factory=JobMetadata,
        description="Job metadata and execution tracking"
    )
    
    # Advanced job settings
    timeout_minutes: int = Field(
        default=60,
        ge=1,
        le=1440,
        description="Job timeout in minutes"
    )
    max_concurrent_executions: int = Field(
        default=1,
        ge=1,
        le=5,
        description="Maximum concurrent executions of this job"
    )
    save_results: bool = Field(
        default=True,
        description="Save crawling results to storage"
    )
    result_retention_days: int = Field(
        default=30,
        ge=1,
        le=365,
        description="Number of days to retain job results"
    )
    
    @field_validator('urls')
    @classmethod
    def validate_urls(cls, v):
        """Validate URL formats"""
        for url in v:
            parsed = urlparse(url)
            if not parsed.scheme or not parsed.netloc:
                raise ValueError(f'Invalid URL format: {url}')
            if parsed.scheme not in ['http', 'https']:
                raise ValueError(f'Unsupported URL scheme: {parsed.scheme}')
        return v
    
    @field_validator('job_type')
    @classmethod
    def validate_job_type(cls, v):
        """Validate job type"""
        valid_types = ['single_page', 'deep_crawl', 'adaptive']
        if v not in valid_types:
            raise ValueError(f'Invalid job_type: {v}. Must be one of {valid_types}')
        return v
    
    @field_validator('job_name')
    @classmethod
    def validate_job_name(cls, v):
        """Validate job name format"""
        if not v.strip():
            raise ValueError('Job name cannot be empty')
        
        # Check for invalid characters
        invalid_chars = ['<', '>', ':', '"', '|', '?', '*', '/', '\\']
        for char in invalid_chars:
            if char in v:
                raise ValueError(f'Job name cannot contain invalid character: {char}')
        
        return v.strip()
    
    @model_validator(mode='after')
    def validate_config_consistency(self):
        """Ensure configuration is consistent with job type and scheduling"""
        # Validate job type configuration
        if self.job_type == 'single_page' and not self.single_page_config:
            self.single_page_config = SinglePageConfig()
        elif self.job_type == 'deep_crawl' and not self.deep_crawl_config:
            self.deep_crawl_config = DeepCrawlConfig()
        
        # Validate scheduling consistency
        if self.schedule.enabled:
            if self.schedule.frequency == ScheduleFrequency.ONCE and not self.schedule.start_date:
                raise ValueError('start_date is required for one-time scheduled jobs')
            
            # Set next run time if not set
            if not self.metadata.next_run and self.schedule.start_date:
                self.metadata.next_run = self.schedule.start_date
        
        # Validate notification consistency
        if self.notifications.enabled:
            if (self.notifications.email_enabled and 
                not self.notifications.email_recipients):
                raise ValueError('email_recipients required when email notifications are enabled')
            
            if (self.notifications.webhook_enabled and 
                not self.notifications.webhook_url):
                raise ValueError('webhook_url required when webhook notifications are enabled')
            
            if (self.notifications.slack_enabled and 
                not self.notifications.slack_webhook_url):
                raise ValueError('slack_webhook_url required when Slack notifications are enabled')
        
        return self

# Backward compatibility aliases
CrawlingConfig = CrawlConfig  # Backward compatibility alias