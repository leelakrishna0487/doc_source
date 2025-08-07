# Pydantic models for API schemas and validation

from .crawl_models import (
    CrawlConfig,
    CrawlingConfig,  # Backward compatibility alias
    DeepCrawlConfig,
    SinglePageConfig,
    PDFExtractionConfig,
    CrawlJobConfig,
    ContentFilters,
    ExtractionConfig,
    CrawlStrategy,
    OutputFormat,
    # FilterChain models
    FilterChainConfig,
    URLPatternFilter,
    DomainFilter,
    ContentTypeFilter,
    ContentRelevanceFilter,
    SEOFilter,
    ExclusionConfig,
    FilterType,
    # Scheduling models
    ScheduleConfig,
    NotificationConfig,
    JobMetadata,
    ScheduleFrequency,
    JobStatus,
    JobPriority
)

from .financial_models import *

__all__ = [
    # Core crawling models
    "CrawlConfig",
    "CrawlingConfig",  # Backward compatibility
    "DeepCrawlConfig",
    "SinglePageConfig", 
    "PDFExtractionConfig",
    "CrawlJobConfig",
    "ContentFilters",
    "ExtractionConfig",
    "CrawlStrategy",
    "OutputFormat",
    
    # FilterChain models
    "FilterChainConfig",
    "URLPatternFilter",
    "DomainFilter",
    "ContentTypeFilter",
    "ContentRelevanceFilter",
    "SEOFilter",
    "ExclusionConfig",
    "FilterType",

    
    # Scheduling models
    "ScheduleConfig",
    "NotificationConfig",
    "JobMetadata",
    "ScheduleFrequency",
    "JobStatus",
    "JobPriority",
    
    # Financial models (from financial_models.py)
    # Add specific exports here as needed
]