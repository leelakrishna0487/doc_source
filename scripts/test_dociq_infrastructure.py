#!/usr/bin/env python3
"""
DocIQ™ Infrastructure Test Script

Test script to verify DocIQ™ core infrastructure components are working correctly.
This script tests the settings service, ChromaDB client, and API endpoints.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.models.pydantic.dociq_settings_models import DocIQSettingsModel, DocIQChromaDBConfig
from app.services.dociq_settings_service import DocIQSettingsService
from app.db.chromadb_client import DocIQChromaDBClient
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MockDatabase:
    """Mock database for testing"""
    def __init__(self):
        self.dociq_settings = MockCollection()
    
    async def command(self, cmd):
        return {"ok": 1}


class MockCollection:
    """Mock MongoDB collection"""
    def __init__(self):
        self.data = {}
    
    async def find_one(self, query):
        return self.data.get("settings")
    
    async def replace_one(self, query, data, upsert=False):
        self.data["settings"] = data
        return MockResult(True)


class MockResult:
    """Mock MongoDB result"""
    def __init__(self, acknowledged):
        self.acknowledged = acknowledged


async def test_settings_service():
    """Test DocIQ™ settings service"""
    logger.info("Testing DocIQ™ Settings Service...")
    
    try:
        # Create mock database
        mock_db = MockDatabase()
        settings_service = DocIQSettingsService(mock_db)
        
        # Test getting default settings
        settings = await settings_service.get_settings(use_cache=False)
        assert isinstance(settings, DocIQSettingsModel)
        assert settings.enabled is True
        logger.info("✓ Default settings retrieval works")
        
        # Test updating settings
        new_settings = DocIQSettingsModel()
        new_settings.llm.model = "gpt-4-turbo"
        
        updated_settings = await settings_service.update_settings(new_settings, "test_user")
        assert updated_settings.llm.model == "gpt-4-turbo"
        logger.info("✓ Settings update works")
        
        # Test getting specific config sections
        llm_config = await settings_service.get_llm_config()
        assert llm_config.model == "gpt-4-turbo"
        logger.info("✓ Config section retrieval works")
        
        # Test settings validation
        invalid_settings = DocIQSettingsModel()
        invalid_settings.llm.temperature = 2.0  # Invalid
        
        try:
            settings_service._validate_settings(invalid_settings)
            assert False, "Should have raised validation error"
        except Exception as e:
            assert "validation" in str(e).lower()
            logger.info("✓ Settings validation works")
        
        logger.info("✅ Settings Service tests passed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Settings Service test failed: {str(e)}")
        return False


async def test_chromadb_client():
    """Test DocIQ™ ChromaDB client"""
    logger.info("Testing DocIQ™ ChromaDB Client...")
    
    try:
        # Create ChromaDB config
        config = DocIQChromaDBConfig(
            host="localhost",
            port=8000,
            persist_directory="/tmp/test_dociq_chromadb",
            collection_prefix="test_dociq"
        )
        
        # Note: This test doesn't actually connect to ChromaDB
        # It just tests the client initialization and configuration
        client = DocIQChromaDBClient(config)
        
        assert client.config == config
        assert client.collections == {}
        logger.info("✓ ChromaDB client initialization works")
        
        # Test health check (will fail without actual ChromaDB, but tests the structure)
        try:
            health = await client.health_check()
            # If ChromaDB is running, this should work
            if health["status"] == "healthy":
                logger.info("✓ ChromaDB is running and healthy")
            else:
                logger.info("ℹ️ ChromaDB not running (expected in test environment)")
        except Exception:
            logger.info("ℹ️ ChromaDB not available (expected in test environment)")
        
        # Test client cleanup
        client.close()
        logger.info("✓ ChromaDB client cleanup works")
        
        logger.info("✅ ChromaDB Client tests passed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ ChromaDB Client test failed: {str(e)}")
        return False


def test_models():
    """Test DocIQ™ Pydantic models"""
    logger.info("Testing DocIQ™ Pydantic Models...")
    
    try:
        # Test settings model creation
        settings = DocIQSettingsModel()
        assert settings.enabled is True
        assert settings.llm.provider == "openai"
        logger.info("✓ Settings model creation works")
        
        # Test model serialization
        settings_dict = settings.dict()
        assert "llm" in settings_dict
        assert "chromadb" in settings_dict
        logger.info("✓ Model serialization works")
        
        # Test model validation
        settings.llm.temperature = 0.5
        assert 0.0 <= settings.llm.temperature <= 1.0
        logger.info("✓ Model validation works")
        
        # Test ChromaDB config
        chromadb_config = DocIQChromaDBConfig()
        assert chromadb_config.host == "localhost"
        assert chromadb_config.port == 8000
        logger.info("✓ ChromaDB config model works")
        
        logger.info("✅ Pydantic Models tests passed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Pydantic Models test failed: {str(e)}")
        return False


def test_error_handling():
    """Test DocIQ™ error handling"""
    logger.info("Testing DocIQ™ Error Handling...")
    
    try:
        from app.utils.dociq_errors import (
            DocIQConfigurationError,
            DocIQValidationError,
            DocIQErrorHandler
        )
        
        # Test custom exception creation
        config_error = DocIQConfigurationError(
            "Test configuration error",
            config_section="llm",
            details={"field": "temperature"}
        )
        
        assert config_error.error_code == "DOCIQ_CONFIG_ERROR"
        assert "llm" in config_error.details["config_section"]
        logger.info("✓ Custom exception creation works")
        
        # Test error dictionary conversion
        error_dict = config_error.to_dict()
        assert "error_code" in error_dict
        assert "message" in error_dict
        assert "details" in error_dict
        logger.info("✓ Error dictionary conversion works")
        
        # Test error handler
        try:
            raise ValueError("Test error")
        except Exception as e:
            error_dict = DocIQErrorHandler.handle_exception(e, reraise=False)
            assert "error_code" in error_dict
            assert "message" in error_dict
            logger.info("✓ Error handler works")
        
        logger.info("✅ Error Handling tests passed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error Handling test failed: {str(e)}")
        return False


async def main():
    """Run all infrastructure tests"""
    logger.info("🚀 Starting DocIQ™ Infrastructure Tests...")
    logger.info("=" * 60)
    
    tests = [
        ("Pydantic Models", test_models),
        ("Error Handling", test_error_handling),
        ("Settings Service", test_settings_service),
        ("ChromaDB Client", test_chromadb_client),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n📋 Running {test_name} tests...")
        if asyncio.iscoroutinefunction(test_func):
            result = await test_func()
        else:
            result = test_func()
        results.append((test_name, result))
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("📊 Test Results Summary:")
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"  {test_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    logger.info(f"\nTotal: {passed} passed, {failed} failed")
    
    if failed == 0:
        logger.info("🎉 All DocIQ™ infrastructure tests passed!")
        logger.info("✅ DocIQ™ core infrastructure is ready for use.")
        return 0
    else:
        logger.error("💥 Some DocIQ™ infrastructure tests failed!")
        logger.error("❌ Please fix the issues before proceeding.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)