"""Configuration manager for centralized configuration access with validation."""

from typing import Dict, Any, Optional, Union
import json
import os
from pathlib import Path
import logging

from .settings import settings
from app.models.pydantic.crawl_models import (
    CrawlConfig, DeepCrawlConfig, SinglePageConfig, PDFExtractionConfig,
    CrawlJobConfig
)
from .crawling_config import (
    create_default_crawl_config, create_default_deep_crawl_config,
    create_default_single_page_config, create_default_pdf_extraction_config,
    create_default_job_config
)
from .defaults import default_config_provider, merge_configurations
from .llm_config import LLMConfig, FinancialExtractionConfig, get_default_llm_config, get_financial_extraction_config
from .validation import ValidationResult, validator, validate_config

logger = logging.getLogger(__name__)


class ConfigurationManager:
    """
    Centralized configuration manager for the AI crawling system.
    Handles loading, validation, and access to all configuration types with comprehensive error reporting.
    """
    
    def __init__(self, environment: str = 'production'):
        self.environment = environment
        self._crawl_config: Optional[CrawlConfig] = None
        self._deep_crawl_config: Optional[DeepCrawlConfig] = None
        self._single_page_config: Optional[SinglePageConfig] = None
        self._pdf_extraction_config: Optional[PDFExtractionConfig] = None
        self._llm_config: Optional[LLMConfig] = None
        self._financial_config: Optional[FinancialExtractionConfig] = None
        self._config_cache: Dict[str, Any] = {}
        self._validation_cache: Dict[str, ValidationResult] = {}
        
        # Load user defaults on initialization
        default_config_provider.load_user_defaults()
    
    def get_crawl_config(self) -> CrawlConfig:
        """Get crawl configuration, creating default if not set"""
        if self._crawl_config is None:
            self._crawl_config = create_default_crawl_config(self.environment)
        return self._crawl_config
    
    def set_crawl_config(self, config: Union[CrawlConfig, Dict[str, Any]]) -> ValidationResult:
        """Set crawl configuration with validation"""
        if isinstance(config, dict):
            validation_result = validator.validate_crawl_config(config)
            if validation_result.is_valid:
                self._crawl_config = CrawlConfig(**config)
            return validation_result
        else:
            self._crawl_config = config
            return ValidationResult(True, [], [], {})
    
    def get_deep_crawl_config(self) -> DeepCrawlConfig:
        """Get deep crawl configuration, creating default if not set"""
        if self._deep_crawl_config is None:
            self._deep_crawl_config = create_default_deep_crawl_config(self.environment)
        return self._deep_crawl_config
    
    def set_deep_crawl_config(self, config: Union[DeepCrawlConfig, Dict[str, Any]]) -> ValidationResult:
        """Set deep crawl configuration with validation"""
        if isinstance(config, dict):
            validation_result = validator.validate_deep_crawl_config(config)
            if validation_result.is_valid:
                self._deep_crawl_config = DeepCrawlConfig(**config)
            return validation_result
        else:
            self._deep_crawl_config = config
            return ValidationResult(True, [], [], {})
    
    def get_single_page_config(self) -> SinglePageConfig:
        """Get single page configuration, creating default if not set"""
        if self._single_page_config is None:
            self._single_page_config = create_default_single_page_config(self.environment)
        return self._single_page_config
    
    def set_single_page_config(self, config: Union[SinglePageConfig, Dict[str, Any]]) -> ValidationResult:
        """Set single page configuration with validation"""
        if isinstance(config, dict):
            validation_result = validator.validate_single_page_config(config)
            if validation_result.is_valid:
                self._single_page_config = SinglePageConfig(**config)
            return validation_result
        else:
            self._single_page_config = config
            return ValidationResult(True, [], [], {})
    
    def get_pdf_extraction_config(self) -> PDFExtractionConfig:
        """Get PDF extraction configuration, creating default if not set"""
        if self._pdf_extraction_config is None:
            self._pdf_extraction_config = create_default_pdf_extraction_config(self.environment)
        return self._pdf_extraction_config
    
    def set_pdf_extraction_config(self, config: Union[PDFExtractionConfig, Dict[str, Any]]) -> ValidationResult:
        """Set PDF extraction configuration with validation"""
        if isinstance(config, dict):
            validation_result = validator.validate_pdf_extraction_config(config)
            if validation_result.is_valid:
                self._pdf_extraction_config = PDFExtractionConfig(**config)
            return validation_result
        else:
            self._pdf_extraction_config = config
            return ValidationResult(True, [], [], {})
    
    # Backward compatibility
    def get_crawling_config(self) -> CrawlConfig:
        """Backward compatibility method"""
        return self.get_crawl_config()
    
    def set_crawling_config(self, config: Union[CrawlConfig, Dict[str, Any]]) -> ValidationResult:
        """Backward compatibility method"""
        return self.set_crawl_config(config)
    
    def get_llm_config(self) -> LLMConfig:
        """Get LLM configuration, creating default if not set"""
        if self._llm_config is None:
            self._llm_config = get_default_llm_config()
        return self._llm_config
    
    def set_llm_config(self, config: LLMConfig) -> None:
        """Set LLM configuration"""
        self._llm_config = config
    
    def get_financial_config(self) -> FinancialExtractionConfig:
        """Get financial extraction configuration, creating default if not set"""
        if self._financial_config is None:
            self._financial_config = get_financial_extraction_config()
        return self._financial_config
    
    def set_financial_config(self, config: FinancialExtractionConfig) -> None:
        """Set financial extraction configuration"""
        self._financial_config = config
    
    def load_config_from_file(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file"""
        config_file = Path(config_path)
        if not config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(config_file, 'r') as f:
            config_data = json.load(f)
        
        # Cache the loaded configuration
        self._config_cache[config_path] = config_data
        return config_data
    
    def save_config_to_file(self, config: Dict[str, Any], config_path: str) -> None:
        """Save configuration to JSON file"""
        config_file = Path(config_path)
        config_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2, default=str)
        
        # Update cache
        self._config_cache[config_path] = config
    
    def create_job_config(self, 
                         urls: list, 
                         job_type: str = "deep_crawl",
                         **kwargs) -> tuple[CrawlJobConfig, ValidationResult]:
        """Create a job configuration with validation"""
        job_config_data = {
            "urls": urls,
            "job_type": job_type,
            **kwargs
        }
        
        validation_result = validator.validate_job_config(job_config_data)
        
        if validation_result.is_valid:
            job_config = CrawlJobConfig(**job_config_data)
            return job_config, validation_result
        else:
            # Return a basic config even if validation fails, for error reporting
            try:
                job_config = CrawlJobConfig(**job_config_data)
            except Exception:
                job_config = create_default_job_config(urls, job_type, self.environment)
            return job_config, validation_result
    
    def validate_config(self, config_type: str, config_data: Dict[str, Any]) -> ValidationResult:
        """Validate configuration data with detailed error reporting"""
        cache_key = f"{config_type}:{hash(str(sorted(config_data.items())))}"
        
        # Check cache first
        if cache_key in self._validation_cache:
            return self._validation_cache[cache_key]
        
        try:
            validation_result = validate_config(config_type, config_data)
            
            # Cache the result
            self._validation_cache[cache_key] = validation_result
            
            # Log validation results
            if not validation_result.is_valid:
                logger.warning(f"Configuration validation failed for {config_type}: {validation_result.errors}")
            elif validation_result.warnings:
                logger.info(f"Configuration validation warnings for {config_type}: {validation_result.warnings}")
            
            return validation_result
            
        except Exception as e:
            logger.error(f"Unexpected error during {config_type} validation: {str(e)}")
            result = ValidationResult(False, [], [], {})
            result.add_general_error(f"Validation system error: {str(e)}")
            return result
    
    def validate_and_set_config(self, config_type: str, config_data: Dict[str, Any]) -> ValidationResult:
        """Validate and set configuration in one operation"""
        validation_result = self.validate_config(config_type, config_data)
        
        if validation_result.is_valid:
            if config_type in ["crawl", "crawling"]:
                self.set_crawl_config(config_data)
            elif config_type == "deep_crawl":
                self.set_deep_crawl_config(config_data)
            elif config_type == "single_page":
                self.set_single_page_config(config_data)
            elif config_type == "pdf_extraction":
                self.set_pdf_extraction_config(config_data)
            elif config_type == "llm":
                self.set_llm_config(LLMConfig(**config_data))
            elif config_type == "financial":
                self.set_financial_config(FinancialExtractionConfig(**config_data))
        
        return validation_result
    
    def get_config_schema(self, config_type: str) -> Dict[str, Any]:
        """Get JSON schema for a configuration type"""
        schema_map = {
            "crawl": CrawlConfig.schema(),
            "crawling": CrawlConfig.schema(),  # backward compatibility
            "deep_crawl": DeepCrawlConfig.schema(),
            "deep_crawling": DeepCrawlConfig.schema(),  # backward compatibility
            "single_page": SinglePageConfig.schema(),
            "pdf_extraction": PDFExtractionConfig.schema(),
            "llm": LLMConfig.schema(),
            "financial": FinancialExtractionConfig.schema(),
            "job": CrawlJobConfig.schema()
        }
        
        if config_type not in schema_map:
            raise ValueError(f"Unknown configuration type: {config_type}")
        
        return schema_map[config_type]
    
    def get_validation_summary(self) -> Dict[str, Any]:
        """Get summary of all cached validation results"""
        summary = {
            "total_validations": len(self._validation_cache),
            "valid_configs": sum(1 for result in self._validation_cache.values() if result.is_valid),
            "invalid_configs": sum(1 for result in self._validation_cache.values() if not result.is_valid),
            "configs_with_warnings": sum(1 for result in self._validation_cache.values() if result.warnings),
            "recent_errors": []
        }
        
        # Get recent errors for debugging
        for cache_key, result in list(self._validation_cache.items())[-10:]:
            if not result.is_valid:
                summary["recent_errors"].append({
                    "config": cache_key.split(':')[0],
                    "errors": result.errors[:3],  # First 3 errors
                    "field_errors": dict(list(result.field_errors.items())[:3])  # First 3 field errors
                })
        
        return summary
    
    def clear_validation_cache(self) -> None:
        """Clear validation cache"""
        self._validation_cache.clear()
    
    def reset_to_defaults(self) -> None:
        """Reset all configurations to defaults"""
        self._crawl_config = None
        self._deep_crawl_config = None
        self._single_page_config = None
        self._pdf_extraction_config = None
        self._llm_config = None
        self._financial_config = None
        self._config_cache.clear()
        self._validation_cache.clear()
    
    def export_config(self, config_type: str) -> Dict[str, Any]:
        """Export configuration as dictionary"""
        if config_type in ["crawl", "crawling"]:
            return self.get_crawl_config().dict()
        elif config_type == "deep_crawl":
            return self.get_deep_crawl_config().dict()
        elif config_type == "single_page":
            return self.get_single_page_config().dict()
        elif config_type == "pdf_extraction":
            return self.get_pdf_extraction_config().dict()
        elif config_type == "llm":
            return self.get_llm_config().dict()
        elif config_type == "financial":
            return self.get_financial_config().dict()
        else:
            raise ValueError(f"Unknown configuration type: {config_type}")
    
    def create_config_with_overrides(self, 
                                   config_type: str,
                                   user_overrides: Optional[Dict[str, Any]] = None) -> Union[CrawlConfig, DeepCrawlConfig, SinglePageConfig, PDFExtractionConfig]:
        """Create configuration with user overrides merged with defaults"""
        # Get base default configuration
        if config_type in ["crawl", "crawling"]:
            base_config = self.get_crawl_config().dict()
        elif config_type == "deep_crawl":
            base_config = self.get_deep_crawl_config().dict()
        elif config_type == "single_page":
            base_config = self.get_single_page_config().dict()
        elif config_type == "pdf_extraction":
            base_config = self.get_pdf_extraction_config().dict()
        else:
            raise ValueError(f"Unknown configuration type: {config_type}")
        
        # Apply user overrides using the defaults provider
        final_config = default_config_provider.create_config_with_overrides(
            config_type, base_config, user_overrides, self.environment
        )
        
        # Create and return the appropriate configuration object
        if config_type in ["crawl", "crawling"]:
            return CrawlConfig(**final_config)
        elif config_type == "deep_crawl":
            return DeepCrawlConfig(**final_config)
        elif config_type == "single_page":
            return SinglePageConfig(**final_config)
        elif config_type == "pdf_extraction":
            return PDFExtractionConfig(**final_config)
    
    def merge_user_config(self, config_type: str, user_config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge user configuration with defaults"""
        base_config = self.export_config(config_type)
        return merge_configurations(base_config, user_config)
    
    def set_user_default(self, config_type: str, key: str, value: Any) -> None:
        """Set a user-specific default value"""
        default_config_provider.set_user_default(config_type, key, value)
    
    def get_user_default(self, config_type: str, key: str, default: Any = None) -> Any:
        """Get a user-specific default value"""
        return default_config_provider.get_user_default(config_type, key, default)
    
    def save_user_defaults(self) -> None:
        """Save user defaults to file"""
        default_config_provider.save_user_defaults()
    
    def set_environment(self, environment: str) -> None:
        """Change the environment and reset configurations"""
        self.environment = environment
        # Reset configurations to pick up new environment defaults
        self._crawl_config = None
        self._deep_crawl_config = None
        self._single_page_config = None
        self._pdf_extraction_config = None


# Global configuration manager instance
config_manager = ConfigurationManager()