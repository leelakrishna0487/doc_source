"""
Unit tests for DocIQ™ Settings Models validation and configuration management.
Tests comprehensive validation including LLM config, processing settings, and system health checks.
"""

import pytest
from datetime import datetime
from app.models.pydantic.dociq_settings_models import (
    DocIQLLMConfig,
    DocIQProcessingConfig,
    DocIQValidationConfig,
    DocIQEmbeddingConfig,
    DocIQQAConfig,
    DocIQChangeDetectionConfig,
    DocIQChromaDBConfig,
    DocIQSettingsModel,
    DocIQSettingsResponse,
    DocIQSettingsUpdateRequest,
    DocIQHealthCheck,
    DocIQSystemStatus,
    LLMProvider,
    EmbeddingProvider
)


class TestDocIQLLMConfig:
    """Test DocIQLLMConfig model"""
    
    def test_create_llm_config_defaults(self):
        """Test creating LLM config with default values"""
        config = DocIQLLMConfig()
        assert config.provider == LLMProvider.OPENAI
        assert config.model == "gpt-4"
        assert config.temperature == 0.0
        assert config.max_tokens == 8000
        assert config.timeout == 300
    
    def test_create_llm_config_custom(self):
        """Test creating LLM config with custom values"""
        config = DocIQLLMConfig(
            provider=LLMProvider.ANTHROPIC,
            model="claude-3-sonnet",
            temperature=0.1,
            max_tokens=4000,
            timeout=600
        )
        assert config.provider == LLMProvider.ANTHROPIC
        assert config.model == "claude-3-sonnet"
        assert config.temperature == 0.1
        assert config.max_tokens == 4000
        assert config.timeout == 600
    
    def test_temperature_validation(self):
        """Test temperature validation bounds"""
        # Valid temperatures
        for temp in [0.0, 0.5, 1.0]:
            config = DocIQLLMConfig(temperature=temp)
            assert config.temperature == temp
        
        # Invalid temperatures
        with pytest.raises(ValueError):
            DocIQLLMConfig(temperature=-0.1)
        
        with pytest.raises(ValueError):
            DocIQLLMConfig(temperature=1.1)
    
    def test_max_tokens_validation(self):
        """Test max_tokens validation"""
        # Valid max_tokens
        config = DocIQLLMConfig(max_tokens=1000)
        assert config.max_tokens == 1000
        
        # Invalid max_tokens (must be positive)
        with pytest.raises(ValueError):
            DocIQLLMConfig(max_tokens=0)
        
        with pytest.raises(ValueError):
            DocIQLLMConfig(max_tokens=-100)
    
    def test_timeout_validation(self):
        """Test timeout validation"""
        # Valid timeout
        config = DocIQLLMConfig(timeout=120)
        assert config.timeout == 120
        
        # Invalid timeout (must be positive)
        with pytest.raises(ValueError):
            DocIQLLMConfig(timeout=0)
        
        with pytest.raises(ValueError):
            DocIQLLMConfig(timeout=-60)


class TestDocIQProcessingConfig:
    """Test DocIQProcessingConfig model"""
    
    def test_create_processing_config_defaults(self):
        """Test creating processing config with default values"""
        config = DocIQProcessingConfig()
        assert config.max_file_size_mb == 100
        assert config.max_concurrent_jobs == 5
        assert config.extraction_timeout == 300
        assert config.retry_attempts == 3
        assert config.chunk_size == 1000
        assert config.chunk_overlap == 200
    
    def test_create_processing_config_custom(self):
        """Test creating processing config with custom values"""
        config = DocIQProcessingConfig(
            max_file_size_mb=200,
            max_concurrent_jobs=10,
            extraction_timeout=600,
            retry_attempts=5,
            chunk_size=2000,
            chunk_overlap=400
        )
        assert config.max_file_size_mb == 200
        assert config.max_concurrent_jobs == 10
        assert config.extraction_timeout == 600
        assert config.retry_attempts == 5
        assert config.chunk_size == 2000
        assert config.chunk_overlap == 400
    
    def test_positive_value_validations(self):
        """Test that all numeric fields must be positive"""
        # Valid positive values
        config = DocIQProcessingConfig(
            max_file_size_mb=1,
            max_concurrent_jobs=1,
            extraction_timeout=1,
            chunk_size=1
        )
        assert config.max_file_size_mb == 1
        
        # Invalid zero/negative values
        with pytest.raises(ValueError):
            DocIQProcessingConfig(max_file_size_mb=0)
        
        with pytest.raises(ValueError):
            DocIQProcessingConfig(max_concurrent_jobs=0)
        
        with pytest.raises(ValueError):
            DocIQProcessingConfig(extraction_timeout=0)
        
        with pytest.raises(ValueError):
            DocIQProcessingConfig(chunk_size=0)
    
    def test_retry_attempts_validation(self):
        """Test retry_attempts validation (can be zero)"""
        # Valid retry attempts (including zero)
        for attempts in [0, 1, 5, 10]:
            config = DocIQProcessingConfig(retry_attempts=attempts)
            assert config.retry_attempts == attempts
        
        # Invalid negative retry attempts
        with pytest.raises(ValueError):
            DocIQProcessingConfig(retry_attempts=-1)


