"""
Integration Tests for DocIQ™ API

Integration tests for DocIQ™ settings API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, MagicMock

from app.api.main import app
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel


class TestDocIQSettingsAPI:
    """Integration tests for DocIQ™ settings API"""
    
    @pytest.fixture
    def client(self):
        """Test client for FastAPI app"""
        return TestClient(app)
    
    @pytest.fixture
    def mock_db_dependency(self):
        """Mock database dependency"""
        mock_db = MagicMock()
        mock_db.dociq_settings = AsyncMock()
        
        # Override the database dependency
        from app.api.dociq.settings import get_database
        app.dependency_overrides[get_database] = lambda: mock_db
        
        yield mock_db
        
        # Clean up
        app.dependency_overrides.clear()
    
    def test_get_settings_default(self, client, mock_db_dependency):
        """Test getting default settings when none exist"""
        # Mock empty database response
        mock_db_dependency.dociq_settings.find_one.return_value = None
        
        response = client.get("/api/dociq/settings/")
        
        assert response.status_code == 200
        data = response.json()
        assert "settings" in data
        assert data["status"] == "default"
        assert data["settings"]["enabled"] is True
    
    def test_get_settings_from_database(self, client, mock_db_dependency):
        """Test getting settings from database"""
        # Mock database response with settings
        mock_settings = {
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
            "updated_by": "test_user"
        }
        mock_db_dependency.dociq_settings.find_one.return_value = mock_settings
        
        response = client.get("/api/dociq/settings/")
        
        assert response.status_code == 200
        data = response.json()
        assert "settings" in data
        assert data["status"] == "active"
        assert data["settings"]["llm"]["model"] == "gpt-4"
        assert data["updated_by"] == "test_user"
    
    def test_update_settings_success(self, client, mock_db_dependency):
        """Test successful settings update"""
        # Mock database operations
        mock_db_dependency.dociq_settings.find_one.return_value = None  # No existing settings
        mock_db_dependency.dociq_settings.replace_one.return_value = MagicMock(acknowledged=True)
        
        # Create update request
        update_data = {
            "settings": DocIQSettingsModel().dict(),
            "updated_by": "test_user"
        }
        
        response = client.put("/api/dociq/settings/", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "settings" in data
        assert data["updated_by"] == "test_user"
        assert data["status"] == "active"
    
    def test_reset_settings(self, client, mock_db_dependency):
        """Test resetting settings to defaults"""
        # Mock database operations
        mock_db_dependency.dociq_settings.replace_one.return_value = MagicMock(acknowledged=True)
        
        response = client.post("/api/dociq/settings/reset")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "reset to defaults" in data["message"]
    
    def test_health_status(self, client, mock_db_dependency):
        """Test health status endpoint"""
        # Mock database ping
        mock_db_dependency.command.return_value = {"ok": 1}
        mock_db_dependency.dociq_settings.find_one.return_value = {"active": True}
        
        response = client.get("/api/dociq/settings/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "overall_status" in data
        assert "services" in data
        assert "settings_loaded" in data
        assert "chromadb_connected" in data
    
    def test_validate_settings(self, client, mock_db_dependency):
        """Test settings validation endpoint"""
        # Mock valid settings in database
        mock_settings = {
            "llm": {"provider": "openai", "model": "gpt-4", "temperature": 0.0, "max_tokens": 8000, "timeout": 300},
            "processing": {"max_file_size_mb": 100, "max_concurrent_jobs": 5, "extraction_timeout": 300, "retry_attempts": 3, "chunk_size": 1000, "chunk_overlap": 200},
            "validation": {"strict_validation": True, "confidence_threshold": 0.8, "enable_cross_validation": True, "validation_timeout": 120},
            "embedding": {"provider": "openai", "model": "text-embedding-ada-002", "dimension": 1536, "batch_size": 100},
            "qa": {"similarity_threshold": 0.7, "max_results": 10, "max_context_length": 4000, "enable_follow_ups": True},
            "change_detection": {"change_threshold": 0.05, "enable_trend_analysis": True, "significance_levels": ["low", "medium", "high"]},
            "chromadb": {"host": "localhost", "port": 8000, "persist_directory": "/app/data/chromadb", "collection_prefix": "dociq", "max_batch_size": 1000},
            "enabled": True,
            "version": "1.0.0",
            "active": True
        }
        mock_db_dependency.dociq_settings.find_one.return_value = mock_settings
        
        response = client.get("/api/dociq/settings/validate")
        
        assert response.status_code == 200
        data = response.json()
        assert data["valid"] is True
        assert len(data["errors"]) == 0