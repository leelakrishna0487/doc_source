# LLM Configuration Generator Service - Enhanced with Clean Architecture
from typing import Dict, Any, List, Optional, Union
from pydantic import BaseModel, Field
from datetime import datetime
import logging
import json

from app.config.llm_config import LLMConfig
from app.utils.logger import get_logger
from app.services.config_generation_service import (
    ConfigGenerationService, 
    ConfigGenerationRequest, 
    ConfigGenerationResult
)
from app.models.pydantic.config_models import CompleteConfiguration
from app.models.pydantic.crawl_models import CrawlConfig


logger = get_logger(__name__)


class LLMConfigGenerator:
    """
    Enhanced LLM Configuration Generator with clean architecture.
    
    This service provides backward compatibility while leveraging the new
    Pydantic AI-based configuration generation system.
    """
    
    def __init__(self, llm_config: Optional[LLMConfig] = None):
        self.llm_config = llm_config or LLMConfig()
        
        # Initialize the new clean service
        self.config_service = ConfigGenerationService()
        
        logger.info("LLM Configuration Generator initialized with clean architecture")
    
    async def generate_from_description(
        self, 
        task_description: str, 
        user_feedback: str = "",
        target_urls: Optional[List[str]] = None,
        max_urls: int = 1000
    ) -> Dict[str, Any]:
        """
        Generate crawling configuration from natural language description.
        
        Args:
            task_description: Natural language description of the crawling task
            user_feedback: Additional user feedback or requirements
            target_urls: Specific URLs to start crawling from
            max_urls: Maximum number of URLs to crawl
            
        Returns:
            Dictionary containing the generated configuration
        """
        try:
            logger.info(f"Generating configuration from description: {task_description[:100]}...")
            
            # Create request for the new service
            request = ConfigGenerationRequest(
                task_description=task_description,
                user_feedback=user_feedback,
                target_urls=target_urls,
                max_urls=max_urls
            )
            
            # Generate configuration using the new service
            result = await self.config_service.generate_configuration(request)
            
            if not result.success:
                raise Exception(result.error_message)
            
            # Convert to legacy format for backward compatibility
            legacy_config = self._convert_to_legacy_format(result.configuration)
            
            logger.info("Configuration generated successfully")
            return legacy_config
            
        except Exception as e:
            logger.error(f"Configuration generation failed: {str(e)}", exc_info=True)
            raise
    
    async def analyze_task_only(self, task_description: str, user_feedback: str = "") -> Dict[str, Any]:
        """
        Analyze task without generating full configuration.
        
        Args:
            task_description: Natural language description of the task
            user_feedback: Additional context or feedback
            
        Returns:
            Dictionary containing task analysis results
        """
        try:
            logger.info(f"Analyzing task: {task_description[:100]}...")
            
            result = await self.config_service.analyze_task_only(task_description, user_feedback)
            
            # Convert to legacy format
            legacy_analysis = {
                "task_type": result.task_type.value,
                "confidence_score": result.confidence_score,
                "keywords": result.keywords,
                "priority_keywords": result.priority_keywords,
                "target_domains": result.target_domains,
                "url_patterns": result.url_patterns,
                "content_types": result.content_types,
                "crawl_strategy": result.crawl_strategy.value,
                "crawl_depth": result.crawl_depth,
                "reasoning": result.reasoning,
                "complexity_score": result.complexity_score,
                "estimated_time_minutes": result.estimated_time_minutes
            }
            
            logger.info("Task analysis completed successfully")
            return legacy_analysis
            
        except Exception as e:
            logger.error(f"Task analysis failed: {str(e)}", exc_info=True)
            raise
    
    def get_available_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Get available task patterns for reference."""
        return self.config_service.get_available_task_patterns()
    
    def add_custom_pattern(self, name: str, pattern: Dict[str, Any]) -> bool:
        """Add a custom task pattern."""
        return self.config_service.add_task_pattern(name, pattern)
    
    def _convert_to_legacy_format(self, config: CompleteConfiguration) -> Dict[str, Any]:
        """Convert new configuration format to legacy format for backward compatibility."""
        
        # Convert task analysis
        task_analysis = {
            "task_type": config.task_analysis.task_type.value,
            "confidence_score": config.task_analysis.confidence_score,
            "keywords": config.task_analysis.keywords,
            "priority_keywords": config.task_analysis.priority_keywords,
            "target_domains": config.task_analysis.target_domains,
            "url_patterns": config.task_analysis.url_patterns,
            "content_types": config.task_analysis.content_types,
            "crawl_strategy": config.task_analysis.crawl_strategy.value,
            "crawl_depth": config.task_analysis.crawl_depth,
            "reasoning": config.task_analysis.reasoning
        }
        
        # Convert output schema
        output_schema = {
            "schema_name": f"{config.task_analysis.task_type.value}_extraction",
            "format": config.output_schema.format,
            "description": config.output_schema.reasoning,
            "fields": []
        }
        
        for field in config.output_schema.fields:
            output_schema["fields"].append({
                "name": field.name,
                "field_type": field.field_type.value,
                "description": field.description,
                "required": field.required,
                "example_values": field.examples
            })
        
        # Convert crawl config to legacy CrawlConfig format
        crawl_config_dict = {
            "url_patterns": config.crawl_config.url_patterns,
            "depth": config.crawl_config.depth,
            "max_urls": config.crawl_config.max_urls,
            "crawl_strategy": config.crawl_config.crawl_strategy.value,
            "content_filters": {
                "url_include_patterns": config.crawl_config.content_filters.url_include_patterns,
                "url_exclude_patterns": config.crawl_config.content_filters.url_exclude_patterns,
                "content_types": config.crawl_config.content_filters.content_types,
                "keywords": config.crawl_config.content_filters.keywords,
                "priority_keywords": config.crawl_config.content_filters.priority_keywords,
                "max_file_size_mb": config.crawl_config.content_filters.max_file_size_mb
            },
            "extraction_config": {
                "extract_text": config.crawl_config.extraction_config.extract_text,
                "extract_metadata": config.crawl_config.extraction_config.extract_metadata,
                "extract_links": config.crawl_config.extraction_config.extract_links,
                "output_format": config.crawl_config.extraction_config.output_format
            },
            "timeout_seconds": config.crawl_config.timeout_seconds,
            "target_domains": config.crawl_config.target_domains
        }
        
        # Add target URLs if present
        if config.crawl_config.target_urls:
            crawl_config_dict["target_urls"] = config.crawl_config.target_urls
        
        # Create legacy format response
        legacy_config = {
            "task_analysis": task_analysis,
            "output_schema": output_schema,
            "crawl_config": crawl_config_dict,
            "quality_assessment": {
                "quality_score": config.quality_assessment.quality_score,
                "quality_percentage": config.quality_assessment.quality_percentage,
                "quality_level": config.quality_assessment.quality_level.value,
                "issues": config.quality_assessment.issues,
                "strengths": config.quality_assessment.strengths,
                "overall_assessment": config.quality_assessment.overall_assessment
            },
            "user_instructions": config.user_instructions,
            "generated_at": config.generated_at.isoformat(),
            "version": config.version,
            
            # Legacy fields for backward compatibility
            "config_file_content": self._generate_config_file_content(crawl_config_dict, output_schema),
            "instructions": config.user_instructions
        }
        
        return legacy_config
    
    def _generate_config_file_content(self, crawl_config: Dict[str, Any], output_schema: Dict[str, Any]) -> str:
        """Generate editable configuration file content."""
        
        config_content = {
            "crawl_config": crawl_config,
            "output_schema": output_schema,
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "generator_version": "2.0.0",
                "description": "Generated crawling configuration"
            }
        }
        
        return json.dumps(config_content, indent=2)


# Backward compatibility aliases
class TaskAnalysisResult(BaseModel):
    """Legacy task analysis result model for backward compatibility."""
    task_type: str
    target_domains: List[str] = Field(default_factory=list)
    crawl_depth: int = 2
    url_patterns: List[str] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
    priority_keywords: List[str] = Field(default_factory=list)
    content_types: List[str] = Field(default_factory=lambda: ["text/html"])
    crawl_strategy: str = "best_first"
    confidence_score: float = 0.5
    reasoning: str = ""


class OutputFieldDefinition(BaseModel):
    """Legacy output field definition for backward compatibility."""
    name: str
    field_type: str
    description: str
    required: bool = False
    example_values: List[str] = Field(default_factory=list)


class GeneratedOutputSchema(BaseModel):
    """Legacy output schema for backward compatibility."""
    schema_name: str
    fields: List[OutputFieldDefinition]
    format: str = "json"
    description: str


class GeneratedConfig(BaseModel):
    """Legacy generated config for backward compatibility."""
    task_analysis: TaskAnalysisResult
    crawl_config: Dict[str, Any]
    output_schema: Optional[GeneratedOutputSchema] = None
    config_file_content: str
    instructions: str