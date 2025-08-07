"""
Tests for DocIQ™ Settings Service

Unit tests for DocIQ™ settings management and configuration.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime

from app.services.dociq_settings_service import DocIQSettingsService
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel, DocIQLLMConfig
from app.utils.dociq_errors import DocIQConfigurationError


class TestDocIQSettingsService:
    """Test cases for DocIQ™ settings service"""
    
    @pytest.fixture
    def mock_db(self):
        """Mock database client"""
        db = MagicMock()
        db.dociq_settings = AsyncMock()
        return db
    
    @pytest.fixture
    def settings_service(self, mock_db):
        """Settings service instance with mocked database"""
        return DocIQSettingsService(mock_db)
    
    @pytest.mark.asyncio
    async def test_get_settings_from_database(self, settings_service, mock_db):
        """Test getting settings from database"""
        # Mock database response
        mock_settings_doc = {
            "llm": {"provider": "openai", "model": "gpt-4", "temperature": 0.0, "max_tokens": 8000, "timeout": 300},
            "processing": {"max_file_size_mb": 100, "max_concurrent_jobs": 5, "extraction_timeout": 300, "retry_attempts": 3, "chunk_size": 1000, "chunk_overlap": 200},
            "validation": {"strict_validation": True, "confidence_threshold": 0.8, "enable_cross_validation": True, "validation_timeout": 120},
            "embedding": {"provider": "openai", "model": "text-embedding-ada-002", "dimension": 1536, "batch_size": 100},
            "qa": {"similarity_threshold": 0.7, "max_results": 10, "max_context_length": 4000, "enable_follow_ups": True},
            "change_detection": {"change_threshold": 0.05, "enable_trend_analysis": True, "significance_levels": ["low", "medium", "high"]},
            "chromadb": {"host": "localhost", "port": 8000, "persist_directory": "/app/data/chromadb", "collection_prefix": "dociq", "max_batch_size": 1000},
            "enabled": True,
            "version": "1.0.0",
            "active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        mock_db.dociq_settings.find_one.return_value = mock_settings_doc
        
        # Get settings
        settings = await settings_service.get_settings(use_cache=False)
        
        # Verify
        assert isinstance(settings, DocIQSettingsModel)
        assert settings.llm.provider == "openai"
        assert settings.llm.model == "gpt-4"
        assert settings.enabled is True
        mock_db.dociq_settings.find_one.assert_called_once_with({"active": True})
    
    @pytest.mark.asyncio
    async def test_get_settings_default_when_none_exist(self, settings_service, mock_db):
        """Test getting default settings when none exist in database"""
        # Mock empty database response
        mock_db.dociq_settings.find_one.return_value = None
        
        # Get settings
        settings = await settings_service.get_settings(use_cache=False)
        
        # Verify default settings are returned
        assert isinstance(settings, DocIQSettingsModel)
        assert settings.llm.provider == "openai"  # Default value
        assert settings.enabled is True
        mock_db.dociq_settings.find_one.assert_called_once_with({"active": True})
    
    @pytest.mark.asyncio
    async def test_update_settings_success(self, settings_service, mock_db):
        """Test successful settings update"""
        # Mock database operations
        mock_db.dociq_settings.find_one.return_value = None  # No existing settings
        mock_db.dociq_settings.replace_one.return_value = MagicMock(acknowledged=True)
        
        # Create new settings
        new_settings = DocIQSettingsModel()
        new_settings.llm.model = "gpt-4-turbo"
        
        # Update settings
        result = await settings_service.update_settings(new_settings, "test_user")
        
        # Verify
        assert isinstance(result, DocIQSettingsModel)
        assert result.llm.model == "gpt-4-turbo"
        mock_db.dociq_settings.replace_one.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_settings_validation_error(self, settings_service, mock_db):
        """Test settings update with validation error"""
        # Create invalid settings
        new_settings = DocIQSettingsModel()
        new_settings.llm.temperature = 2.0  # Invalid temperature > 1
        
        # Attempt to update settings
        with pytest.raises(DocIQConfigurationError) as exc_info:
            await settings_service.update_settings(new_settings, "test_user")
        
        # Verify error details
        error_details = exc_info.value.details
        assert "validation_errors" in error_details
        assert any("temperature must be between 0 and 1" in error for error in error_details["validation_errors"])
    
    @pytest.mark.asyncio
    async def test_reset_to_defaults(self, settings_service, mock_db):
        """Test resetting settings to defaults"""
        # Mock database operations
        mock_db.dociq_settings.find_one.return_value = None
        mock_db.dociq_settings.replace_one.return_value = MagicMock(acknowledged=True)
        
        # Reset to defaults
        result = await settings_service.reset_to_defaults("test_user")
        
        # Verify
        assert isinstance(result, DocIQSettingsModel)
        assert result.llm.provider == "openai"  # Default value
        mock_db.dociq_settings.replace_one.assert_called_once()
    
    def test_validate_settings_success(self, settings_service):
        """Test successful settings validation"""
        # Create valid settings
        valid_settings = DocIQSettingsModel()
        
        # Should not raise any exception
        settings_service._validate_settings(valid_settings)
    
    def test_validate_settings_invalid_temperature(self, settings_service):
        """Test settings validation with invalid temperature"""
        # Create invalid settings
        invalid_settings = DocIQSettingsModel()
        invalid_settings.llm.temperature = 1.5  # Invalid
        
        # Should raise validation error
        with pytest.raises(DocIQConfigurationError) as exc_info:
            settings_service._validate_settings(invalid_settings)
        
        # Check that the error details contain the validation error
        error_details = exc_info.value.details
        assert "validation_errors" in error_details
        assert any("temperature must be between 0 and 1" in error for error in error_details["validation_errors"])
    
    def test_validate_settings_invalid_port(self, settings_service):
        """Test settings validation with invalid ChromaDB port"""
        # Create invalid settings
        invalid_settings = DocIQSettingsModel()
        invalid_settings.chromadb.port = 70000  # Invalid port
        
        # Should raise validation error
        with pytest.raises(DocIQConfigurationError) as exc_info:
            settings_service._validate_settings(invalid_settings)
        
        # Check that the error details contain the validation error
        error_details = exc_info.value.details
        assert "validation_errors" in error_details
        assert any("port must be between 1 and 65535" in error for error in error_details["validation_errors"])
    
    @pytest.mark.asyncio
    async def test_get_chromadb_config(self, settings_service, mock_db):
        """Test getting ChromaDB configuration"""
        # Mock database response
        mock_db.dociq_settings.find_one.return_value = None
        
        # Get ChromaDB config
        config = await settings_service.get_chromadb_config()
        
        # Verify
        assert config.host == "localhost"
        assert config.port == 8000
        assert config.collection_prefix == "dociq"
    
    @pytest.mark.asyncio
    async def test_get_llm_config(self, settings_service, mock_db):
        """Test getting LLM configuration"""
        # Mock database response
        mock_db.dociq_settings.find_one.return_value = None
        
        # Get LLM config
        config = await settings_service.get_llm_config()
        
        # Verify
        assert config.provider == "openai"
        assert config.model == "gpt-4"
        assert config.temperature == 0.0
    
    def test_cache_functionality(self, settings_service):
        """Test settings caching functionality"""
        # Initially cache should be invalid
        assert not settings_service._is_cache_valid()
        
        # Set cache
        settings_service._cached_settings = DocIQSettingsModel()
        settings_service._cache_timestamp = datetime.utcnow()
        
        # Cache should be valid
        assert settings_service._is_cache_valid()
        
        # Clear cache
        settings_service._clear_cache()
        
        # Cache should be invalid again
        assert not settings_service._is_cache_valid()
        assert settings_service._cached_settings is None