class TestDocIQValidationConfig:
    """Test DocIQValidationConfig model"""
    
    def test_create_validation_config_defaults(self):
        """Test creating validation config with default values"""
        config = DocIQValidationConfig()
        assert config.strict_validation is True
        assert config.confidence_threshold == 0.8
        assert config.enable_cross_validation is True
        assert config.validation_timeout == 120
    
    def test_confidence_threshold_validation(self):
        """Test confidence_threshold validation bounds"""
        # Valid thresholds
        for threshold in [0.0, 0.5, 0.8, 1.0]:
            config = DocIQValidationConfig(confidence_threshold=threshold)
            assert config.confidence_threshold == threshold
        
        # Invalid thresholds
        with pytest.raises(ValueError):
            DocIQValidationConfig(confidence_threshold=-0.1)
        
        with pytest.raises(ValueError):
            DocIQValidationConfig(confidence_threshold=1.1)
    
    def test_validation_timeout_validation(self):
        """Test validation_timeout validation"""
        # Valid timeout
        config = DocIQValidationConfig(validation_timeout=60)
        assert config.validation_timeout == 60
        
        # Invalid timeout
        with pytest.raises(ValueError):
            DocIQValidationConfig(validation_timeout=0)


class TestDocIQEmbeddingConfig:
    """Test DocIQEmbeddingConfig model"""
    
    def test_create_embedding_config_defaults(self):
        """Test creating embedding config with default values"""
        config = DocIQEmbeddingConfig()
        assert config.provider == EmbeddingProvider.OPENAI
        assert config.model == "text-embedding-ada-002"
        assert config.dimension == 1536
        assert config.batch_size == 100
    
    def test_create_embedding_config_custom(self):
        """Test creating embedding config with custom values"""
        config = DocIQEmbeddingConfig(
            provider=EmbeddingProvider.HUGGINGFACE,
            model="sentence-transformers/all-MiniLM-L6-v2",
            dimension=384,
            batch_size=50
        )
        assert config.provider == EmbeddingProvider.HUGGINGFACE
        assert config.model == "sentence-transformers/all-MiniLM-L6-v2"
        assert config.dimension == 384
        assert config.batch_size == 50
    
    def test_positive_value_validations(self):
        """Test that dimension and batch_size must be positive"""
        # Valid positive values
        config = DocIQEmbeddingConfig(dimension=1, batch_size=1)
        assert config.dimension == 1
        assert config.batch_size == 1
        
        # Invalid zero/negative values
        with pytest.raises(ValueError):
            DocIQEmbeddingConfig(dimension=0)
        
        with pytest.raises(ValueError):
            DocIQEmbeddingConfig(batch_size=0)


