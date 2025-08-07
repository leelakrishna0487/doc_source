# Crawling-specific configuration management
from typing import List

# Import Pydantic models from the proper location
from app.models.pydantic.crawl_models import (
    CrawlConfig, DeepCrawlConfig, SinglePageConfig, PDFExtractionConfig,
    CrawlJobConfig, ContentFilters, ExtractionConfig, CrawlStrategy, OutputFormat
)

# Import utility functions for backward compatibility
from app.utils.config_helpers import (
    get_allowed_domains,
    get_allowed_content_types,
    get_url_patterns,
    get_keywords,
    get_max_depth,
    get_max_pages
)

# Default configuration functions - now using the defaults system
def create_default_crawl_config(environment: str = 'production') -> CrawlConfig:
    """Create a default crawl configuration with sensible defaults"""
    # Import here to avoid circular imports
    from .defaults import default_config_provider
    return default_config_provider.get_default_crawl_config(environment)

def create_default_deep_crawl_config(environment: str = 'production') -> DeepCrawlConfig:
    """Create a default deep crawl configuration"""
    from .defaults import default_config_provider
    return default_config_provider.get_default_deep_crawl_config(environment)

def create_default_single_page_config(environment: str = 'production') -> SinglePageConfig:
    """Create a default single page configuration"""
    from .defaults import default_config_provider
    return default_config_provider.get_default_single_page_config(environment)

def create_default_pdf_extraction_config(environment: str = 'production') -> PDFExtractionConfig:
    """Create a default PDF extraction configuration"""
    from .defaults import default_config_provider
    return default_config_provider.get_default_pdf_extraction_config(environment)

def create_default_job_config(urls: List[str], 
                             job_type: str = "deep_crawl",
                             environment: str = 'production') -> CrawlJobConfig:
    """Create a default job configuration for given URLs and type"""
    from .defaults import default_config_provider
    return default_config_provider.get_default_job_config(urls, job_type, environment)

# Backward compatibility aliases
CrawlingConfig = CrawlConfig  # Backward compatibility alias

def create_default_crawling_config() -> CrawlConfig:
    """Backward compatibility function"""
    return create_default_crawl_config()