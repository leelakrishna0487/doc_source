"""
DocIQ™ Settings Service

Service layer for managing DocIQ™ configuration and settings.
Handles settings persistence, validation, and retrieval.
"""

from typing import Optional, Dict, Any
from datetime import datetime
import os

from app.models.pydantic.dociq_settings_models import (
    DocIQSettingsModel,
    DocIQChromaDBConfig,
    DocIQLLMConfig,
    DocIQProcessingConfig,
    DocIQValidationConfig,
    DocIQEmbeddingConfig,
    DocIQQAConfig,
    DocIQChangeDetectionConfig
)
from app.utils.dociq_errors import DocIQConfigurationError, DocIQErrorHandler
from app.utils.logger import get_logger

logger = get_logger(__name__)


class DocIQSettingsService:
    """Service for managing DocIQ™ settings and configuration"""
    
    def __init__(self, db_client):
        """Initialize settings service with database client"""
        self.db = db_client
        self._cached_settings: Optional[DocIQSettingsModel] = None
        self._cache_timestamp: Optional[datetime] = None
        self._cache_ttl_seconds = 300  # 5 minutes cache TTL
    
    async def get_settings(self, use_cache: bool = True) -> DocIQSettingsModel:
        """
        Get DocIQ™ settings with optional caching
        
        Args:
            use_cache: Whether to use cached settings if available
            
        Returns:
            DocIQ™ settings model
        """
        try:
            # Check cache first
            if use_cache and self._is_cache_valid():
                logger.debug("Returning cached DocIQ™ settings")
                return self._cached_settings
            
            # Load from database
            settings_doc = await self.db.dociq_settings.find_one({"active": True})
            
            if settings_doc:
                # Convert MongoDB document to Pydantic model
                settings_data = {k: v for k, v in settings_doc.items() if k != "_id"}
                settings = DocIQSettingsModel(**settings_data)
                logger.info("Loaded DocIQ™ settings from database")
            else:
                # Use default settings if none exist
                settings = self._get_default_settings()
                logger.info("Using default DocIQ™ settings")
            
            # Update cache
            self._cached_settings = settings
            self._cache_timestamp = datetime.utcnow()
            
            return settings
            
        except Exception as e:
            DocIQErrorHandler.handle_exception(
                e,
                context={"operation": "get_settings"},
                reraise=False
            )
            # Return default settings on error
            return self._get_default_settings()
    
    async def update_settings(
        self,
        settings: DocIQSettingsModel,
        updated_by: Optional[str] = None
    ) -> DocIQSettingsModel:
        """
        Update DocIQ™ settings in database
        
        Args:
            settings: New settings to save
            updated_by: User who updated the settings
            
        Returns:
            Updated settings model
        """
        try:
            # Validate settings before saving
            self._validate_settings(settings)
            
            # Prepare settings data for database
            settings_data = settings.dict()
            settings_data.update({
                "updated_at": datetime.utcnow(),
                "updated_by": updated_by,
                "active": True
            })
            
            # Check if this is the first time settings are being saved
            existing_settings = await self.db.dociq_settings.find_one({"active": True})
            if not existing_settings:
                settings_data["created_at"] = datetime.utcnow()
            
            # Update or insert settings
            result = await self.db.dociq_settings.replace_one(
                {"active": True},
                settings_data,
                upsert=True
            )
            
            if result.acknowledged:
                # Clear cache to force reload
                self._clear_cache()
                logger.info(f"DocIQ™ settings updated by {updated_by}")
                return settings
            else:
                raise DocIQConfigurationError("Failed to save DocIQ™ settings to database")
                
        except Exception as e:
            DocIQErrorHandler.handle_exception(
                e,
                context={"operation": "update_settings", "updated_by": updated_by}
            )
    
    async def reset_to_defaults(self, updated_by: Optional[str] = None) -> DocIQSettingsModel:
        """
        Reset DocIQ™ settings to defaults
        
        Args:
            updated_by: User who reset the settings
            
        Returns:
            Default settings model
        """
        try:
            default_settings = self._get_default_settings()
            return await self.update_settings(default_settings, updated_by)
            
        except Exception as e:
            DocIQErrorHandler.handle_exception(
                e,
                context={"operation": "reset_to_defaults", "updated_by": updated_by}
            )
    
    def _get_default_settings(self) -> DocIQSettingsModel:
        """Get default DocIQ™ settings with environment variable overrides"""
        try:
            # Create default settings
            default_settings = DocIQSettingsModel()
            
            # Override with environment variables if available
            if os.getenv("DOCIQ_LLM_PROVIDER"):
                default_settings.llm.provider = os.getenv("DOCIQ_LLM_PROVIDER")
            
            if os.getenv("DOCIQ_LLM_MODEL"):
                default_settings.llm.model = os.getenv("DOCIQ_LLM_MODEL")
            
            if os.getenv("CHROMADB_HOST"):
                default_settings.chromadb.host = os.getenv("CHROMADB_HOST")
            
            if os.getenv("CHROMADB_PORT"):
                default_settings.chromadb.port = int(os.getenv("CHROMADB_PORT"))
            
            if os.getenv("CHROMADB_PERSIST_DIRECTORY"):
                default_settings.chromadb.persist_directory = os.getenv("CHROMADB_PERSIST_DIRECTORY")
            
            # Set creation timestamp
            default_settings.created_at = datetime.utcnow()
            default_settings.updated_at = datetime.utcnow()
            
            return default_settings
            
        except Exception as e:
            logger.error(f"Error creating default settings: {str(e)}")
            # Return basic defaults if environment parsing fails
            return DocIQSettingsModel()
    
    def _validate_settings(self, settings: DocIQSettingsModel):
        """
        Validate DocIQ™ settings for consistency and requirements
        
        Args:
            settings: Settings to validate
            
        Raises:
            DocIQConfigurationError: If validation fails
        """
        validation_errors = []
        
        # Validate LLM configuration
        if not settings.llm.model:
            validation_errors.append("LLM model is required")
        
        if settings.llm.temperature < 0 or settings.llm.temperature > 1:
            validation_errors.append("LLM temperature must be between 0 and 1")
        
        if settings.llm.max_tokens <= 0:
            validation_errors.append("LLM max_tokens must be positive")
        
        # Validate processing configuration
        if settings.processing.max_file_size_mb <= 0:
            validation_errors.append("Max file size must be positive")
        
        if settings.processing.max_concurrent_jobs <= 0:
            validation_errors.append("Max concurrent jobs must be positive")
        
        # Validate ChromaDB configuration
        if not settings.chromadb.host:
            validation_errors.append("ChromaDB host is required")
        
        if settings.chromadb.port <= 0 or settings.chromadb.port > 65535:
            validation_errors.append("ChromaDB port must be between 1 and 65535")
        
        # Validate thresholds
        if settings.validation.confidence_threshold < 0 or settings.validation.confidence_threshold > 1:
            validation_errors.append("Confidence threshold must be between 0 and 1")
        
        if settings.qa.similarity_threshold < 0 or settings.qa.similarity_threshold > 1:
            validation_errors.append("Q&A similarity threshold must be between 0 and 1")
        
        if validation_errors:
            raise DocIQConfigurationError(
                "Settings validation failed",
                details={"validation_errors": validation_errors}
            )
    
    def _is_cache_valid(self) -> bool:
        """Check if cached settings are still valid"""
        if self._cached_settings is None or self._cache_timestamp is None:
            return False
        
        cache_age = (datetime.utcnow() - self._cache_timestamp).total_seconds()
        return cache_age < self._cache_ttl_seconds
    
    def _clear_cache(self):
        """Clear cached settings"""
        self._cached_settings = None
        self._cache_timestamp = None
        logger.debug("DocIQ™ settings cache cleared")
    
    async def get_chromadb_config(self) -> DocIQChromaDBConfig:
        """Get ChromaDB configuration from settings"""
        settings = await self.get_settings()
        return settings.chromadb
    
    async def get_llm_config(self) -> DocIQLLMConfig:
        """Get LLM configuration from settings"""
        settings = await self.get_settings()
        return settings.llm
    
    async def get_processing_config(self) -> DocIQProcessingConfig:
        """Get processing configuration from settings"""
        settings = await self.get_settings()
        return settings.processing
    
    async def get_validation_config(self) -> DocIQValidationConfig:
        """Get validation configuration from settings"""
        settings = await self.get_settings()
        return settings.validation
    
    async def get_embedding_config(self) -> DocIQEmbeddingConfig:
        """Get embedding configuration from settings"""
        settings = await self.get_settings()
        return settings.embedding
    
    async def get_qa_config(self) -> DocIQQAConfig:
        """Get Q&A configuration from settings"""
        settings = await self.get_settings()
        return settings.qa
    
    async def get_change_detection_config(self) -> DocIQChangeDetectionConfig:
        """Get change detection configuration from settings"""
        settings = await self.get_settings()
        return settings.change_detection


# Global settings service instance
_settings_service: Optional[DocIQSettingsService] = None


async def get_dociq_settings_service(db_client) -> DocIQSettingsService:
    """Get or create DocIQ™ settings service instance"""
    global _settings_service
    
    if _settings_service is None:
        _settings_service = DocIQSettingsService(db_client)
    
    return _settings_service