class TestDocIQQAConfig:
    """Test DocIQQAConfig model"""
    
    def test_create_qa_config_defaults(self):
        """Test creating Q&A config with default values"""
        config = DocIQQAConfig()
        assert config.similarity_threshold == 0.7
        assert config.max_results == 10
        assert config.max_context_length == 4000
        assert config.enable_follow_ups is True
    
    def test_similarity_threshold_validation(self):
        """Test similarity_threshold validation bounds"""
        # Valid thresholds
        for threshold in [0.0, 0.3, 0.7, 1.0]:
            config = DocIQQAConfig(similarity_threshold=threshold)
            assert config.similarity_threshold == threshold
        
        # Invalid thresholds
        with pytest.raises(ValueError):
            DocIQQAConfig(similarity_threshold=-0.1)
        
        with pytest.raises(ValueError):
            DocIQQAConfig(similarity_threshold=1.1)
    
    def test_positive_value_validations(self):
        """Test that max_results and max_context_length must be positive"""
        # Valid positive values
        config = DocIQQAConfig(max_results=1, max_context_length=1)
        assert config.max_results == 1
        assert config.max_context_length == 1
        
        # Invalid zero/negative values
        with pytest.raises(ValueError):
            DocIQQAConfig(max_results=0)
        
        with pytest.raises(ValueError):
            DocIQQAConfig(max_context_length=0)


class TestDocIQChangeDetectionConfig:
    """Test DocIQChangeDetectionConfig model"""
    
    def test_create_change_detection_config_defaults(self):
        """Test creating change detection config with default values"""
        config = DocIQChangeDetectionConfig()
        assert config.change_threshold == 0.05
        assert config.enable_trend_analysis is True
        assert config.significance_levels == ["low", "medium", "high"]
    
    def test_change_threshold_validation(self):
        """Test change_threshold validation bounds"""
        # Valid thresholds
        for threshold in [0.0, 0.05, 0.5, 1.0]:
            config = DocIQChangeDetectionConfig(change_threshold=threshold)
            assert config.change_threshold == threshold
        
        # Invalid thresholds
        with pytest.raises(ValueError):
            DocIQChangeDetectionConfig(change_threshold=-0.1)
        
        with pytest.raises(ValueError):
            DocIQChangeDetectionConfig(change_threshold=1.1)
    
    def test_custom_significance_levels(self):
        """Test custom significance levels"""
        custom_levels = ["minor", "moderate", "major", "critical"]
        config = DocIQChangeDetectionConfig(significance_levels=custom_levels)
        assert config.significance_levels == custom_levels


class TestDocIQChromaDBConfig:
    """Test DocIQChromaDBConfig model"""
    
    def test_create_chromadb_config_defaults(self):
        """Test creating ChromaDB config with default values"""
        config = DocIQChromaDBConfig()
        assert config.host == "localhost"
        assert config.port == 8000
        assert config.persist_directory == "/app/data/chromadb"
        assert config.collection_prefix == "dociq"
        assert config.max_batch_size == 1000
    
    def test_create_chromadb_config_custom(self):
        """Test creating ChromaDB config with custom values"""
        config = DocIQChromaDBConfig(
            host="chromadb.example.com",
            port=9000,
            persist_directory="/custom/path/chromadb",
            collection_prefix="custom_dociq",
            max_batch_size=500
        )
        assert config.host == "chromadb.example.com"
        assert config.port == 9000
        assert config.persist_directory == "/custom/path/chromadb"
        assert config.collection_prefix == "custom_dociq"
        assert config.max_batch_size == 500
    
    def test_port_validation(self):
        """Test port validation"""
        # Valid port
        config = DocIQChromaDBConfig(port=8080)
        assert config.port == 8080
        
        # Invalid port
        with pytest.raises(ValueError):
            DocIQChromaDBConfig(port=0)
        
        with pytest.raises(ValueError):
            DocIQChromaDBConfig(port=-1)
    
    def test_max_batch_size_validation(self):
        """Test max_batch_size validation"""
        # Valid batch size
        config = DocIQChromaDBConfig(max_batch_size=100)
        assert config.max_batch_size == 100
        
        # Invalid batch size
        with pytest.raises(ValueError):
            DocIQChromaDBConfig(max_batch_size=0)


