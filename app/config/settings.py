# Comprehensive environment-driven settings for DocIQ-Crawling Integration
from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings
from typing import Optional, List, Dict, Any, Union
import os
import logging
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)

class EnvironmentType(str, Enum):
    """Environment types for configuration"""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TESTING = "testing"

class LLMProvider(str, Enum):
    """Supported LLM providers"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    GEMINI = "gemini"
    OPENROUTER = "openrouter"

class EmbeddingProvider(str, Enum):
    """Supported embedding providers"""
    OPENAI = "openai"
    HUGGINGFACE = "huggingface"
    SENTENCE_TRANSFORMERS = "sentence_transformers"

class AuthenticationMethod(str, Enum):
    """Supported authentication methods"""
    NONE = "none"
    JWT = "jwt"
    API_KEY = "api_key"
    OAUTH = "oauth"

class IntegratedSystemSettings(BaseSettings):
    """
    Comprehensive settings for the integrated DocIQ-Crawling system.
    All configuration driven by environment variables with validation and defaults.
    """
    
    # ========== Application Configuration ==========
    app_name: str = Field(default="DocIQ-Crawling Integration System", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    environment: EnvironmentType = Field(default=EnvironmentType.DEVELOPMENT, env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")
    
    # ========== API Configuration ==========
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT", ge=1, le=65535)
    api_prefix: str = Field(default="/api", env="API_PREFIX")
    cors_origins: str = Field(default="*", env="CORS_ORIGINS")
    api_reload: bool = Field(default=False, env="API_RELOAD")
    
    # ========== Database Configuration ==========
    # MongoDB Configuration
    mongodb_url: str = Field(..., env="MONGODB_URL", description="MongoDB connection URL (required)")
    mongodb_database: str = Field(..., env="MONGODB_DATABASE", description="MongoDB database name (required)")
    mongodb_max_connections: int = Field(default=100, env="MONGODB_MAX_CONNECTIONS", ge=1)
    mongodb_min_connections: int = Field(default=10, env="MONGODB_MIN_CONNECTIONS", ge=1)
    mongodb_connection_timeout: int = Field(default=30, env="MONGODB_CONNECTION_TIMEOUT", ge=5)
    mongodb_server_selection_timeout: int = Field(default=30, env="MONGODB_SERVER_SELECTION_TIMEOUT", ge=5)
    
    # ChromaDB Configuration
    chromadb_host: str = Field(..., env="CHROMADB_HOST", description="ChromaDB server host (required)")
    chromadb_port: int = Field(..., env="CHROMADB_PORT", ge=1, le=65535, description="ChromaDB server port (required)")
    chromadb_persist_directory: str = Field(..., env="CHROMADB_PERSIST_DIRECTORY", description="ChromaDB persistence directory (required)")
    chromadb_ssl: bool = Field(default=False, env="CHROMADB_SSL")
    chromadb_api_key: Optional[str] = Field(default=None, env="CHROMADB_API_KEY")
    chromadb_tenant: Optional[str] = Field(default=None, env="CHROMADB_TENANT")
    chromadb_database: Optional[str] = Field(default=None, env="CHROMADB_DATABASE")
    chromadb_collection_prefix: str = Field(default="dociq", env="CHROMADB_COLLECTION_PREFIX")
    chromadb_max_batch_size: int = Field(default=1000, env="CHROMADB_MAX_BATCH_SIZE", ge=1)
    
    # ========== LLM Configuration ==========
    llm_provider: LLMProvider = Field(..., env="LLM_PROVIDER", description="LLM provider (required)")
    llm_model: str = Field(..., env="LLM_MODEL", description="LLM model name (required)")
    llm_api_key: str = Field(..., env="LLM_API_KEY", description="LLM API key (required)")
    llm_temperature: float = Field(default=0.0, env="LLM_TEMPERATURE", ge=0.0, le=2.0)
    llm_max_tokens: int = Field(default=8000, env="LLM_MAX_TOKENS", ge=1)
    llm_timeout: int = Field(default=300, env="LLM_TIMEOUT", ge=30)
    llm_max_retries: int = Field(default=3, env="LLM_MAX_RETRIES", ge=0)
    llm_retry_delay: float = Field(default=1.0, env="LLM_RETRY_DELAY", ge=0.1)
    
    # Additional LLM Provider API Keys
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    google_api_key: Optional[str] = Field(default=None, env="GOOGLE_API_KEY")
    gemini_api_key: Optional[str] = Field(default=None, env="GEMINI_API_KEY")
    openrouter_api_key: Optional[str] = Field(default=None, env="OPENROUTER_API_KEY")
    
    # ========== Embedding Configuration ==========
    embedding_provider: EmbeddingProvider = Field(..., env="EMBEDDING_PROVIDER", description="Embedding provider (required)")
    embedding_model: str = Field(..., env="EMBEDDING_MODEL", description="Embedding model name (required)")
    embedding_api_key: str = Field(..., env="EMBEDDING_API_KEY", description="Embedding API key (required)")
    chunk_size: int = Field(default=1000, env="CHUNK_SIZE", ge=100, le=8000)
    chunk_overlap: int = Field(default=200, env="CHUNK_OVERLAP", ge=0)
    embedding_dimensions: int = Field(default=1536, env="EMBEDDING_DIMENSIONS", ge=1)
    
    # ========== Processing Configuration ==========
    max_concurrent_jobs: int = Field(default=5, env="MAX_CONCURRENT_JOBS", ge=1, le=50)
    max_file_size_mb: int = Field(default=100, env="MAX_FILE_SIZE_MB", ge=1, le=1000)
    processing_timeout: int = Field(default=3600, env="PROCESSING_TIMEOUT", ge=60)
    retry_attempts: int = Field(default=3, env="RETRY_ATTEMPTS", ge=0, le=10)
    retry_delay: float = Field(default=1.0, env="RETRY_DELAY", ge=0.1)
    batch_size: int = Field(default=10, env="BATCH_SIZE", ge=1, le=100)
    
    # ========== Storage Configuration ==========
    crawl4ai_user_agent: Optional[str] = Field(default=None, env="CRAWL4AI_USER_AGENT")  # Allows env var for crawling agent
    upload_path: str = Field(..., env="UPLOAD_PATH", description="Upload directory path (required)")
    raw_files_path: str = Field(..., env="RAW_FILES_PATH", description="Raw files directory path (required)")
    processed_files_path: str = Field(..., env="PROCESSED_FILES_PATH", description="Processed files directory path (required)")
    failed_files_path: str = Field(default="./downloads/failed", env="FAILED_FILES_PATH")
    metadata_path: str = Field(default="./downloads/metadata", env="METADATA_PATH")
    backup_path: str = Field(default="./backups", env="BACKUP_PATH")
    temp_path: str = Field(default="./temp", env="TEMP_PATH")
    
    # ========== Security Configuration ==========
    secret_key: str = Field(..., env="SECRET_KEY", description="Secret key for security (required)")
    encryption_key: Optional[str] = Field(default=None, env="ENCRYPTION_KEY")
    authentication_method: AuthenticationMethod = Field(default=AuthenticationMethod.NONE, env="AUTHENTICATION_METHOD")
    jwt_secret_key: Optional[str] = Field(default=None, env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=30, env="JWT_EXPIRE_MINUTES", ge=1)
    api_key_header: str = Field(default="X-API-Key", env="API_KEY_HEADER")
    
    # ========== Monitoring Configuration ==========
    enable_monitoring: bool = Field(default=True, env="ENABLE_MONITORING")
    metrics_port: int = Field(default=9090, env="METRICS_PORT", ge=1, le=65535)
    health_check_interval: int = Field(default=30, env="HEALTH_CHECK_INTERVAL", ge=5)
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_format: str = Field(default="%(asctime)s - %(name)s - %(levelname)s - %(message)s", env="LOG_FORMAT")
    log_file: Optional[str] = Field(default=None, env="LOG_FILE")
    enable_structured_logging: bool = Field(default=True, env="ENABLE_STRUCTURED_LOGGING")
    
    # ========== Feature Flags ==========
    enable_crawling: bool = Field(default=True, env="ENABLE_CRAWLING")
    enable_dociq: bool = Field(default=True, env="ENABLE_DOCIQ")
    enable_pdf_extraction: bool = Field(default=True, env="ENABLE_PDF_EXTRACTION")
    enable_financial_extraction: bool = Field(default=True, env="ENABLE_FINANCIAL_EXTRACTION")
    enable_embeddings: bool = Field(default=True, env="ENABLE_EMBEDDINGS")
    enable_change_detection: bool = Field(default=True, env="ENABLE_CHANGE_DETECTION")
    enable_qa: bool = Field(default=True, env="ENABLE_QA")
    enable_backup: bool = Field(default=True, env="ENABLE_BACKUP")
    
    # ========== DocIQ Specific Configuration ==========
    dociq_strict_validation: bool = Field(default=True, env="DOCIQ_STRICT_VALIDATION")
    dociq_confidence_threshold: float = Field(default=0.8, env="DOCIQ_CONFIDENCE_THRESHOLD", ge=0.0, le=1.0)
    dociq_enable_cross_validation: bool = Field(default=True, env="DOCIQ_ENABLE_CROSS_VALIDATION")
    dociq_extraction_timeout: int = Field(default=300, env="DOCIQ_EXTRACTION_TIMEOUT", ge=30)
    dociq_max_concurrent_extractions: int = Field(default=3, env="DOCIQ_MAX_CONCURRENT_EXTRACTIONS", ge=1)
    
    # Q&A Configuration
    dociq_qa_similarity_threshold: float = Field(default=0.7, env="DOCIQ_QA_SIMILARITY_THRESHOLD", ge=0.0, le=1.0)
    dociq_qa_max_results: int = Field(default=10, env="DOCIQ_QA_MAX_RESULTS", ge=1, le=100)
    dociq_qa_enable_follow_ups: bool = Field(default=True, env="DOCIQ_QA_ENABLE_FOLLOW_UPS")
    
    # Change Detection Configuration
    dociq_change_threshold: float = Field(default=0.05, env="DOCIQ_CHANGE_THRESHOLD", ge=0.0, le=1.0)
    dociq_enable_trend_analysis: bool = Field(default=True, env="DOCIQ_ENABLE_TREND_ANALYSIS")
    
    # ========== Performance Tuning ==========
    worker_processes: int = Field(default=1, env="WORKER_PROCESSES", ge=1)
    worker_threads: int = Field(default=4, env="WORKER_THREADS", ge=1)
    connection_pool_size: int = Field(default=20, env="CONNECTION_POOL_SIZE", ge=1)
    cache_ttl: int = Field(default=3600, env="CACHE_TTL", ge=60)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "forbid"  # Strict validation - no extra fields allowed
        use_enum_values = True
    
    @model_validator(mode='before')
    @classmethod
    def validate_environment_variables(cls, values):
        """Validate critical environment variables and provide helpful error messages"""
        if isinstance(values, dict):
            missing_required = []
            
            # Check for required fields based on environment
            required_fields = [
                "mongodb_url", "mongodb_database", "chromadb_host", "chromadb_port", 
                "chromadb_persist_directory", "llm_provider", "llm_model", "llm_api_key",
                "embedding_provider", "embedding_model", "embedding_api_key",
                "upload_path", "raw_files_path", "processed_files_path", "secret_key"
            ]
            
            for field in required_fields:
                env_var = field.upper()
                if not values.get(field) and not os.getenv(env_var):
                    missing_required.append(env_var)
            
            if missing_required:
                error_msg = f"Missing required environment variables: {', '.join(missing_required)}"
                logger.error(error_msg)
                raise ValueError(error_msg)
        
        return values
    
    def get_cors_origins(self) -> List[str]:
        """Parse CORS origins from comma-separated string"""
        if isinstance(self.cors_origins, str):
            return [origin.strip() for origin in self.cors_origins.split(',') if origin.strip()]
        return [self.cors_origins] if self.cors_origins else ["*"]
    
    @model_validator(mode='after')
    def validate_mongodb_connections(self):
        """Ensure min connections <= max connections"""
        if self.mongodb_min_connections > self.mongodb_max_connections:
            raise ValueError(f"mongodb_min_connections ({self.mongodb_min_connections}) cannot be greater than mongodb_max_connections ({self.mongodb_max_connections})")
        return self
    
    @model_validator(mode='after')
    def validate_chunk_overlap(self):
        """Ensure chunk overlap is less than chunk size"""
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError(f"chunk_overlap ({self.chunk_overlap}) must be less than chunk_size ({self.chunk_size})")
        return self
    
    @field_validator('llm_api_key', 'embedding_api_key')
    @classmethod
    def validate_api_keys(cls, v):
        """Validate API keys are not placeholder values"""
        if v and v.lower() in ['your-api-key-here', 'placeholder', 'changeme', '']:
            raise ValueError(f"API key cannot be a placeholder value")
        return v
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._create_directories()
        self._log_configuration_summary()
    
    def _create_directories(self):
        """Create required directories if they don't exist"""
        directories = [
            self.upload_path,
            self.raw_files_path,
            self.processed_files_path,
            self.failed_files_path,
            self.metadata_path,
            self.backup_path,
            self.temp_path,
            self.chromadb_persist_directory
        ]
        
        for directory in directories:
            try:
                Path(directory).mkdir(parents=True, exist_ok=True)
                logger.debug(f"Created/verified directory: {directory}")
            except Exception as e:
                logger.error(f"Failed to create directory {directory}: {e}")
                raise
    
    def _log_configuration_summary(self):
        """Log configuration summary for debugging"""
        if self.debug:
            logger.info(f"Configuration loaded for environment: {self.environment}")
            logger.info(f"MongoDB: {self.mongodb_url.split('@')[-1] if '@' in self.mongodb_url else self.mongodb_url}")
            logger.info(f"ChromaDB: {self.chromadb_host}:{self.chromadb_port}")
            logger.info(f"LLM Provider: {self.llm_provider} ({self.llm_model})")
            logger.info(f"Embedding Provider: {self.embedding_provider} ({self.embedding_model})")
            logger.info(f"Features enabled: Crawling={self.enable_crawling}, DocIQ={self.enable_dociq}")
    
    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration dictionary"""
        return {
            "mongodb": {
                "url": self.mongodb_url,
                "database": self.mongodb_database,
                "max_connections": self.mongodb_max_connections,
                "min_connections": self.mongodb_min_connections,
                "connection_timeout": self.mongodb_connection_timeout,
                "server_selection_timeout": self.mongodb_server_selection_timeout
            },
            "chromadb": {
                "host": self.chromadb_host,
                "port": self.chromadb_port,
                "persist_directory": self.chromadb_persist_directory,
                "ssl": self.chromadb_ssl,
                "api_key": self.chromadb_api_key,
                "tenant": self.chromadb_tenant,
                "database": self.chromadb_database,
                "collection_prefix": self.chromadb_collection_prefix,
                "max_batch_size": self.chromadb_max_batch_size
            }
        }
    
    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration dictionary"""
        return {
            "provider": self.llm_provider,
            "model": self.llm_model,
            "api_key": self.llm_api_key,
            "temperature": self.llm_temperature,
            "max_tokens": self.llm_max_tokens,
            "timeout": self.llm_timeout,
            "max_retries": self.llm_max_retries,
            "retry_delay": self.llm_retry_delay
        }
    
    def get_embedding_config(self) -> Dict[str, Any]:
        """Get embedding configuration dictionary"""
        return {
            "provider": self.embedding_provider,
            "model": self.embedding_model,
            "api_key": self.embedding_api_key,
            "chunk_size": self.chunk_size,
            "chunk_overlap": self.chunk_overlap,
            "dimensions": self.embedding_dimensions
        }
    
    def get_processing_config(self) -> Dict[str, Any]:
        """Get processing configuration dictionary"""
        return {
            "max_concurrent_jobs": self.max_concurrent_jobs,
            "max_file_size_mb": self.max_file_size_mb,
            "processing_timeout": self.processing_timeout,
            "retry_attempts": self.retry_attempts,
            "retry_delay": self.retry_delay,
            "batch_size": self.batch_size
        }
    
    def validate_configuration(self) -> Dict[str, Any]:
        """Validate the current configuration and return validation results"""
        validation_results = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "info": []
        }
        
        # Check directory permissions
        for directory in [self.upload_path, self.raw_files_path, self.processed_files_path]:
            if not os.access(directory, os.W_OK):
                validation_results["errors"].append(f"Directory not writable: {directory}")
                validation_results["valid"] = False
        
        # Check API key availability for selected providers
        if self.llm_provider == LLMProvider.OPENAI and not self.openai_api_key and self.llm_api_key == self.openai_api_key:
            validation_results["warnings"].append("OpenAI API key not configured")
        
        # Check resource limits
        if self.max_concurrent_jobs > 20:
            validation_results["warnings"].append(f"High concurrent jobs limit: {self.max_concurrent_jobs}")
        
        if self.max_file_size_mb > 500:
            validation_results["warnings"].append(f"Large file size limit: {self.max_file_size_mb}MB")
        
        # Environment-specific validations
        if self.environment == EnvironmentType.PRODUCTION:
            if self.debug:
                validation_results["warnings"].append("Debug mode enabled in production")
            if self.secret_key == "your-secret-key-here":
                validation_results["errors"].append("Default secret key used in production")
                validation_results["valid"] = False
        
        validation_results["info"].append(f"Configuration validated for {self.environment} environment")
        return validation_results

# Global settings instance
settings = IntegratedSystemSettings()