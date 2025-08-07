"""
DocIQ™ Settings Models

Pydantic models for DocIQ™ configuration and settings management.
These models define the structure for DocIQ™ settings that can be
configured through the UI and stored in the database.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class LLMProvider(str, Enum):
    """Supported LLM providers for DocIQ™"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"


class EmbeddingProvider(str, Enum):
    """Supported embedding providers for DocIQ™"""
    OPENAI = "openai"
    HUGGINGFACE = "huggingface"
    SENTENCE_TRANSFORMERS = "sentence_transformers"


class DocIQLLMConfig(BaseModel):
    """LLM configuration for DocIQ™"""
    provider: LLMProvider = Field(default=LLMProvider.OPENAI)
    model: str = Field(default="gpt-4")
    temperature: float = Field(default=0.0, ge=0.0, le=1.0)
    max_tokens: int = Field(default=8000, gt=0)
    timeout: int = Field(default=300, gt=0)


class DocIQProcessingConfig(BaseModel):
    """Processing configuration for DocIQ™"""
    max_file_size_mb: int = Field(default=100, gt=0)
    max_concurrent_jobs: int = Field(default=5, gt=0)
    extraction_timeout: int = Field(default=300, gt=0)
    retry_attempts: int = Field(default=3, ge=0)
    chunk_size: int = Field(default=1000, gt=0)
    chunk_overlap: int = Field(default=200, ge=0)


class DocIQValidationConfig(BaseModel):
    """Validation configuration for DocIQ™"""
    strict_validation: bool = Field(default=True)
    confidence_threshold: float = Field(default=0.8, ge=0.0, le=1.0)
    enable_cross_validation: bool = Field(default=True)
    validation_timeout: int = Field(default=120, gt=0)


class DocIQEmbeddingConfig(BaseModel):
    """Embedding configuration for DocIQ™"""
    provider: EmbeddingProvider = Field(default=EmbeddingProvider.OPENAI)
    model: str = Field(default="text-embedding-ada-002")
    dimension: int = Field(default=1536, gt=0)
    batch_size: int = Field(default=100, gt=0)


class DocIQQAConfig(BaseModel):
    """Q&A configuration for DocIQ™"""
    similarity_threshold: float = Field(default=0.7, ge=0.0, le=1.0)
    max_results: int = Field(default=10, gt=0)
    max_context_length: int = Field(default=4000, gt=0)
    enable_follow_ups: bool = Field(default=True)


class DocIQChangeDetectionConfig(BaseModel):
    """Change detection configuration for DocIQ™"""
    change_threshold: float = Field(default=0.05, ge=0.0, le=1.0)
    enable_trend_analysis: bool = Field(default=True)
    significance_levels: List[str] = Field(default=["low", "medium", "high"])


class DocIQChromaDBConfig(BaseModel):
    """ChromaDB configuration for DocIQ™"""
    host: str = Field(default="localhost")
    port: int = Field(default=8000, gt=0)
    persist_directory: str = Field(default="/app/data/chromadb")
    collection_prefix: str = Field(default="dociq")
    max_batch_size: int = Field(default=1000, gt=0)


class DocIQSettingsModel(BaseModel):
    """Complete DocIQ™ settings model for database storage"""
    
    # Core configuration sections
    llm: DocIQLLMConfig = Field(default_factory=DocIQLLMConfig)
    processing: DocIQProcessingConfig = Field(default_factory=DocIQProcessingConfig)
    validation: DocIQValidationConfig = Field(default_factory=DocIQValidationConfig)
    embedding: DocIQEmbeddingConfig = Field(default_factory=DocIQEmbeddingConfig)
    qa: DocIQQAConfig = Field(default_factory=DocIQQAConfig)
    change_detection: DocIQChangeDetectionConfig = Field(default_factory=DocIQChangeDetectionConfig)
    chromadb: DocIQChromaDBConfig = Field(default_factory=DocIQChromaDBConfig)
    
    # System metadata
    enabled: bool = Field(default=True)
    version: str = Field(default="1.0.0")
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[str] = None


class DocIQSettingsResponse(BaseModel):
    """Response model for DocIQ™ settings API"""
    settings: DocIQSettingsModel
    last_updated: Optional[datetime] = None
    updated_by: Optional[str] = None
    status: str = Field(default="active")


class DocIQSettingsUpdateRequest(BaseModel):
    """Request model for updating DocIQ™ settings"""
    settings: DocIQSettingsModel
    updated_by: Optional[str] = None


class DocIQHealthCheck(BaseModel):
    """Health check model for DocIQ™ services"""
    service: str
    status: str  # "healthy", "degraded", "unhealthy"
    message: Optional[str] = None
    last_check: datetime
    response_time_ms: Optional[float] = None


class DocIQSystemStatus(BaseModel):
    """Overall system status for DocIQ™"""
    overall_status: str  # "healthy", "degraded", "unhealthy"
    services: List[DocIQHealthCheck]
    settings_loaded: bool
    chromadb_connected: bool
    last_updated: datetime