class TestDocIQSettingsModel:
    """Test DocIQSettingsModel comprehensive configuration"""
    
    def test_create_settings_model_defaults(self):
        """Test creating settings model with all default values"""
        settings = DocIQSettingsModel()
        
        # Check that all sub-configs are created with defaults
        assert isinstance(settings.llm, DocIQLLMConfig)
        assert isinstance(settings.processing, DocIQProcessingConfig)
        assert isinstance(settings.validation, DocIQValidationConfig)
        assert isinstance(settings.embedding, DocIQEmbeddingConfig)
        assert isinstance(settings.qa, DocIQQAConfig)
        assert isinstance(settings.change_detection, DocIQChangeDetectionConfig)
        assert isinstance(settings.chromadb, DocIQChromaDBConfig)
        
        # Check system metadata defaults
        assert settings.enabled is True
        assert settings.version == "1.0.0"
        assert settings.created_at is None
        assert settings.updated_at is None
        assert settings.updated_by is None
    
    def test_create_settings_model_custom(self):
        """Test creating settings model with custom configurations"""
        custom_llm = DocIQLLMConfig(
            provider=LLMProvider.ANTHROPIC,
            model="claude-3-sonnet",
            temperature=0.1
        )
        custom_processing = DocIQProcessingConfig(
            max_file_size_mb=200,
            max_concurrent_jobs=10
        )
        
        settings = DocIQSettingsModel(
            llm=custom_llm,
            processing=custom_processing,
            enabled=False,
            version="2.0.0",
            updated_by="admin@example.com"
        )
        
        assert settings.llm.provider == LLMProvider.ANTHROPIC
        assert settings.processing.max_file_size_mb == 200
        assert settings.enabled is False
        assert settings.version == "2.0.0"
        assert settings.updated_by == "admin@example.com"
    
    def test_settings_model_nested_validation(self):
        """Test that nested config validation works"""
        # This should fail due to invalid temperature in nested LLM config
        with pytest.raises(ValueError):
            DocIQSettingsModel(
                llm=DocIQLLMConfig(temperature=2.0)  # Invalid temperature
            )
    
    def test_settings_model_serialization(self):
        """Test settings model serialization to dict"""
        settings = DocIQSettingsModel()
        settings_dict = settings.model_dump()
        
        # Check that all sections are present
        assert "llm" in settings_dict
        assert "processing" in settings_dict
        assert "validation" in settings_dict
        assert "embedding" in settings_dict
        assert "qa" in settings_dict
        assert "change_detection" in settings_dict
        assert "chromadb" in settings_dict
        assert "enabled" in settings_dict
        assert "version" in settings_dict
    
    def test_settings_model_from_dict(self):
        """Test creating settings model from dictionary"""
        settings_dict = {
            "llm": {
                "provider": "anthropic",
                "model": "claude-3-sonnet",
                "temperature": 0.2
            },
            "processing": {
                "max_file_size_mb": 150,
                "max_concurrent_jobs": 8
            },
            "enabled": True,
            "version": "1.1.0"
        }
        
        settings = DocIQSettingsModel(**settings_dict)
        assert settings.llm.provider == LLMProvider.ANTHROPIC
        assert settings.llm.model == "claude-3-sonnet"
        assert settings.processing.max_file_size_mb == 150
        assert settings.version == "1.1.0"


class TestDocIQSettingsResponse:
    """Test DocIQSettingsResponse model"""
    
    def test_create_settings_response(self):
        """Test creating settings response"""
        settings = DocIQSettingsModel()
        timestamp = datetime.utcnow()
        
        response = DocIQSettingsResponse(
            settings=settings,
            last_updated=timestamp,
            updated_by="admin@example.com",
            status="active"
        )
        
        assert response.settings == settings
        assert response.last_updated == timestamp
        assert response.updated_by == "admin@example.com"
        assert response.status == "active"
    
    def test_settings_response_defaults(self):
        """Test settings response with default values"""
        settings = DocIQSettingsModel()
        response = DocIQSettingsResponse(settings=settings)
        
        assert response.settings == settings
        assert response.last_updated is None
        assert response.updated_by is None
        assert response.status == "active"


class TestDocIQSettingsUpdateRequest:
    """Test DocIQSettingsUpdateRequest model"""
    
    def test_create_update_request(self):
        """Test creating settings update request"""
        settings = DocIQSettingsModel(version="2.0.0")
        
        request = DocIQSettingsUpdateRequest(
            settings=settings,
            updated_by="user@example.com"
        )
        
        assert request.settings == settings
        assert request.updated_by == "user@example.com"
    
    def test_update_request_optional_fields(self):
        """Test update request with optional fields"""
        settings = DocIQSettingsModel()
        request = DocIQSettingsUpdateRequest(settings=settings)
        
        assert request.settings == settings
        assert request.updated_by is None


