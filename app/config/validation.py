# Configuration validation system
from typing import Dict, List, Any, Optional, Union, Tuple
from pydantic import ValidationError
from dataclasses import dataclass
import re
from urllib.parse import urlparse

from app.models.pydantic.crawl_models import (
    CrawlConfig, DeepCrawlConfig, SinglePageConfig, 
    PDFExtractionConfig, CrawlJobConfig, ContentFilters, 
    ExtractionConfig, CrawlStrategy, OutputFormat,
    FilterChainConfig, URLPatternFilter, DomainFilter,
    ContentTypeFilter, ContentRelevanceFilter, SEOFilter, 
    ExclusionConfig, FilterType
)

@dataclass
class ValidationResult:
    """Result of configuration validation"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    field_errors: Dict[str, List[str]]
    
    def add_error(self, field: str, message: str):
        """Add a field-specific error"""
        if field not in self.field_errors:
            self.field_errors[field] = []
        self.field_errors[field].append(message)
        self.errors.append(f"{field}: {message}")
        self.is_valid = False
    
    def add_warning(self, message: str):
        """Add a warning message"""
        self.warnings.append(message)
    
    def add_general_error(self, message: str):
        """Add a general error"""
        self.errors.append(message)
        self.is_valid = False

class ConfigurationValidator:
    """Comprehensive configuration validation system"""
    
    def __init__(self):
        self.max_url_length = 2048
        self.max_pattern_length = 500
        self.max_keyword_length = 100
        self.max_keywords_count = 100
        self.max_patterns_count = 50
    
    def validate_crawl_config(self, config_data: Dict[str, Any]) -> ValidationResult:
        """Validate CrawlConfig with detailed error reporting"""
        result = ValidationResult(
            is_valid=True, 
            errors=[], 
            warnings=[], 
            field_errors={}
        )
        
        try:
            # First try Pydantic validation
            config = CrawlConfig(**config_data)
            
            # Additional custom validations
            self._validate_crawl_strategy_consistency(config, result)
            self._validate_performance_settings(config, result)
            self._validate_content_filters_logic(config.content_filters, result)
            
            # Validate FilterChain configuration
            if config.filter_chain.enabled:
                filter_result = self.validate_filter_chain_config(config.filter_chain.dict())
                self._merge_results(result, filter_result, "filter_chain")
            self._validate_filter_chain_config(config.filter_chain, result)
            
        except ValidationError as e:
            self._process_pydantic_errors(e, result)
        except Exception as e:
            result.add_general_error(f"Unexpected validation error: {str(e)}")
        
        return result
    
    def validate_deep_crawl_config(self, config_data: Dict[str, Any]) -> ValidationResult:
        """Validate DeepCrawlConfig with additional deep crawl checks"""
        result = ValidationResult(
            is_valid=True, 
            errors=[], 
            warnings=[], 
            field_errors={}
        )
        
        try:
            config = DeepCrawlConfig(**config_data)
            
            # Base validation
            base_result = self.validate_crawl_config(config_data)
            result.errors.extend(base_result.errors)
            result.warnings.extend(base_result.warnings)
            result.field_errors.update(base_result.field_errors)
            result.is_valid = result.is_valid and base_result.is_valid
            
            # Deep crawl specific validations
            self._validate_domain_settings(config, result)
            self._validate_crawl_depth_strategy(config, result)
            
        except ValidationError as e:
            self._process_pydantic_errors(e, result)
        except Exception as e:
            result.add_general_error(f"Unexpected validation error: {str(e)}")
        
        return result
    
    def validate_single_page_config(self, config_data: Dict[str, Any]) -> ValidationResult:
        """Validate SinglePageConfig"""
        result = ValidationResult(
            is_valid=True, 
            errors=[], 
            warnings=[], 
            field_errors={}
        )
        
        try:
            config = SinglePageConfig(**config_data)
            
            # Single page specific validations
            if config.timeout_seconds > 1800:
                result.add_warning("Single page timeout over 30 minutes may be excessive")
            
            self._validate_extraction_config(config.extraction_config, result, single_page=True)
            
        except ValidationError as e:
            self._process_pydantic_errors(e, result)
        except Exception as e:
            result.add_general_error(f"Unexpected validation error: {str(e)}")
        
        return result
    
    def validate_pdf_extraction_config(self, config_data: Dict[str, Any]) -> ValidationResult:
        """Validate PDFExtractionConfig"""
        result = ValidationResult(
            is_valid=True, 
            errors=[], 
            warnings=[], 
            field_errors={}
        )
        
        try:
            config = PDFExtractionConfig(**config_data)
            
            # PDF specific validations
            if not any([config.extract_text, config.extract_metadata, 
                       config.extract_tables, config.extract_images]):
                result.add_error("pdf_extraction", "At least one extraction option must be enabled")
            
            if config.ocr_enabled and not config.extract_text:
                result.add_warning("OCR enabled but text extraction disabled")
            
        except ValidationError as e:
            self._process_pydantic_errors(e, result)
        except Exception as e:
            result.add_general_error(f"Unexpected validation error: {str(e)}")
        
        return result
    
    def validate_job_config(self, config_data: Dict[str, Any]) -> ValidationResult:
        """Validate complete CrawlJobConfig"""
        result = ValidationResult(
            is_valid=True, 
            errors=[], 
            warnings=[], 
            field_errors={}
        )
        
        try:
            config = CrawlJobConfig(**config_data)
            
            # Validate URLs
            self._validate_urls(config.urls, result)
            
            # Validate job-specific configurations
            if config.job_type == 'single_page' and config.single_page_config:
                single_result = self.validate_single_page_config(
                    config.single_page_config.dict()
                )
                self._merge_results(result, single_result, "single_page_config")
            
            elif config.job_type == 'deep_crawl' and config.deep_crawl_config:
                deep_result = self.validate_deep_crawl_config(
                    config.deep_crawl_config.dict()
                )
                self._merge_results(result, deep_result, "deep_crawl_config")
            
            elif config.job_type == 'pdf_extraction' and config.pdf_extraction_config:
                pdf_result = self.validate_pdf_extraction_config(
                    config.pdf_extraction_config.dict()
                )
                self._merge_results(result, pdf_result, "pdf_extraction_config")
            
            # Cross-validation checks
            self._validate_job_consistency(config, result)
            
        except ValidationError as e:
            self._process_pydantic_errors(e, result)
        except Exception as e:
            result.add_general_error(f"Unexpected validation error: {str(e)}")
        
        return result
    
    def validate_filter_chain_config(self, config_data: Dict[str, Any]) -> ValidationResult:
        """Validate FilterChainConfig with comprehensive checks"""
        result = ValidationResult(
            is_valid=True, 
            errors=[], 
            warnings=[], 
            field_errors={}
        )
        
        try:
            config = FilterChainConfig(**config_data)
            
            # Validate individual filter configurations
            self._validate_url_pattern_filter(config.url_pattern_filter, result)
            self._validate_domain_filter(config.domain_filter, result)
            self._validate_content_type_filter(config.content_type_filter, result)
            self._validate_content_relevance_filter(config.content_relevance_filter, result)
            self._validate_seo_filter(config.seo_filter, result)
            self._validate_exclusion_config(config.exclusion_config, result)
            
            # Validate filter order and consistency
            self._validate_filter_order(config, result)
            
        except ValidationError as e:
            self._process_pydantic_errors(e, result)
        except Exception as e:
            result.add_general_error(f"Unexpected validation error: {str(e)}")
        
        return result
    
    def _validate_url_pattern_filter(self, filter_config: URLPatternFilter, result: ValidationResult):
        """Validate URL pattern filter configuration"""
        if not filter_config.enabled:
            return
        
        # Check for conflicting patterns
        include_set = set(filter_config.include_patterns)
        exclude_set = set(filter_config.exclude_patterns)
        conflicts = include_set.intersection(exclude_set)
        
        if conflicts:
            result.add_error(
                "url_pattern_filter", 
                f"Same patterns in both include and exclude: {list(conflicts)}"
            )
        
        # Validate pattern limits
        if len(filter_config.include_patterns) > 50:
            result.add_warning("Large number of include patterns may impact performance")
        
        if len(filter_config.exclude_patterns) > 50:
            result.add_warning("Large number of exclude patterns may impact performance")
    
    def _validate_domain_filter(self, filter_config: DomainFilter, result: ValidationResult):
        """Validate domain filter configuration"""
        if not filter_config.enabled:
            return
        
        # Check for domain conflicts
        include_set = set(filter_config.include_domains)
        exclude_set = set(filter_config.exclude_domains)
        conflicts = include_set.intersection(exclude_set)
        
        if conflicts:
            result.add_error(
                "domain_filter", 
                f"Domains in both include and exclude lists: {list(conflicts)}"
            )
        
        # Check social media blocking consistency
        if filter_config.block_social_media:
            social_in_include = include_set.intersection(set(filter_config.social_media_domains))
            if social_in_include:
                result.add_warning(
                    f"Social media domains in include list but social media blocking enabled: {list(social_in_include)}"
                )
    
    def _validate_content_type_filter(self, filter_config: ContentTypeFilter, result: ValidationResult):
        """Validate content type filter configuration"""
        if not filter_config.enabled:
            return
        
        # Check for conflicting content types
        for allowed in filter_config.allowed_types:
            for blocked in filter_config.blocked_types:
                if allowed == blocked:
                    result.add_error(
                        "content_type_filter",
                        f"Same content type in both allowed and blocked: {allowed}"
                    )
        
        # Validate size limits
        if filter_config.max_size_mb > 100:
            result.add_warning("Large maximum file size may impact performance and storage")
    
    def _validate_content_relevance_filter(self, filter_config: ContentRelevanceFilter, result: ValidationResult):
        """Validate content relevance filter configuration"""
        if not filter_config.enabled:
            return
        
        # Check if query or keywords are provided
        if not filter_config.query_text and not filter_config.keywords:
            result.add_error(
                "content_relevance_filter",
                "Either query_text or keywords must be provided when relevance filtering is enabled"
            )
        
        # Validate keyword limits
        total_keywords = len(filter_config.keywords) + len(filter_config.priority_keywords)
        if total_keywords > 100:
            result.add_warning("Large number of keywords may impact performance")
        
        # Check semantic search requirements
        if filter_config.use_semantic_search and not filter_config.query_text:
            result.add_warning("Semantic search enabled but no query text provided")
    
    def _validate_seo_filter(self, filter_config: SEOFilter, result: ValidationResult):
        """Validate SEO filter configuration"""
        if not filter_config.enabled:
            return
        
        # Validate word count consistency
        if filter_config.max_word_count and filter_config.min_word_count > filter_config.max_word_count:
            result.add_error(
                "seo_filter",
                "min_word_count cannot be greater than max_word_count"
            )
        
        # Check for reasonable word count limits
        if filter_config.min_word_count > 1000:
            result.add_warning("High minimum word count may exclude valid content")
    
    def _validate_exclusion_config(self, exclusion_config: ExclusionConfig, result: ValidationResult):
        """Validate exclusion configuration"""
        if not exclusion_config.enabled:
            return
        
        # Validate word count consistency
        if exclusion_config.max_word_count and exclusion_config.min_word_count > exclusion_config.max_word_count:
            result.add_error(
                "exclusion_config",
                "min_word_count cannot be greater than max_word_count"
            )
        
        # Check for reasonable exclusion limits
        if len(exclusion_config.excluded_tags) > 20:
            result.add_warning("Large number of excluded tags may over-filter content")
        
        if len(exclusion_config.excluded_classes) > 50:
            result.add_warning("Large number of excluded classes may impact performance")
        
        # Validate image size limits
        if exclusion_config.max_image_size_mb > 20:
            result.add_warning("High image size limit may impact performance")
    
    def _validate_filter_order(self, config: FilterChainConfig, result: ValidationResult):
        """Validate filter execution order"""
        if len(config.filter_order) != len(set(config.filter_order)):
            result.add_error(
                "filter_order",
                "Duplicate filters in filter execution order"
            )
        
        # Recommend optimal order
        optimal_order = [FilterType.DOMAIN, FilterType.URL_PATTERN, FilterType.CONTENT_TYPE, FilterType.SEO, FilterType.CONTENT_RELEVANCE]
        if config.filter_order != optimal_order:
            result.add_warning(
                f"Consider using optimal filter order for better performance: {[f.value for f in optimal_order]}"
            )
    
    def _validate_crawl_strategy_consistency(self, config: CrawlConfig, result: ValidationResult):
        """Validate crawl strategy settings consistency"""
        if config.strategy == CrawlStrategy.ADAPTIVE and config.max_depth > 5:
            result.add_warning("Adaptive strategy with high depth may be inefficient")
        
        if config.strategy == CrawlStrategy.BREADTH_FIRST and config.max_urls < config.max_depth * 10:
            result.add_warning("Breadth-first strategy may hit URL limit before exploring depth")
    
    def _validate_performance_settings(self, config: CrawlConfig, result: ValidationResult):
        """Validate performance-related settings"""
        if config.max_concurrent_requests > 10 and config.delay_between_requests < 1.0:
            result.add_warning("High concurrency with low delay may overwhelm target servers")
        
        if config.timeout_seconds < config.max_urls * 2:
            result.add_warning("Timeout may be too short for the number of URLs to crawl")
        
        if config.max_retries > 5:
            result.add_warning("High retry count may significantly slow down crawling")
    
    def _validate_content_filters_logic(self, filters: ContentFilters, result: ValidationResult):
        """Validate content filters for logical consistency"""
        # Check for conflicting patterns
        for include_pattern in filters.url_include_patterns:
            for exclude_pattern in filters.url_exclude_patterns:
                if include_pattern == exclude_pattern:
                    result.add_error(
                        "content_filters", 
                        f"Same pattern in both include and exclude: {include_pattern}"
                    )
        
        # Check for reasonable limits
        if len(filters.url_include_patterns) > self.max_patterns_count:
            result.add_error(
                "content_filters.url_include_patterns", 
                f"Too many include patterns (max {self.max_patterns_count})"
            )
        
        if len(filters.keywords) > self.max_keywords_count:
            result.add_error(
                "content_filters.keywords", 
                f"Too many keywords (max {self.max_keywords_count})"
            )
        
        # Validate keyword lengths
        for keyword in filters.keywords + filters.priority_keywords:
            if len(keyword) > self.max_keyword_length:
                result.add_error(
                    "content_filters.keywords", 
                    f"Keyword too long: {keyword[:50]}..."
                )
    
    def _validate_domain_settings(self, config: DeepCrawlConfig, result: ValidationResult):
        """Validate domain-related settings"""
        if config.include_external_domains and not config.allowed_domains:
            result.add_warning("External domains allowed but no specific domains configured")
        
        # Check for domain conflicts
        allowed_set = set(config.allowed_domains)
        blocked_set = set(config.blocked_domains)
        conflicts = allowed_set.intersection(blocked_set)
        
        if conflicts:
            result.add_error(
                "domain_settings", 
                f"Domains in both allowed and blocked lists: {list(conflicts)}"
            )
    
    def _validate_crawl_depth_strategy(self, config: DeepCrawlConfig, result: ValidationResult):
        """Validate depth and strategy combination"""
        if config.max_depth > 3 and not config.include_external_domains:
            result.add_warning("Deep crawling (>3 levels) on single domain may find limited content")
        
        if config.strategy == CrawlStrategy.DEPTH_FIRST and config.max_depth > 5:
            result.add_warning("Depth-first strategy with high depth may get stuck in deep paths")
    
    def _validate_extraction_config(self, config: ExtractionConfig, result: ValidationResult, single_page: bool = False):
        """Validate extraction configuration"""
        if single_page and config.extract_links:
            result.add_warning("Link extraction enabled for single page crawling")
        
        if len(config.custom_selectors) > 20:
            result.add_warning("Large number of custom selectors may impact performance")
    
    def _validate_urls(self, urls: List[str], result: ValidationResult):
        """Validate URL list"""
        if len(urls) > 1000:
            result.add_error("urls", "Too many URLs (max 1000)")
        
        unique_urls = set()
        for i, url in enumerate(urls):
            if len(url) > self.max_url_length:
                result.add_error("urls", f"URL {i+1} too long (max {self.max_url_length} chars)")
            
            if url in unique_urls:
                result.add_warning(f"Duplicate URL found: {url}")
            unique_urls.add(url)
            
            # Validate URL accessibility
            parsed = urlparse(url)
            if parsed.scheme not in ['http', 'https']:
                result.add_error("urls", f"Unsupported scheme in URL {i+1}: {parsed.scheme}")
    
    def _validate_job_consistency(self, config: CrawlJobConfig, result: ValidationResult):
        """Validate job configuration consistency"""
        if config.job_type == 'single_page' and len(config.urls) > 10:
            result.add_warning("Many URLs for single page job - consider deep crawl instead")
        
        if config.priority < 3 and config.job_type == 'pdf_extraction':
            result.add_warning("High priority for PDF extraction job may impact system performance")
    
    def _process_pydantic_errors(self, error: ValidationError, result: ValidationResult):
        """Process Pydantic validation errors into our format"""
        for err in error.errors():
            field_path = '.'.join(str(loc) for loc in err['loc'])
            message = err['msg']
            error_type = err['type']
            
            # Enhance error messages
            if error_type == 'value_error.number.not_ge':
                message = f"Value must be greater than or equal to {err.get('ctx', {}).get('limit_value', 'minimum')}"
            elif error_type == 'value_error.number.not_le':
                message = f"Value must be less than or equal to {err.get('ctx', {}).get('limit_value', 'maximum')}"
            
            result.add_error(field_path, message)
    
    def _validate_filter_chain_config(self, filter_chain: FilterChainConfig, result: ValidationResult):
        """Validate FilterChain configuration"""
        if not filter_chain.enabled:
            return
        
        # Validate URL pattern filter
        if filter_chain.url_pattern_filter.enabled:
            self._validate_url_pattern_filter(filter_chain.url_pattern_filter, result)
        
        # Validate domain filter
        if filter_chain.domain_filter.enabled:
            self._validate_domain_filter(filter_chain.domain_filter, result)
        
        # Validate content type filter
        if filter_chain.content_type_filter.enabled:
            self._validate_content_type_filter(filter_chain.content_type_filter, result)
        
        # Validate content relevance filter
        if filter_chain.content_relevance_filter.enabled:
            self._validate_content_relevance_filter(filter_chain.content_relevance_filter, result)
        
        # Validate SEO filter
        if filter_chain.seo_filter.enabled:
            self._validate_seo_filter(filter_chain.seo_filter, result)
        
        # Validate exclusion config
        if filter_chain.exclusion_config.enabled:
            self._validate_exclusion_config(filter_chain.exclusion_config, result)
        
        # Validate filter order
        if len(filter_chain.filter_order) == 0:
            result.add_warning("No filters specified in filter_order")
        
        # Check for performance implications
        if filter_chain.parallel_processing and len(filter_chain.filter_order) < 2:
            result.add_warning("Parallel processing enabled but only one filter specified")
    
    def _validate_url_pattern_filter(self, url_filter: URLPatternFilter, result: ValidationResult):
        """Validate URL pattern filter configuration"""
        if len(url_filter.include_patterns) > 50:
            result.add_error("filter_chain.url_pattern_filter", "Too many include patterns (max 50)")
        
        if len(url_filter.exclude_patterns) > 50:
            result.add_error("filter_chain.url_pattern_filter", "Too many exclude patterns (max 50)")
        
        # Check for conflicting patterns
        include_set = set(url_filter.include_patterns)
        exclude_set = set(url_filter.exclude_patterns)
        conflicts = include_set.intersection(exclude_set)
        if conflicts:
            result.add_error(
                "filter_chain.url_pattern_filter",
                f"Conflicting patterns in include and exclude: {list(conflicts)}"
            )
    
    def _validate_domain_filter(self, domain_filter: DomainFilter, result: ValidationResult):
        """Validate domain filter configuration"""
        if domain_filter.include_domains and domain_filter.exclude_domains:
            include_set = set(domain_filter.include_domains)
            exclude_set = set(domain_filter.exclude_domains)
            conflicts = include_set.intersection(exclude_set)
            if conflicts:
                result.add_error(
                    "filter_chain.domain_filter",
                    f"Domains in both include and exclude lists: {list(conflicts)}"
                )
        
        if len(domain_filter.include_domains) > 100:
            result.add_warning("Large number of included domains may impact performance")
        
        if len(domain_filter.exclude_domains) > 100:
            result.add_warning("Large number of excluded domains may impact performance")
    
    def _validate_content_type_filter(self, content_filter: ContentTypeFilter, result: ValidationResult):
        """Validate content type filter configuration"""
        if not content_filter.allowed_types:
            result.add_error("filter_chain.content_type_filter", "No allowed content types specified")
        
        if content_filter.max_size_mb > 100:
            result.add_warning("Large max_size_mb may consume significant memory")
        
        # Check for conflicting types
        for allowed in content_filter.allowed_types:
            for blocked in content_filter.blocked_types:
                if allowed == blocked or (blocked.endswith('*') and allowed.startswith(blocked[:-1])):
                    result.add_error(
                        "filter_chain.content_type_filter",
                        f"Content type '{allowed}' is both allowed and blocked"
                    )
    
    def _validate_content_relevance_filter(self, relevance_filter: ContentRelevanceFilter, result: ValidationResult):
        """Validate content relevance filter configuration"""
        if not relevance_filter.query_text and not relevance_filter.keywords:
            result.add_error(
                "filter_chain.content_relevance_filter",
                "Either query_text or keywords must be provided"
            )
        
        if len(relevance_filter.keywords) > 100:
            result.add_warning("Large number of keywords may impact performance")
        
        if relevance_filter.use_semantic_search and not relevance_filter.query_text:
            result.add_warning("Semantic search enabled but no query_text provided")
    
    def _validate_seo_filter(self, seo_filter: SEOFilter, result: ValidationResult):
        """Validate SEO filter configuration"""
        if seo_filter.max_word_count and seo_filter.min_word_count > seo_filter.max_word_count:
            result.add_error(
                "filter_chain.seo_filter",
                "min_word_count cannot be greater than max_word_count"
            )
        
        if seo_filter.min_word_count > 10000:
            result.add_warning("Very high min_word_count may exclude most content")
        
        if seo_filter.language_filter and len(seo_filter.language_filter) != 2:
            result.add_error(
                "filter_chain.seo_filter",
                "language_filter must be a 2-character language code (e.g., 'en', 'es')"
            )
    
    def _validate_exclusion_config(self, exclusion_config: ExclusionConfig, result: ValidationResult):
        """Validate exclusion configuration"""
        if exclusion_config.max_word_count and exclusion_config.min_word_count > exclusion_config.max_word_count:
            result.add_error(
                "filter_chain.exclusion_config",
                "min_word_count cannot be greater than max_word_count"
            )
        
        if len(exclusion_config.excluded_tags) > 50:
            result.add_warning("Large number of excluded tags may impact performance")
        
        if exclusion_config.max_image_size_mb > 50:
            result.add_warning("Large max_image_size_mb may consume significant bandwidth")
        
        # Validate social link patterns
        for pattern in exclusion_config.social_link_patterns:
            try:
                re.compile(pattern)
            except re.error as e:
                result.add_error(
                    "filter_chain.exclusion_config",
                    f"Invalid social link pattern '{pattern}': {str(e)}"
                )

    def _merge_results(self, main_result: ValidationResult, sub_result: ValidationResult, prefix: str):
        """Merge sub-validation results into main result"""
        main_result.is_valid = main_result.is_valid and sub_result.is_valid
        
        # Add prefixed errors
        for error in sub_result.errors:
            main_result.errors.append(f"{prefix}.{error}")
        
        for warning in sub_result.warnings:
            main_result.warnings.append(f"{prefix}.{warning}")
        
        # Add prefixed field errors
        for field, field_errors in sub_result.field_errors.items():
            prefixed_field = f"{prefix}.{field}"
            if prefixed_field not in main_result.field_errors:
                main_result.field_errors[prefixed_field] = []
            main_result.field_errors[prefixed_field].extend(field_errors)

# Global validator instance
validator = ConfigurationValidator()

def validate_config(config_type: str, config_data: Dict[str, Any]) -> ValidationResult:
    """Convenience function for validating configurations"""
    if config_type == 'crawl':
        return validator.validate_crawl_config(config_data)
    elif config_type == 'deep_crawl':
        return validator.validate_deep_crawl_config(config_data)
    elif config_type == 'single_page':
        return validator.validate_single_page_config(config_data)
    elif config_type == 'pdf_extraction':
        return validator.validate_pdf_extraction_config(config_data)
    elif config_type == 'job':
        return validator.validate_job_config(config_data)
    elif config_type == 'filter_chain':
        return validator.validate_filter_chain_config(config_data)
    else:
        result = ValidationResult(False, [], [], {})
        result.add_general_error(f"Unknown configuration type: {config_type}")
        return result