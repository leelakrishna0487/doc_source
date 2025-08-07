"""Configuration management module."""

from .settings import settings, IntegratedSystemSettings
from app.models.pydantic.crawl_models import (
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
from .crawling_config import (
    create_default_crawl_config,
    create_default_crawling_config  # Backward compatibility
)
from .llm_config import (
    LLMConfig, 
    FinancialExtractionConfig, 
    LLMProvider,
    get_default_llm_config,
    get_financial_extraction_config
)
from .manager import config_manager, ConfigurationManager

__all__ = [
    # Settings
    "settings",
    "IntegratedSystemSettings",
    
    # Core crawling configuration models (from pydantic)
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
    
    # FilterChain models (from pydantic)
    "FilterChainConfig",
    "URLPatternFilter",
    "DomainFilter",
    "ContentTypeFilter",
    "ContentRelevanceFilter",
    "SEOFilter",
    "ExclusionConfig",
    "FilterType",
    "PatternType",
    
    # Scheduling models (from pydantic)
    "ScheduleConfig",
    "NotificationConfig",
    "JobMetadata",
    "ScheduleFrequency",
    "JobStatus",
    "JobPriority",
    
    # Configuration creation functions
    "create_default_crawl_config",
    "create_default_crawling_config",  # Backward compatibility
    
    # LLM configuration
    "LLMConfig",
    "FinancialExtractionConfig",
    "LLMProvider",
    "get_default_llm_config",
    "get_financial_extraction_config",
    
    # Configuration manager
    "config_manager",
    "ConfigurationManager"
]