class TestDocIQHealthCheck:
    """Test DocIQHealthCheck model"""
    
    def test_create_health_check(self):
        """Test creating health check"""
        timestamp = datetime.utcnow()
        
        health_check = DocIQHealthCheck(
            service="llm_service",
            status="healthy",
            message="Service is running normally",
            last_check=timestamp,
            response_time_ms=150.5
        )
        
        assert health_check.service == "llm_service"
        assert health_check.status == "healthy"
        assert health_check.message == "Service is running normally"
        assert health_check.last_check == timestamp
        assert health_check.response_time_ms == 150.5
    
    def test_health_check_minimal(self):
        """Test health check with minimal required fields"""
        timestamp = datetime.utcnow()
        
        health_check = DocIQHealthCheck(
            service="chromadb",
            status="degraded",
            last_check=timestamp
        )
        
        assert health_check.service == "chromadb"
        assert health_check.status == "degraded"
        assert health_check.message is None
        assert health_check.response_time_ms is None
    
    def test_health_check_status_values(self):
        """Test different health check status values"""
        timestamp = datetime.utcnow()
        statuses = ["healthy", "degraded", "unhealthy"]
        
        for status in statuses:
            health_check = DocIQHealthCheck(
                service=f"service_{status}",
                status=status,
                last_check=timestamp
            )
            assert health_check.status == status


class TestDocIQSystemStatus:
    """Test DocIQSystemStatus model"""
    
    def test_create_system_status(self):
        """Test creating system status"""
        timestamp = datetime.utcnow()
        
        health_checks = [
            DocIQHealthCheck(
                service="llm_service",
                status="healthy",
                last_check=timestamp
            ),
            DocIQHealthCheck(
                service="chromadb",
                status="healthy",
                last_check=timestamp
            )
        ]
        
        system_status = DocIQSystemStatus(
            overall_status="healthy",
            services=health_checks,
            settings_loaded=True,
            chromadb_connected=True,
            last_updated=timestamp
        )
        
        assert system_status.overall_status == "healthy"
        assert len(system_status.services) == 2
        assert system_status.settings_loaded is True
        assert system_status.chromadb_connected is True
        assert system_status.last_updated == timestamp
    
    def test_system_status_degraded(self):
        """Test system status with degraded services"""
        timestamp = datetime.utcnow()
        
        health_checks = [
            DocIQHealthCheck(
                service="llm_service",
                status="healthy",
                last_check=timestamp
            ),
            DocIQHealthCheck(
                service="chromadb",
                status="degraded",
                message="High response times",
                last_check=timestamp,
                response_time_ms=5000.0
            )
        ]
        
        system_status = DocIQSystemStatus(
            overall_status="degraded",
            services=health_checks,
            settings_loaded=True,
            chromadb_connected=True,
            last_updated=timestamp
        )
        
        assert system_status.overall_status == "degraded"
        degraded_service = next(s for s in system_status.services if s.status == "degraded")
        assert degraded_service.message == "High response times"
        assert degraded_service.response_time_ms == 5000.0
    
    def test_system_status_unhealthy(self):
        """Test system status with unhealthy services"""
        timestamp = datetime.utcnow()
        
        health_checks = [
            DocIQHealthCheck(
                service="llm_service",
                status="unhealthy",
                message="Service unavailable",
                last_check=timestamp
            )
        ]
        
        system_status = DocIQSystemStatus(
            overall_status="unhealthy",
            services=health_checks,
            settings_loaded=False,
            chromadb_connected=False,
            last_updated=timestamp
        )
        
        assert system_status.overall_status == "unhealthy"
        assert system_status.settings_loaded is False
        assert system_status.chromadb_connected is False


