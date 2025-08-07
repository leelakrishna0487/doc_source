# Configuration Generation Service - Clean API Layer
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import logging

from app.agents.config_generation_agents import (
    ConfigGenerationAgents, 
    ConfigurationResponse,
    TaskAnalysisResponse,
    SchemaGenerationResponse
)


logger = logging.getLogger(__name__)


class ConfigGenerationRequest(BaseModel):
    """Request model for configuration generation"""
    task_description: str = Field(..., min_length=10, description="Description of the crawling task")
    user_feedback: Optional[str] = Field(None, description="Additional user feedback or requirements")
    target_urls: Optional[list] = Field(None, description="Specific URLs to start crawling from")
    max_urls: Optional[int] = Field(1000, ge=1, le=10000, description="Maximum number of URLs to crawl")
    
    class Config:
        json_schema_extra = {
            "example": {
                "task_description": "Extract financial reports from IBM's investor relations pages",
                "user_feedback": "Focus on quarterly earnings and annual reports",
                "target_urls": ["https://www.ibm.com/investor/"],
                "max_urls": 500
            }
        }


class ConfigGenerationResult(BaseModel):
    """Result model for configuration generation"""
    success: bool
    configuration: Optional[ConfigurationResponse] = None
    error_message: Optional[str] = None
    processing_time_seconds: Optional[float] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "configuration": {
                    "task_analysis": {
                        "task_type": "financial_reports",
                        "confidence_score": 0.85
                    },
                    "quality_assessment": {
                        "quality_score": 8.5,
                        "overall_assessment": "Good"
                    }
                },
                "processing_time_seconds": 2.3
            }
        }


class ConfigGenerationService:
    """Clean service layer for configuration generation"""
    
    def __init__(self):
        # Default task patterns - in production, these could come from a database
        self.task_patterns = {
            "financial_reports": {
                "description": "Extract financial reports and earnings data",
                "keywords": ["financial", "earnings", "quarterly", "annual", "revenue", "profit"],
                "domains": ["investor.ibm.com", "investors.apple.com", "microsoft.com/investor"],
                "url_patterns": ["/investor*", "/earnings*", "/financial*"],
                "content_types": ["text/html", "application/pdf"]
            },
            "executive_contacts": {
                "description": "Extract executive contact information and leadership data",
                "keywords": ["executive", "leadership", "ceo", "cfo", "management", "contact"],
                "domains": ["company websites", "about pages", "leadership pages"],
                "url_patterns": ["/about*", "/leadership*", "/management*", "/executives*"],
                "content_types": ["text/html"]
            },
            "product_information": {
                "description": "Extract product details, specifications, and pricing",
                "keywords": ["product", "specification", "price", "features", "catalog"],
                "domains": ["product pages", "e-commerce sites", "manufacturer sites"],
                "url_patterns": ["/products*", "/catalog*", "/shop*"],
                "content_types": ["text/html"]
            }
        }
        
        # Domain blocklist for safety
        self.domain_blocklist = [
            'facebook.com', 'twitter.com', 'instagram.com', 'tiktok.com',
            'youtube.com', 'linkedin.com', 'pinterest.com'
        ]
        
        # Initialize agents
        self.agents = ConfigGenerationAgents(
            task_patterns=self.task_patterns,
            domain_blocklist=self.domain_blocklist
        )
    
    async def generate_configuration(self, request: ConfigGenerationRequest) -> ConfigGenerationResult:
        """Generate a complete crawling configuration"""
        start_time = datetime.now()
        
        try:
            logger.info(f"Starting configuration generation for task: {request.task_description[:100]}...")
            
            # Generate complete configuration using orchestrator
            configuration = await self.agents.orchestrate_configuration(
                task_description=request.task_description,
                user_feedback=request.user_feedback or ""
            )
            
            # Add user-provided URLs if specified
            if request.target_urls:
                configuration.crawl_config["target_urls"] = request.target_urls
            
            # Override max_urls if specified
            if request.max_urls:
                configuration.crawl_config["max_urls"] = request.max_urls
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            logger.info(f"Configuration generated successfully in {processing_time:.2f}s")
            
            return ConfigGenerationResult(
                success=True,
                configuration=configuration,
                processing_time_seconds=processing_time
            )
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            error_msg = f"Configuration generation failed: {str(e)}"
            
            logger.error(error_msg, exc_info=True)
            
            return ConfigGenerationResult(
                success=False,
                error_message=error_msg,
                processing_time_seconds=processing_time
            )
    
    async def analyze_task_only(self, task_description: str, user_feedback: str = "") -> TaskAnalysisResponse:
        """Analyze task without generating full configuration"""
        try:
            logger.info(f"Analyzing task: {task_description[:100]}...")
            
            result = await self.agents.analyze_task(
                task_description=task_description,
                user_feedback=user_feedback
            )
            
            logger.info("Task analysis completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Task analysis failed: {str(e)}", exc_info=True)
            raise
    
    async def generate_schema_only(
        self, 
        task_analysis: TaskAnalysisResponse, 
        user_feedback: str = ""
    ) -> SchemaGenerationResponse:
        """Generate schema without full configuration"""
        try:
            logger.info(f"Generating schema for task type: {task_analysis.task_type}")
            
            result = await self.agents.generate_schema(
                task_analysis=task_analysis,
                user_feedback=user_feedback
            )
            
            logger.info("Schema generation completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Schema generation failed: {str(e)}", exc_info=True)
            raise
    
    def get_available_task_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Get available task patterns for reference"""
        return self.task_patterns.copy()
    
    def add_task_pattern(self, name: str, pattern: Dict[str, Any]) -> bool:
        """Add a new task pattern"""
        try:
            # Validate pattern structure
            required_keys = ["description", "keywords", "domains", "url_patterns", "content_types"]
            if not all(key in pattern for key in required_keys):
                raise ValueError(f"Pattern must contain keys: {required_keys}")
            
            self.task_patterns[name] = pattern
            
            # Reinitialize agents with new patterns
            self.agents = ConfigGenerationAgents(
                task_patterns=self.task_patterns,
                domain_blocklist=self.domain_blocklist
            )
            
            logger.info(f"Added new task pattern: {name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add task pattern {name}: {str(e)}")
            return False