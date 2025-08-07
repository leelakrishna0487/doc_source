# LLM provider configurations
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any, List
from enum import Enum
import os

class LLMProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"
    OPENROUTER = "openrouter"

class LLMConfig(BaseModel):
    """Configuration for LLM providers"""
    
    # Provider selection
    provider: LLMProvider = Field(default=LLMProvider.OPENAI, description="LLM provider to use")
    
    # OpenAI settings
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    openai_model: str = Field(default="gpt-4", description="OpenAI model to use")
    
    # Anthropic settings
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")
    anthropic_model: str = Field(default="claude-3-sonnet-20240229", description="Anthropic model to use")
    
    # Google/Gemini settings
    google_api_key: Optional[str] = Field(default=None, description="Google API key")
    gemini_model: str = Field(default="gemini-pro", description="Gemini model to use")
    
    # OpenRouter settings
    openrouter_api_key: Optional[str] = Field(default=None, description="OpenRouter API key")
    openrouter_model: str = Field(default="openai/gpt-4", description="OpenRouter model to use")
    
    # General LLM settings
    temperature: float = Field(default=0.1, ge=0.0, le=2.0, description="Temperature for text generation")
    max_tokens: int = Field(default=4000, ge=100, le=32000, description="Maximum tokens for response")
    timeout_seconds: int = Field(default=60, ge=10, description="Request timeout in seconds")
    
    # Retry settings
    max_retries: int = Field(default=3, ge=1, description="Maximum retry attempts")
    retry_delay: float = Field(default=1.0, ge=0.1, description="Delay between retries in seconds")
    
    @validator('temperature')
    def validate_temperature(cls, v):
        if not 0.0 <= v <= 2.0:
            raise ValueError('temperature must be between 0.0 and 2.0')
        return v
    
    def get_api_key(self) -> Optional[str]:
        """Get the API key for the selected provider"""
        if self.provider == LLMProvider.OPENAI:
            return self.openai_api_key or os.getenv("OPENAI_API_KEY")
        elif self.provider == LLMProvider.ANTHROPIC:
            return self.anthropic_api_key or os.getenv("ANTHROPIC_API_KEY")
        elif self.provider == LLMProvider.GEMINI:
            return self.google_api_key or os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        elif self.provider == LLMProvider.OPENROUTER:
            return self.openrouter_api_key or os.getenv("OPENROUTER_API_KEY")
        return None
    
    def get_model(self) -> str:
        """Get the model name for the selected provider"""
        if self.provider == LLMProvider.OPENAI:
            return self.openai_model
        elif self.provider == LLMProvider.ANTHROPIC:
            return self.anthropic_model
        elif self.provider == LLMProvider.GEMINI:
            return self.gemini_model
        elif self.provider == LLMProvider.OPENROUTER:
            return self.openrouter_model
        return self.openai_model  # fallback

class FinancialExtractionConfig(BaseModel):
    """Configuration for financial data extraction"""
    
    llm_config: LLMConfig = Field(default_factory=LLMConfig)
    chunk_size: int = Field(default=4000, ge=1000, description="Text chunk size for processing")
    chunk_overlap: float = Field(default=0.15, ge=0.0, le=0.5, description="Overlap ratio between chunks")
    
    # Extraction settings
    extract_tables: bool = Field(default=True, description="Extract table data")
    extract_text: bool = Field(default=True, description="Extract plain text")
    extract_metadata: bool = Field(default=True, description="Extract document metadata")
    
    # Output settings
    output_format: str = Field(default="json", description="Output format")
    include_source_references: bool = Field(default=True, description="Include source references in output")

# Default configurations
def get_default_llm_config() -> LLMConfig:
    """Get default LLM configuration"""
    return LLMConfig()

def get_financial_extraction_config() -> FinancialExtractionConfig:
    """Get default financial extraction configuration"""
    return FinancialExtractionConfig()