class TestEnumValidation:
    """Test enum validation for LLM and Embedding providers"""
    
    def test_llm_provider_enum_values(self):
        """Test LLM provider enum values"""
        # Valid providers
        for provider in ["openai", "anthropic", "gemini"]:
            config = DocIQLLMConfig(provider=provider)
            assert config.provider.value == provider
        
        # Invalid provider should raise ValueError
        with pytest.raises(ValueError):
            DocIQLLMConfig(provider="invalid_provider")
    
    def test_embedding_provider_enum_values(self):
        """Test embedding provider enum values"""
        # Valid providers
        for provider in ["openai", "huggingface", "sentence_transformers"]:
            config = DocIQEmbeddingConfig(provider=provider)
            assert config.provider.value == provider
        
        # Invalid provider should raise ValueError
        with pytest.raises(ValueError):
            DocIQEmbeddingConfig(provider="invalid_provider")


class TestPerformanceAndScaleValidation:
    """Test performance-related validation and scale scenarios"""
    
    def test_large_batch_sizes(self):
        """Test configuration with large batch sizes"""
        # Large but reasonable batch sizes
        embedding_config = DocIQEmbeddingConfig(batch_size=10000)
        chromadb_config = DocIQChromaDBConfig(max_batch_size=50000)
        
        assert embedding_config.batch_size == 10000
        assert chromadb_config.max_batch_size == 50000
    
    def test_high_concurrency_settings(self):
        """Test configuration with high concurrency"""
        processing_config = DocIQProcessingConfig(
            max_concurrent_jobs=100,
            max_file_size_mb=1000
        )
        
        assert processing_config.max_concurrent_jobs == 100
        assert processing_config.max_file_size_mb == 1000
    
    def test_timeout_edge_cases(self):
        """Test timeout configurations at edge cases"""
        # Very short timeout
        llm_config = DocIQLLMConfig(timeout=1)
        assert llm_config.timeout == 1
        
        # Very long timeout
        processing_config = DocIQProcessingConfig(extraction_timeout=3600)
        assert processing_config.extraction_timeout == 3600
    
    def test_precision_thresholds(self):
        """Test precision of threshold values"""
        # High precision thresholds
        validation_config = DocIQValidationConfig(confidence_threshold=0.999)
        qa_config = DocIQQAConfig(similarity_threshold=0.001)
        change_config = DocIQChangeDetectionConfig(change_threshold=0.0001)
        
        assert validation_config.confidence_threshold == 0.999
        assert qa_config.similarity_threshold == 0.001
        assert change_config.change_threshold == 0.0001


class TestConfigurationIntegration:
    """Test integration scenarios between different configuration sections"""
    
    def test_consistent_provider_configuration(self):
        """Test consistent provider configuration across LLM and embedding"""
        settings = DocIQSettingsModel(
            llm=DocIQLLMConfig(provider=LLMProvider.OPENAI),
            embedding=DocIQEmbeddingConfig(provider=EmbeddingProvider.OPENAI)
        )
        
        # Both should use OpenAI
        assert settings.llm.provider == LLMProvider.OPENAI
        assert settings.embedding.provider == EmbeddingProvider.OPENAI
    
    def test_processing_and_validation_alignment(self):
        """Test alignment between processing and validation timeouts"""
        settings = DocIQSettingsModel(
            processing=DocIQProcessingConfig(extraction_timeout=300),
            validation=DocIQValidationConfig(validation_timeout=120)
        )
        
        # Validation timeout should be less than extraction timeout
        assert settings.validation.validation_timeout < settings.processing.extraction_timeout
    
    def test_qa_and_embedding_dimension_consistency(self):
        """Test consistency between Q&A context length and embedding dimensions"""
        settings = DocIQSettingsModel(
            embedding=DocIQEmbeddingConfig(dimension=1536),
            qa=DocIQQAConfig(max_context_length=4000)
        )
        
        # Context length should be reasonable relative to embedding dimension
        assert settings.qa.max_context_length > settings.embedding.dimension
    
    def test_chromadb_and_embedding_batch_alignment(self):
        """Test alignment between ChromaDB and embedding batch sizes"""
        settings = DocIQSettingsModel(
            embedding=DocIQEmbeddingConfig(batch_size=100),
            chromadb=DocIQChromaDBConfig(max_batch_size=1000)
        )
        
        # ChromaDB batch size should be >= embedding batch size
        assert settings.chromadb.max_batch_size >= settings.embedding.batch_size