"""
Tests for DocIQ™ Collection Manager

Unit tests for DocIQ™ collection management utilities.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from app.db.collection_manager import DocIQCollectionManager
from app.db.chromadb_client import DocIQChromaDBClient
from app.models.pydantic.dociq_settings_models import DocIQChromaDBConfig


class TestDocIQCollectionManager:
    """Test cases for DocIQ™ collection manager"""
    
    @pytest.fixture
    def mock_chromadb_client(self):
        """Mock ChromaDB client"""
        return MagicMock(spec=DocIQChromaDBClient)
    
    @pytest.fixture
    def collection_manager(self, mock_chromadb_client):
        """Collection manager instance for testing"""
        return DocIQCollectionManager(mock_chromadb_client)
    
    def test_collection_schemas_defined(self, collection_manager):
        """Test that collection schemas are properly defined"""
        schemas = collection_manager.collection_schemas
        
        # Check that standard collections are defined
        assert "financial_documents" in schemas
        assert "balance_sheets" in schemas
        assert "income_statements" in schemas
        assert "cash_flow_statements" in schemas
        assert "regulatory_metadata" in schemas
        
        # Check schema structure
        financial_schema = schemas["financial_documents"]
        assert "description" in financial_schema
        assert "metadata_schema" in financial_schema
        assert "collection_type" in financial_schema
        
        # Check required metadata fields
        metadata_schema = financial_schema["metadata_schema"]
        assert "document_id" in metadata_schema
        assert "filing_type" in metadata_schema
        assert "filing_date" in metadata_schema
        assert metadata_schema["document_id"]["required"] is True
    
    @pytest.mark.asyncio
    async def test_initialize_collections(self, collection_manager, mock_chromadb_client):
        """Test collection initialization"""
        # Mock successful collection creation
        mock_chromadb_client.get_or_create_collection = AsyncMock(return_value=MagicMock())
        
        results = await collection_manager.initialize_collections()
        
        # Should initialize all standard collections
        assert len(results) == 5
        assert all(results.values())  # All should be successful
        
        # Verify client was called for each collection
        assert mock_chromadb_client.get_or_create_collection.call_count == 5
    
    @pytest.mark.asyncio
    async def test_validate_metadata_valid(self, collection_manager):
        """Test metadata validation with valid data"""
        metadata = {
            "document_id": "doc123",
            "filing_type": "10-K",
            "filing_date": "2024-01-01",
            "language": "en",
            "chunk_index": 1,
            "chunk_type": "text"
        }
        
        result = await collection_manager.validate_metadata("financial_documents", metadata)
        
        assert result["valid"] is True
        assert len(result["errors"]) == 0
        assert result["collection_name"] == "financial_documents"
    
    @pytest.mark.asyncio
    async def test_validate_metadata_missing_required(self, collection_manager):
        """Test metadata validation with missing required fields"""
        metadata = {
            "filing_type": "10-K",
            # Missing required document_id
        }
        
        result = await collection_manager.validate_metadata("financial_documents", metadata)
        
        assert result["valid"] is False
        assert len(result["errors"]) > 0
        assert any("document_id" in error for error in result["errors"])
    
    @pytest.mark.asyncio
    async def test_validate_metadata_wrong_type(self, collection_manager):
        """Test metadata validation with wrong field types"""
        metadata = {
            "document_id": "doc123",
            "filing_type": "10-K",
            "filing_date": "2024-01-01",
            "language": "en",
            "chunk_index": "not_an_integer",  # Should be integer
            "chunk_type": "text"
        }
        
        result = await collection_manager.validate_metadata("financial_documents", metadata)
        
        assert result["valid"] is False
        assert any("chunk_index" in error for error in result["errors"])
    
    @pytest.mark.asyncio
    async def test_validate_metadata_unknown_collection(self, collection_manager):
        """Test metadata validation with unknown collection"""
        metadata = {"document_id": "doc123"}
        
        result = await collection_manager.validate_metadata("unknown_collection", metadata)
        
        assert result["valid"] is False
        assert any("Unknown collection" in error for error in result["errors"])
    
    @pytest.mark.asyncio
    async def test_get_collection_schema(self, collection_manager):
        """Test getting collection schema"""
        schema = await collection_manager.get_collection_schema("financial_documents")
        
        assert schema is not None
        assert "description" in schema
        assert "metadata_schema" in schema
        assert "collection_type" in schema
    
    @pytest.mark.asyncio
    async def test_get_collection_schema_unknown(self, collection_manager):
        """Test getting schema for unknown collection"""
        schema = await collection_manager.get_collection_schema("unknown_collection")
        
        assert schema is None
    
    @pytest.mark.asyncio
    async def test_list_collection_schemas(self, collection_manager):
        """Test listing all collection schemas"""
        schemas = await collection_manager.list_collection_schemas()
        
        assert isinstance(schemas, dict)
        assert len(schemas) == 5
        assert "financial_documents" in schemas
        assert "balance_sheets" in schemas
    
    @pytest.mark.asyncio
    async def test_create_backup_schedule(self, collection_manager, mock_chromadb_client):
        """Test creating backup schedule"""
        # Mock existing collections
        mock_chromadb_client.list_collections = AsyncMock(return_value=[
            {"short_name": "financial_documents", "count": 100},
            {"short_name": "balance_sheets", "count": 50}
        ])
        
        collection_names = ["financial_documents", "balance_sheets"]
        backup_directory = "/tmp/backups"
        schedule_config = {"frequency": "daily", "time": "02:00"}
        
        with patch('os.makedirs') as mock_makedirs:
            backup_plan = await collection_manager.create_backup_schedule(
                collection_names, backup_directory, schedule_config
            )
        
        assert backup_plan["collections"] == collection_names
        assert backup_plan["backup_directory"] == backup_directory
        assert backup_plan["schedule"] == schedule_config
        assert backup_plan["status"] == "active"
        mock_makedirs.assert_called_once_with(backup_directory, exist_ok=True)
    
    @pytest.mark.asyncio
    async def test_perform_collection_maintenance(self, collection_manager, mock_chromadb_client):
        """Test collection maintenance operations"""
        # Mock collection statistics
        mock_stats = {
            "collection_name": "test_dociq_financial_documents",
            "total_documents": 100,
            "metadata_fields": ["document_id", "filing_type", "filing_date"]
        }
        mock_chromadb_client.get_collection_statistics = AsyncMock(return_value=mock_stats)
        
        # Mock collection for validation
        mock_collection = MagicMock()
        mock_collection.get.return_value = {
            "metadatas": [
                {"document_id": "doc1", "filing_type": "10-K", "filing_date": "2024-01-01"},
                {"document_id": "doc2", "filing_type": "10-Q", "filing_date": "2024-02-01"}
            ]
        }
        mock_chromadb_client.get_or_create_collection = AsyncMock(return_value=mock_collection)
        
        results = await collection_manager.perform_collection_maintenance("financial_documents")
        
        assert results["collection_name"] == "financial_documents"
        assert "started_at" in results
        assert "completed_at" in results
        assert len(results["operations"]) >= 2
        assert results["pre_maintenance_stats"] == mock_stats
    
    @pytest.mark.asyncio
    async def test_get_collection_health_report(self, collection_manager, mock_chromadb_client):
        """Test generating collection health report"""
        # Mock collections list
        mock_collections = [
            {"short_name": "financial_documents", "count": 100},
            {"short_name": "balance_sheets", "count": 0}  # Empty collection
        ]
        mock_chromadb_client.list_collections = AsyncMock(return_value=mock_collections)
        
        # Mock statistics for each collection
        def mock_get_stats(collection_name):
            if collection_name == "financial_documents":
                return {
                    "total_documents": 100,
                    "metadata_fields": ["document_id", "filing_type", "filing_date", "language"]
                }
            else:  # balance_sheets
                return {
                    "total_documents": 0,
                    "metadata_fields": ["document_id"]
                }
        
        mock_chromadb_client.get_collection_statistics = AsyncMock(side_effect=mock_get_stats)
        
        health_report = await collection_manager.get_collection_health_report()
        
        assert health_report["overall_status"] == "warning"  # Due to empty collection
        assert len(health_report["collections"]) == 2
        assert health_report["summary"]["total_collections"] == 2
        assert health_report["summary"]["healthy_collections"] == 1
        assert health_report["summary"]["warning_collections"] == 1
        assert health_report["summary"]["total_documents"] == 100
        
        # Check individual collection health
        financial_health = next(
            col for col in health_report["collections"] 
            if col["name"] == "financial_documents"
        )
        assert financial_health["status"] == "healthy"
        
        balance_health = next(
            col for col in health_report["collections"] 
            if col["name"] == "balance_sheets"
        )
        assert balance_health["status"] == "warning"
        assert "Collection is empty" in balance_health["issues"]