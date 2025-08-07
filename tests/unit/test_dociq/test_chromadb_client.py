"""
Tests for DocIQ™ ChromaDB Client

Unit tests for DocIQ™ ChromaDB integration and vector operations.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from app.db.chromadb_client import DocIQChromaDBClient
from app.models.pydantic.dociq_settings_models import DocIQChromaDBConfig


class TestDocIQChromaDBClient:
    """Test cases for DocIQ™ ChromaDB client"""
    
    @pytest.fixture
    def chromadb_config(self):
        """ChromaDB configuration for testing"""
        return DocIQChromaDBConfig(
            host="localhost",
            port=8000,
            persist_directory="/tmp/test_chromadb",
            collection_prefix="test_dociq",
            max_batch_size=100
        )
    
    @pytest.fixture
    def mock_chromadb_client(self):
        """Mock ChromaDB client"""
        with patch('app.db.chromadb_client.chromadb') as mock_chromadb:
            mock_client = MagicMock()
            mock_chromadb.PersistentClient.return_value = mock_client
            yield mock_client
    
    def test_client_initialization(self, chromadb_config, mock_chromadb_client):
        """Test ChromaDB client initialization"""
        client = DocIQChromaDBClient(chromadb_config)
        
        assert client.config == chromadb_config
        assert client.client is not None
        assert client.collections == {}
    
    @pytest.mark.asyncio
    async def test_health_check_healthy(self, chromadb_config, mock_chromadb_client):
        """Test health check when ChromaDB is healthy"""
        # Mock successful list_collections call
        mock_chromadb_client.list_collections.return_value = []
        
        client = DocIQChromaDBClient(chromadb_config)
        health = await client.health_check()
        
        assert health["status"] == "healthy"
        assert "collections_count" in health
        assert "timestamp" in health
    
    @pytest.mark.asyncio
    async def test_health_check_unhealthy(self, chromadb_config, mock_chromadb_client):
        """Test health check when ChromaDB is unhealthy"""
        # Mock failed list_collections call
        mock_chromadb_client.list_collections.side_effect = Exception("Connection failed")
        
        client = DocIQChromaDBClient(chromadb_config)
        health = await client.health_check()
        
        assert health["status"] == "unhealthy"
        assert "error" in health
        assert "Connection failed" in health["error"]
    
    @pytest.mark.asyncio
    async def test_get_or_create_collection_new(self, chromadb_config, mock_chromadb_client):
        """Test creating a new collection"""
        # Mock collection creation
        mock_collection = MagicMock()
        mock_chromadb_client.get_collection.side_effect = Exception("Collection not found")
        mock_chromadb_client.create_collection.return_value = mock_collection
        
        client = DocIQChromaDBClient(chromadb_config)
        collection = await client.get_or_create_collection("financial_docs")
        
        assert collection == mock_collection
        # Check that create_collection was called with enhanced metadata
        call_args = mock_chromadb_client.create_collection.call_args
        assert call_args[1]["name"] == "test_dociq_financial_docs"
        assert "created_at" in call_args[1]["metadata"]
        assert "dociq_version" in call_args[1]["metadata"]
        assert "collection_type" in call_args[1]["metadata"]
    
    @pytest.mark.asyncio
    async def test_get_or_create_collection_existing(self, chromadb_config, mock_chromadb_client):
        """Test getting an existing collection"""
        # Mock existing collection
        mock_collection = MagicMock()
        mock_chromadb_client.get_collection.return_value = mock_collection
        
        client = DocIQChromaDBClient(chromadb_config)
        collection = await client.get_or_create_collection("financial_docs")
        
        assert collection == mock_collection
        # Check that get_collection was called with enhanced parameters
        call_args = mock_chromadb_client.get_collection.call_args
        assert call_args[1]["name"] == "test_dociq_financial_docs"
        assert "embedding_function" in call_args[1]
        mock_chromadb_client.create_collection.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_add_embeddings(self, chromadb_config, mock_chromadb_client):
        """Test adding embeddings to collection"""
        # Mock collection
        mock_collection = MagicMock()
        mock_chromadb_client.get_collection.return_value = mock_collection
        
        client = DocIQChromaDBClient(chromadb_config)
        
        # Test data
        embeddings = [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]
        documents = ["doc1", "doc2"]
        metadatas = [{"type": "financial"}, {"type": "financial"}]
        ids = ["id1", "id2"]
        
        result = await client.add_embeddings(
            "financial_docs", embeddings, documents, metadatas, ids
        )
        
        assert result is True
        mock_collection.add.assert_called_once_with(
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
    
    @pytest.mark.asyncio
    async def test_query_embeddings(self, chromadb_config, mock_chromadb_client):
        """Test querying embeddings from collection"""
        # Mock collection and query results
        mock_collection = MagicMock()
        mock_results = {"documents": [["doc1"]], "metadatas": [[{"type": "financial"}]]}
        mock_collection.query.return_value = mock_results
        mock_chromadb_client.get_collection.return_value = mock_collection
        
        client = DocIQChromaDBClient(chromadb_config)
        
        query_embeddings = [[0.1, 0.2, 0.3]]
        results = await client.query_embeddings("financial_docs", query_embeddings, n_results=5)
        
        assert results == mock_results
        mock_collection.query.assert_called_once_with(
            query_embeddings=query_embeddings,
            n_results=5,
            where=None,
            include=["documents", "metadatas", "distances"]
        )
    
    @pytest.mark.asyncio
    async def test_delete_embeddings(self, chromadb_config, mock_chromadb_client):
        """Test deleting embeddings from collection"""
        # Mock collection
        mock_collection = MagicMock()
        mock_chromadb_client.get_collection.return_value = mock_collection
        
        client = DocIQChromaDBClient(chromadb_config)
        
        ids = ["id1", "id2"]
        result = await client.delete_embeddings("financial_docs", ids)
        
        assert result is True
        mock_collection.delete.assert_called_once_with(ids=ids)
    
    @pytest.mark.asyncio
    async def test_get_collection_info(self, chromadb_config, mock_chromadb_client):
        """Test getting collection information"""
        # Mock collection
        mock_collection = MagicMock()
        mock_collection.name = "test_dociq_financial_docs"
        mock_collection.count.return_value = 100
        mock_collection.metadata = {"created": "2024-01-01"}
        mock_chromadb_client.get_collection.return_value = mock_collection
        
        client = DocIQChromaDBClient(chromadb_config)
        info = await client.get_collection_info("financial_docs")
        
        assert info["name"] == "test_dociq_financial_docs"
        assert info["count"] == 100
        assert info["metadata"] == {"created": "2024-01-01"}
    
    @pytest.mark.asyncio
    async def test_list_collections(self, chromadb_config, mock_chromadb_client):
        """Test listing all collections"""
        # Mock collections
        mock_collection1 = MagicMock()
        mock_collection1.name = "test_dociq_financial"
        mock_collection1.count.return_value = 50
        mock_collection1.metadata = {}
        
        mock_collection2 = MagicMock()
        mock_collection2.name = "other_collection"  # Should be filtered out
        mock_collection2.count.return_value = 25
        mock_collection2.metadata = {}
        
        mock_chromadb_client.list_collections.return_value = [mock_collection1, mock_collection2]
        
        client = DocIQChromaDBClient(chromadb_config)
        collections = await client.list_collections()
        
        # Should only return collections with the correct prefix
        assert len(collections) == 1
        assert collections[0]["name"] == "test_dociq_financial"
        assert collections[0]["count"] == 50
    
    @pytest.mark.asyncio
    async def test_delete_collection(self, chromadb_config, mock_chromadb_client):
        """Test collection deletion"""
        client = DocIQChromaDBClient(chromadb_config)
        client.collections["test_dociq_financial"] = MagicMock()
        
        result = await client.delete_collection("financial")
        
        assert result is True
        mock_chromadb_client.delete_collection.assert_called_once_with("test_dociq_financial")
        assert "test_dociq_financial" not in client.collections
    
    @pytest.mark.asyncio
    async def test_backup_collection(self, chromadb_config, mock_chromadb_client):
        """Test collection backup"""
        # Mock collection and data
        mock_collection = MagicMock()
        mock_collection.name = "test_dociq_financial"
        mock_collection.metadata = {"created": "2024-01-01"}
        mock_collection.count.return_value = 10
        mock_collection.get.return_value = {
            "ids": ["id1", "id2"],
            "documents": ["doc1", "doc2"],
            "metadatas": [{"type": "financial"}, {"type": "financial"}],
            "embeddings": [[0.1, 0.2], [0.3, 0.4]]
        }
        mock_chromadb_client.get_collection.return_value = mock_collection
        
        client = DocIQChromaDBClient(chromadb_config)
        
        with patch('builtins.open', create=True) as mock_open:
            with patch('os.makedirs') as mock_makedirs:
                with patch('json.dump') as mock_json_dump:
                    result = await client.backup_collection("financial", "/tmp/backup.json")
                    
                    assert result is True
                    mock_makedirs.assert_called_once()
                    mock_open.assert_called_once_with("/tmp/backup.json", 'w')
                    mock_json_dump.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_collection_statistics(self, chromadb_config, mock_chromadb_client):
        """Test collection statistics"""
        # Mock collection
        mock_collection = MagicMock()
        mock_collection.name = "test_dociq_financial"
        mock_collection.count.return_value = 100
        mock_collection.metadata = {"created": "2024-01-01"}
        mock_collection.get.return_value = {
            "metadatas": [
                {"filing_type": "10-K", "filing_date": "2024-01-01"},
                {"filing_type": "10-Q", "filing_date": "2024-02-01"}
            ]
        }
        mock_chromadb_client.get_collection.return_value = mock_collection
        
        client = DocIQChromaDBClient(chromadb_config)
        stats = await client.get_collection_statistics("financial")
        
        assert stats["collection_name"] == "test_dociq_financial"
        assert stats["total_documents"] == 100
        assert "10-K" in stats["document_types"]
        assert "10-Q" in stats["document_types"]
    
    @pytest.mark.asyncio
    async def test_query_with_metadata_filters(self, chromadb_config, mock_chromadb_client):
        """Test querying with metadata filters"""
        # Mock collection and results
        mock_collection = MagicMock()
        mock_results = {"documents": [["doc1"]], "metadatas": [[{"filing_type": "10-K"}]]}
        mock_collection.query.return_value = mock_results
        mock_chromadb_client.get_collection.return_value = mock_collection
        
        client = DocIQChromaDBClient(chromadb_config)
        
        metadata_filters = {
            "filing_type": "10-K",
            "filing_date": {"$gte": "2024-01-01"}
        }
        query_embeddings = [[0.1, 0.2, 0.3]]
        
        results = await client.query_with_metadata_filters(
            "financial", query_embeddings, metadata_filters
        )
        
        assert results == mock_results
        # Verify the where clause was built correctly
        call_args = mock_collection.query.call_args
        where_clause = call_args[1]["where"]
        assert where_clause["filing_type"] == "10-K"
        assert where_clause["filing_date"]["$gte"] == "2024-01-01"
    
    @pytest.mark.asyncio
    async def test_create_financial_document_collections(self, chromadb_config, mock_chromadb_client):
        """Test creating standard financial document collections"""
        mock_collection = MagicMock()
        mock_chromadb_client.get_collection.side_effect = Exception("Not found")
        mock_chromadb_client.create_collection.return_value = mock_collection
        
        client = DocIQChromaDBClient(chromadb_config)
        results = await client.create_financial_document_collections()
        
        # Should create 4 standard collections
        assert len(results) == 4
        assert "financial_documents" in results
        assert "balance_sheets" in results
        assert "income_statements" in results
        assert "cash_flow_statements" in results
        
        # All should be successful
        assert all(results.values())
    
    def test_client_close(self, chromadb_config, mock_chromadb_client):
        """Test client cleanup"""
        client = DocIQChromaDBClient(chromadb_config)
        client.collections["test"] = MagicMock()
        
        client.close()
        
        assert len(client.collections) == 0