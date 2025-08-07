# Default configuration system with merging logic
from typing import Dict, Any, Optional, Union, List
import copy
from pathlib import Path
import json

from app.models.pydantic.crawl_models import (
    CrawlConfig, DeepCrawlConfig, SinglePageConfig, PDFExtractionConfig,
    CrawlJobConfig, ContentFilters, ExtractionConfig, CrawlStrategy, OutputFormat,
    FilterChainConfig, URLPatternFilter, DomainFilter, ContentTypeFilter,
    ContentRelevanceFilter, SEOFilter, ExclusionConfig, FilterType,
    ScheduleConfig, NotificationConfig, JobMetadata, ScheduleFrequency, 
    JobStatus, JobPriority
)

class DefaultConfigurationProvider:
    """Provides default configurations with environment-aware overrides"""
    
    def __init__(self):
        self._environment_defaults = {}
        self._user_defaults = {}
        self._load_environment_defaults()
    
    def _load_environment_defaults(self):
        """Load environment-specific defaults"""
        # Development environment defaults
        self._environment_defaults['development'] = {
            'crawl': {
                'max_depth': 2,
                'max_urls': 100,  # Lower for development
                'timeout_seconds': 1800,  # 30 minutes
                'max_concurrent_requests': 3,
                'delay_between_requests': 2.0,  # More conservative
                'max_retries': 2
            },
            'deep_crawl': {
                'respect_robots_txt': True,
                'include_external_domains': False
            }
        }
        
        # Production environment defaults
        self._environment_defaults['production'] = {
            'crawl': {
                'max_depth': 3,
                'max_urls': 1000,
                'timeout_seconds': 3600,  # 1 hour
                'max_concurrent_requests': 5,
                'delay_between_requests': 1.0,
                'max_retries': 3
            },
            'deep_crawl': {
                'respect_robots_txt': True,
                'include_external_domains': False
            }
        }
        
        # Testing environment defaults
        self._environment_defaults['testing'] = {
            'crawl': {
                'max_depth': 1,
                'max_urls': 10,
                'timeout_seconds': 300,  # 5 minutes
                'max_concurrent_requests': 1,
                'delay_between_requests': 0.5,
                'max_retries': 1
            }
        }
    
    def get_default_content_filters(self, environment: str = 'production') -> ContentFilters:
        """Get default content filters based on environment"""
        base_filters = {
            'url_include_patterns': [
                r'.*\.(html|htm|php|asp|aspx)$',  # Web pages
                r'.*/(annual|quarterly|financial|investor|report).*',  # Financial content
                r'.*/news/.*',  # News content
                r'.*/press.*release.*'  # Press releases
            ],
            'url_exclude_patterns': [
                r'.*\.(css|js|png|jpg|jpeg|gif|svg|ico|woff|woff2|ttf)$',  # Assets
                r'.*/admin/.*',  # Admin pages
                r'.*/login.*',  # Login pages
                r'.*/search.*',  # Search pages
                r'.*\?.*page=\d+.*'  # Pagination
            ],
            'content_types': [
                'text/html',
                'text/plain',
                'application/pdf',
                'application/msword',
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            ],
            'keywords': [
                'financial', 'annual', 'quarterly', 'earnings', 'revenue',
                'profit', 'loss', 'balance', 'sheet', 'cash', 'flow'
            ],
            'priority_keywords': [
                'annual report', 'quarterly report', '10-K', '10-Q',
                'earnings', 'financial statement'
            ],
            'max_file_size_mb': 50.0 if environment == 'production' else 10.0
        }
        
        return ContentFilters(**base_filters)
    
    def get_default_filter_chain_config(self, environment: str = 'production') -> FilterChainConfig:
        """Get default FilterChain configuration based on environment"""
        
        # URL Pattern Filter defaults
        url_filter = URLPatternFilter(
            enabled=True,
            include_patterns=[
                "*.html", "*.htm", "*.php", "*.asp", "*.aspx",  # Web pages
                "*financial*", "*annual*", "*quarterly*", "*investor*",  # Financial content
                "*news*", "*press*", "*report*"  # News and reports
            ],
            exclude_patterns=[
                "*.css", "*.js", "*.png", "*.jpg", "*.jpeg", "*.gif", "*.svg",  # Assets
                "*.ico", "*.woff", "*.woff2", "*.ttf", "*.eot",  # Fonts and icons
                "*admin*", "*login*", "*search*", "*page=*"  # Admin and pagination
            ],
            pattern_type=PatternType.WILDCARD,
            case_sensitive=False
        )
        
        # Domain Filter defaults
        domain_filter = DomainFilter(
            enabled=True,
            include_domains=[],  # Empty = allow all
            exclude_domains=[],
            block_social_media=True,
            block_advertising=True
        )
        
        # Content Type Filter defaults
        content_type_filter = ContentTypeFilter(
            enabled=True,
            allowed_types=[
                "text/html", "text/plain", "application/pdf",
                "application/msword", 
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                "application/json", "application/xml"
            ],
            blocked_types=[
                "image/*", "video/*", "audio/*", "application/zip",
                "application/x-executable", "application/octet-stream"
            ],
            max_size_mb=50.0 if environment == 'production' else 10.0
        )
        
        # Content Relevance Filter defaults (disabled by default)
        relevance_filter = ContentRelevanceFilter(
            enabled=False,  # Enable when specific keywords/query provided
            keywords=['financial', 'annual', 'quarterly', 'earnings', 'revenue'],
            priority_keywords=['annual report', 'quarterly report', '10-K', '10-Q'],
            min_similarity_score=0.3,
            keyword_weight=0.7,
            use_semantic_search=environment == 'production'
        )
        
        # SEO Filter defaults
        seo_filter = SEOFilter(
            enabled=True,
            require_title=True,
            require_meta_description=False,
            min_word_count=100 if environment == 'production' else 50,
            max_word_count=None,
            require_headings=False,
            penalize_duplicate_content=True,
            boost_structured_data=True,
            language_filter=None
        )
        
        # Exclusion Config defaults
        exclusion_config = ExclusionConfig(
            enabled=True,
            min_word_count=50 if environment == 'production' else 25,
            max_word_count=None,
            excluded_tags=["form", "header", "footer", "nav", "aside", "script", "style", "noscript"],
            excluded_classes=["advertisement", "ads", "sidebar", "popup", "modal"],
            excluded_ids=["header", "footer", "nav", "sidebar", "ads"],
            exclude_external_links=False,
            exclude_social_links=True,
            exclude_external_images=True,
            exclude_large_images=True,
            max_image_size_mb=5.0,
            excluded_domains=[],
            excluded_subdomains=["ads.", "analytics.", "tracking.", "cdn."]
        )
        
        return FilterChainConfig(
            enabled=True,
            url_pattern_filter=url_filter,
            domain_filter=domain_filter,
            content_type_filter=content_type_filter,
            content_relevance_filter=relevance_filter,
            seo_filter=seo_filter,
            exclusion_config=exclusion_config,
            filter_order=[
                FilterType.DOMAIN,
                FilterType.URL_PATTERN,
                FilterType.CONTENT_TYPE,
                FilterType.SEO,
                FilterType.CONTENT_RELEVANCE
            ],
            parallel_processing=environment == 'production',
            cache_results=True,
            cache_ttl_seconds=3600 if environment == 'production' else 1800
        )

    def get_default_extraction_config(self, single_page: bool = False) -> ExtractionConfig:
        """Get default extraction configuration"""
        config = {
            'extract_text': True,
            'extract_metadata': True,
            'extract_links': not single_page,  # Don't extract links for single page
            'extract_images': False,
            'extract_tables': True,  # Useful for financial data
            'extract_forms': False,
            'output_format': OutputFormat.JSON,
            'custom_selectors': {
                'financial_data': 'table.financial, .financial-table, #financial-data',
                'executive_info': '.executive, .management, .leadership',
                'contact_info': '.contact, .investor-relations, .ir-contact'
            }
        }
        
        return ExtractionConfig(**config)
    
    def get_default_crawl_config(self, environment: str = 'production') -> CrawlConfig:
        """Get default crawl configuration for environment"""
        env_defaults = self._environment_defaults.get(environment, 
                                                     self._environment_defaults['production'])
        
        base_config = {
            'max_depth': 2,
            'max_urls': 1000,
            'strategy': CrawlStrategy.BEST_FIRST,
            'timeout_seconds': 3600,
            'request_timeout': 30,
            'user_agent': 'Mozilla/5.0 (compatible; DocumentSourcingBot/1.0; +https://example.com/bot)',
            'max_concurrent_requests': 5,
            'delay_between_requests': 1.0,
            'max_retries': 3,
            'retry_delay': 2.0
        }
        
        # Merge environment-specific overrides
        if 'crawl' in env_defaults:
            base_config.update(env_defaults['crawl'])
        
        # Add default filters and extraction config
        base_config['content_filters'] = self.get_default_content_filters(environment)
        base_config['extraction_config'] = self.get_default_extraction_config()
        base_config['filter_chain'] = self.get_default_filter_chain_config(environment)
        
        return CrawlConfig(**base_config)
    
    def get_default_deep_crawl_config(self, environment: str = 'production') -> DeepCrawlConfig:
        """Get default deep crawl configuration"""
        base_config = self.get_default_crawl_config(environment)
        
        deep_config = base_config.dict()
        deep_config.update({
            'include_external_domains': False,
            'follow_redirects': True,
            'respect_robots_txt': True,
            'allowed_domains': [],
            'blocked_domains': [
                'facebook.com', 'twitter.com', 'linkedin.com',  # Social media
                'google.com', 'bing.com', 'yahoo.com',  # Search engines
                'youtube.com', 'vimeo.com',  # Video platforms
                'amazon.com', 'ebay.com'  # E-commerce
            ]
        })
        
        env_defaults = self._environment_defaults.get(environment, {})
        if 'deep_crawl' in env_defaults:
            deep_config.update(env_defaults['deep_crawl'])
        
        return DeepCrawlConfig(**deep_config)
    
    def get_default_single_page_config(self, environment: str = 'production') -> SinglePageConfig:
        """Get default single page configuration"""
        config = {
            'extraction_config': self.get_default_extraction_config(single_page=True),
            'user_agent': 'Mozilla/5.0 (compatible; DocumentSourcingBot/1.0; +https://example.com/bot)',
            'timeout_seconds': 300,
            'follow_redirects': True
        }
        
        if environment == 'development':
            config['timeout_seconds'] = 120
        elif environment == 'testing':
            config['timeout_seconds'] = 60
        
        return SinglePageConfig(**config)
    
    def get_default_pdf_extraction_config(self, environment: str = 'production') -> PDFExtractionConfig:
        """Get default PDF extraction configuration"""
        config = {
            'extract_text': True,
            'extract_metadata': True,
            'extract_tables': True,  # Important for financial PDFs
            'extract_images': False,
            'page_range': None,  # Extract all pages by default
            'ocr_enabled': environment == 'production'  # Only enable OCR in production
        }
        
        return PDFExtractionConfig(**config)
    
    def get_default_schedule_config(self, frequency: str = 'daily') -> ScheduleConfig:
        """Get default schedule configuration"""
        return ScheduleConfig(
            enabled=False,  # Disabled by default
            frequency=ScheduleFrequency(frequency),
            start_time=None,
            start_date=None,
            end_date=None,
            timezone="UTC",
            max_retries=3,
            retry_delay_minutes=30
        )
    
    def get_default_notification_config(self) -> NotificationConfig:
        """Get default notification configuration"""
        return NotificationConfig(
            enabled=False,  # Disabled by default
            email_enabled=False,
            email_recipients=[],
            notify_on_success=False,
            notify_on_failure=True,
            notify_on_start=False,
            webhook_enabled=False,
            webhook_url=None,
            slack_enabled=False,
            slack_webhook_url=None
        )
    
    def get_default_job_metadata(self, created_by: str = None) -> JobMetadata:
        """Get default job metadata"""
        return JobMetadata(
            created_by=created_by,
            tags=[],
            category=None
        )

    def get_default_job_config(self, 
                              urls: List[str], 
                              job_name: str,
                              job_type: str = 'deep_crawl',
                              environment: str = 'production',
                              created_by: str = None) -> CrawlJobConfig:
        """Get default job configuration with scheduling support"""
        config = {
            'urls': urls,
            'job_name': job_name,
            'job_type': job_type,
            'description': f"Default {job_type} job for {len(urls)} URLs",
            'priority': JobPriority.NORMAL,
            'status': JobStatus.PENDING,
            'schedule': self.get_default_schedule_config(),
            'notifications': self.get_default_notification_config(),
            'metadata': self.get_default_job_metadata(created_by),
            'timeout_minutes': 60 if environment == 'production' else 30,
            'max_concurrent_executions': 1,
            'save_results': True,
            'result_retention_days': 30 if environment == 'production' else 7
        }
        
        # Add appropriate sub-configuration
        if job_type == 'single_page':
            config['single_page_config'] = self.get_default_single_page_config(environment)
        elif job_type == 'deep_crawl':
            config['deep_crawl_config'] = self.get_default_deep_crawl_config(environment)
        elif job_type == 'pdf_extraction':
            config['pdf_extraction_config'] = self.get_default_pdf_extraction_config(environment)
        
        return CrawlJobConfig(**config)
    
    def merge_configs(self, base_config: Dict[str, Any], override_config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge two configuration dictionaries with deep merging"""
        merged = copy.deepcopy(base_config)
        
        for key, value in override_config.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                # Recursively merge nested dictionaries
                merged[key] = self.merge_configs(merged[key], value)
            elif key in merged and isinstance(merged[key], list) and isinstance(value, list):
                # For lists, we'll replace entirely (could be made more sophisticated)
                merged[key] = value
            else:
                # Replace or add the value
                merged[key] = value
        
        return merged
    
    def load_user_defaults(self, config_path: Optional[str] = None) -> None:
        """Load user-specific defaults from file"""
        if config_path is None:
            config_path = Path.home() / '.ai_crawling_system' / 'defaults.json'
        else:
            config_path = Path(config_path)
        
        if config_path.exists():
            try:
                with open(config_path, 'r') as f:
                    self._user_defaults = json.load(f)
            except Exception as e:
                print(f"Warning: Could not load user defaults from {config_path}: {e}")
                self._user_defaults = {}
        else:
            self._user_defaults = {}
    
    def save_user_defaults(self, config_path: Optional[str] = None) -> None:
        """Save user-specific defaults to file"""
        if config_path is None:
            config_path = Path.home() / '.ai_crawling_system' / 'defaults.json'
        else:
            config_path = Path(config_path)
        
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(config_path, 'w') as f:
                json.dump(self._user_defaults, f, indent=2, default=str)
        except Exception as e:
            print(f"Warning: Could not save user defaults to {config_path}: {e}")
    
    def set_user_default(self, config_type: str, key: str, value: Any) -> None:
        """Set a user-specific default value"""
        if config_type not in self._user_defaults:
            self._user_defaults[config_type] = {}
        self._user_defaults[config_type][key] = value
    
    def get_user_default(self, config_type: str, key: str, default: Any = None) -> Any:
        """Get a user-specific default value"""
        return self._user_defaults.get(config_type, {}).get(key, default)
    
    def create_config_with_overrides(self, 
                                   config_type: str, 
                                   base_config: Dict[str, Any],
                                   user_overrides: Optional[Dict[str, Any]] = None,
                                   environment: str = 'production') -> Dict[str, Any]:
        """Create configuration with user and environment overrides"""
        # Start with base config
        final_config = copy.deepcopy(base_config)
        
        # Apply environment defaults
        env_defaults = self._environment_defaults.get(environment, {})
        if config_type in env_defaults:
            final_config = self.merge_configs(final_config, env_defaults[config_type])
        
        # Apply user defaults
        user_defaults = self._user_defaults.get(config_type, {})
        if user_defaults:
            final_config = self.merge_configs(final_config, user_defaults)
        
        # Apply user overrides
        if user_overrides:
            final_config = self.merge_configs(final_config, user_overrides)
        
        return final_config

# Global default configuration provider
default_config_provider = DefaultConfigurationProvider()

# Convenience functions for backward compatibility
def get_default_crawl_config(environment: str = 'production') -> CrawlConfig:
    """Get default crawl configuration"""
    return default_config_provider.get_default_crawl_config(environment)

def get_default_deep_crawl_config(environment: str = 'production') -> DeepCrawlConfig:
    """Get default deep crawl configuration"""
    return default_config_provider.get_default_deep_crawl_config(environment)

def get_default_single_page_config(environment: str = 'production') -> SinglePageConfig:
    """Get default single page configuration"""
    return default_config_provider.get_default_single_page_config(environment)

def get_default_pdf_extraction_config(environment: str = 'production') -> PDFExtractionConfig:
    """Get default PDF extraction configuration"""
    return default_config_provider.get_default_pdf_extraction_config(environment)

def get_default_job_config(urls: List[str], 
                          job_name: str,
                          job_type: str = 'deep_crawl',
                          environment: str = 'production',
                          created_by: str = None) -> CrawlJobConfig:
    """Get default job configuration"""
    return default_config_provider.get_default_job_config(urls, job_name, job_type, environment, created_by)

def merge_configurations(base_config: Dict[str, Any], 
                        override_config: Dict[str, Any]) -> Dict[str, Any]:
    """Merge two configurations"""
    return default_config_provider.merge_configs(base_config, override_config)