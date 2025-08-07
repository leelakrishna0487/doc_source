"""
Integration tests for ChromaDB operations in DocIQ™

Tests the complete ChromaDB integration including:
- Collection management
- Embedding storage and retrieval
- Metadata filtering
- Vector search operations
- Performance and scale testing
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import List, Dict, Any
import numpy as np
from datetime import datetime, date

from app.db.chromadb_client import DocIQChromaDBClient
from app.db.collection_manager import DocIQCollectionManager
from app.models.pydantic.dociq_settings_models import DocIQChromaDBConfig
from app.models.pydantic.financial_models import DocumentMetadata, FilingType, CurrencyCode


class TestChromaDBIntegration:
    """Integration test suite for ChromaDB operations"""
    
    @pytest.fixture
    def chromadb_config(self):
        """ChromaDB configuration for testing"""
        return DocIQChromaDBConfig(
            host="localhost",
            port=8000,
            persist_directory="/tmp/test_chromadb",
            collection_prefix="test_dociq",
            max_batch_size=1000
        )
    
    @pytest.fixture
    def mock_chromadb_client(self):
        """Mock ChromaDB client"""
        client = Mock()
        
        # Mock collection operations
        mock_collection = Mock()
        mock_collection.add = Mock()
        mock_collection.query = Mock()
        mock_collection.update = Mock()
        mock_collection.delete = Mock()
        mock_collection.get = Mock()
        mock_collection.count = Mock(return_value=0)
        
        client.get_or_create_collection = Mock(return_value=mock_collection)
        client.get_collection = Mock(return_value=mock_collection)
        client.list_collections = Mock(return_value=[])
        client.delete_collection = Mock()
        
        return client, mock_collection
    
    @pytest.fixture
    def dociq_client(self, chromadb_config, mock_chromadb_client):
        """DocIQ ChromaDB client instance"""
        client, mock_collection = mock_chromadb_client
        
        with patch('chromadb.Client', return_value=client):
            dociq_client = DocIQChromaDBClient(chromadb_config)
            dociq_client._collections_cache = {"financial_documents": mock_collection}
            return dociq_client, mock_collection
    
    @pytest.fixture
    def collection_manager(self, dociq_client):
        """Collection manager instance"""
        client, mock_collection = dociq_client
        return DocIQCollectionManager(client), mock_collection
    
    @pytest.fixture
    def sample_document_metadata(self):
        """Sample document metadata for testing"""
        return DocumentMetadata(
            document_id="doc_001",
            document_title="Annual Report 2023",
            company_name="Test Company Inc.",
            company_ticker="TEST",
            filing_type=FilingType.FORM_10K,
            filing_date=date(2024, 3, 15),
            period_ended_on=date(2023, 12, 31),
            language="en",
            currency_presentation=CurrencyCode.USD,
            confidence_score=0.92,
            page_count=150
        )
    
    @pytest.fixture
    def sample_embeddings(self):
        """Sample embeddings data"""
        return [
            {
                "id": "chunk_001",
                "embedding": np.random.rand(1536).tolist(),
                "content": "The company reported total assets of $1.2 billion as of December 31, 2023.",
                "metadata": {
                    "document_id": "doc_001",
                    "page_number": 45,
                    "section": "Balance Sheet",
                    "chunk_index": 0
                }
            },
            {
                "id": "chunk_002", 
                "embedding": np.random.rand(1536).tolist(),
                "content": "Revenue for fiscal year 2023 was $500 million, representing 15% growth.",
                "metadata": {
                    "document_id": "doc_001",
                    "page_number": 32,
                    "section": "Income Statement",
                    "chunk_index": 1
                }
            }
        ]
    
    @pytest.mark.asyncio
    async def test_client_initialization(self, chromadb_config):
        """Test ChromaDB client initialization"""
        with patch('chromadb.Client') as mock_client_class:
            mock_client = Mock()
            mock_client_class.return_value = mock_client
            
            client = DocIQChromaDBClient(chromadb_config)
            
            assert client.config == chromadb_config
            assert client.collection_prefix == "test_dociq"
            assert client.max_batch_size == 1000
            
            # Verify ChromaDB client was initialized
            mock_client_class.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_collection_success(self, dociq_client, sample_document_metadata):
        """Test successful collection creation"""
        client, mock_collection = dociq_client
        
        # Create collection
        collection_name = await client.create_collection(
            name="financial_documents",
            metadata_schema=sample_document_metadata.model_dump()
        )
        
        assert collection_name == "test_dociq_financial_documents"
        
        # Verify ChromaDB collection was created
        client.client.get_or_create_collection.assert_called_once()
        call_args = client.client.get_or_create_collection.call_args
        assert call_args[1]["name"] == "test_dociq_financial_documents"
    
    @pytest.mark.asyncio
    async def test_add_embeddings_success(self, dociq_client, sample_embeddings):
        """Test successful embedding addition"""
        client, mock_collection = dociq_client
        
        # Add embeddings
        result = await client.add_embeddings(
            collection_name="financial_documents",
            embeddings=sample_embeddings
        )
        
        assert result["success"] is True
        assert result["added_count"] == 2
        
        # Verify ChromaDB add was called
        mock_collection.add.assert_called_once()
        call_args = mock_collection.add.call_args
        assert len(call_args[1]["ids"]) == 2
        assert len(call_args[1]["embeddings"]) == 2
        assert len(call_args[1]["documents"]) == 2
        assert len(call_args[1]["metadatas"]) == 2
    
    @pytest.mark.asyncio
    async def test_add_embeddings_batch_processing(self, dociq_client):
        """Test batch processing of large embedding sets"""
        client, mock_collection = dociq_client
        client.max_batch_size = 2  # Small batch size for testing
        
        # Create large embedding set
        large_embeddings = [
            {
                "id": f"chunk_{i:03d}",
                "embedding": np.random.rand(1536).tolist(),
                "content": f"Content chunk {i}",
                "metadata": {"document_id": "doc_001", "chunk_index": i}
            }
            for i in range(5)  # 5 embeddings, batch size 2
        ]
        
        # Add embeddings
        result = await client.add_embeddings(
            collection_name="financial_documents",
            embeddings=large_embeddings
        )
        
        assert result["success"] is True
        assert result["added_count"] == 5
        assert result["batch_count"] == 3  # 3 batches (2+2+1)
        
        # Verify multiple batch calls
        assert mock_collection.add.call_count == 3
    
    @pytest.mark.asyncio
    async def test_query_with_metadata_filters(self, dociq_client):
        """Test querying with metadata filters"""
        client, mock_collection = dociq_client
        
        # Mock query response
        mock_collection.query.return_value = {
            "ids": [["chunk_001", "chunk_002"]],
            "distances": [[0.2, 0.3]],
            "documents": [["Content 1", "Content 2"]],
            "metadatas": [[
                {"document_id": "doc_001", "page_number": 45},
                {"document_id": "doc_001", "page_number": 32}
            ]]
        }
        
        # Query with filters
        results = await client.query_with_metadata_filters(
            collection_name="financial_documents",
            query_text="total assets",
            metadata_filters={
                "document_id": {"$eq": "doc_001"},
                "page_number": {"$gte": 30}
            },
            n_results=10
        )
        
        assert "documents" in results
        assert "metadatas" in results
        assert "distances" in results
        assert len(results["documents"][0]) == 2
        
        # Verify query was called with correct parameters
        mock_collection.query.assert_called_once()
        call_args = mock_collection.query.call_args
        assert call_args[1]["query_texts"] == ["total assets"]
        assert call_args[1]["n_results"] == 10
        assert "where" in call_args[1]
    
    @pytest.mark.asyncio
    async def test_query_by_document_ids(self, dociq_client):
        """Test querying by specific document IDs"""
        client, mock_collection = dociq_client
        
        # Mock query response
        mock_collection.query.return_value = {
            "ids": [["chunk_001"]],
            "distances": [[0.15]],
            "documents": [["Relevant content"]],
            "metadatas": [[{"document_id": "doc_001"}]]
        }
        
        # Query by document IDs
        results = await client.query_by_document_ids(
            collection_name="financial_documents",
            query_text="revenue growth",
            document_ids=["doc_001", "doc_002"],
            n_results=5
        )
        
        assert len(results["documents"][0]) == 1
        
        # Verify filter was applied
        call_args = mock_collection.query.call_args
        where_clause = call_args[1]["where"]
        assert "document_id" in where_clause
        assert where_clause["document_id"]["$in"] == ["doc_001", "doc_002"]
    
    @pytest.mark.asyncio
    async def test_update_embeddings(self, dociq_client):
        """Test updating existing embeddings"""
        client, mock_collection = dociq_client
        
        # Update embeddings
        updates = [
            {
                "id": "chunk_001",
                "embedding": np.random.rand(1536).tolist(),
                "content": "Updated content",
                "metadata": {"document_id": "doc_001", "updated": True}
            }
        ]
        
        result = await client.update_embeddings(
            collection_name="financial_documents",
            updates=updates
        )
        
        assert result["success"] is True
        assert result["updated_count"] == 1
        
        # Verify update was called
        mock_collection.update.assert_called_once()
        call_args = mock_collection.update.call_args
        assert call_args[1]["ids"] == ["chunk_001"]
    
    @pytest.mark.asyncio
    async def test_delete_embeddings_by_document_id(self, dociq_client):
        """Test deleting embeddings by document ID"""
        client, mock_collection = dociq_client
        
        # Delete embeddings
        result = await client.delete_embeddings_by_document_id(
            collection_name="financial_documents",
            document_id="doc_001"
        )
        
        assert result["success"] is True
        
        # Verify delete was called with correct filter
        mock_collection.delete.assert_called_once()
        call_args = mock_collection.delete.call_args
        where_clause = call_args[1]["where"]
        assert where_clause["document_id"] == "doc_001"
    
    @pytest.mark.asyncio
    async def test_get_collection_stats(self, dociq_client):
        """Test getting collection statistics"""
        client, mock_collection = dociq_client
        
        # Mock collection stats
        mock_collection.count.return_value = 1500
        mock_collection.get.return_value = {
            "metadatas": [
                {"document_id": "doc_001", "page_number": 1},
                {"document_id": "doc_002", "page_number": 1}
            ]
        }
        
        # Get stats
        stats = await client.get_collection_stats("financial_documents")
        
        assert stats["total_embeddings"] == 1500
        assert stats["collection_name"] == "test_dociq_financial_documents"
        assert "unique_documents" in stats
        assert "last_updated" in stats
    
    @pytest.mark.asyncio
    async def test_collection_manager_create_financial_collection(self, collection_manager):
        """Test creating financial documents collection"""
        manager, mock_collection = collection_manager
        
        # Create financial collection
        collection_name = await manager.create_financial_documents_collection()
        
        assert collection_name == "test_dociq_financial_documents"
        
        # Verify collection was created with proper metadata schema
        manager.client.client.get_or_create_collection.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_collection_manager_organize_by_filing_type(self, collection_manager):
        """Test organizing collections by filing type"""
        manager, mock_collection = collection_manager
        
        # Create filing-specific collection
        collection_name = await manager.create_filing_type_collection(FilingType.FORM_10K)
        
        assert "10k" in collection_name.lower()
        
        # Verify collection creation
        manager.client.client.get_or_create_collection.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_collection_manager_cleanup_old_embeddings(self, collection_manager):
        """Test cleanup of old embeddings"""
        manager, mock_collection = collection_manager
        
        # Mock old embeddings
        mock_collection.get.return_value = {
            "ids": ["old_chunk_1", "old_chunk_2"],
            "metadatas": [
                {"document_id": "old_doc", "created_at": "2023-01-01"},
                {"document_id": "old_doc", "created_at": "2023-01-01"}
            ]
        }
        
        # Cleanup old embeddings
        result = await manager.cleanup_old_embeddings(
            collection_name="financial_documents",
            cutoff_date=datetime(2023, 6, 1)
        )
        
        assert result["cleaned_up"] >= 0
        
        # Verify cleanup operations
        mock_collection.get.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_performance_large_batch_operations(self, dociq_client):
        """Test performance with large batch operations"""
        client, mock_collection = dociq_client
        
        # Create large embedding dataset
        large_embeddings = [
            {
                "id": f"chunk_{i:06d}",
                "embedding": np.random.rand(1536).tolist(),
                "content": f"Content chunk {i} with financial data",
                "metadata": {
                    "document_id": f"doc_{i // 100}",
                    "chunk_index": i % 100,
                    "section": "financial_statements"
                }
            }
            for i in range(10000)  # 10k embeddings
        ]
        
        # Measure performance
        import time
        start_time = time.time()
        
        result = await client.add_embeddings(
            collection_name="financial_documents",
            embeddings=large_embeddings
        )
        
        processing_time = time.time() - start_time
        
        assert result["success"] is True
        assert result["added_count"] == 10000
        assert processing_time < 10.0  # Should complete within 10 seconds
        
        # Verify batching was used
        expected_batches = (10000 + client.max_batch_size - 1) // client.max_batch_size
        assert mock_collection.add.call_count == expected_batches
    
    @pytest.mark.asyncio
    async def test_concurrent_operations(self, dociq_client):
        """Test concurrent ChromaDB operations"""
        client, mock_collection = dociq_client
        
        # Mock responses for concurrent operations
        mock_collection.query.return_value = {
            "ids": [["chunk_001"]],
            "distances": [[0.2]],
            "documents": [["Content"]],
            "metadatas": [[{"document_id": "doc_001"}]]
        }
        
        # Perform concurrent queries
        queries = [
            client.query_with_metadata_filters(
                collection_name="financial_documents",
                query_text=f"query {i}",
                n_results=5
            )
            for i in range(10)
        ]
        
        results = await asyncio.gather(*queries)
        
        assert len(results) == 10
        assert all("documents" in result for result in results)
        assert mock_collection.query.call_count == 10
    
    @pytest.mark.asyncio
    async def test_error_handling_collection_not_found(self, dociq_client):
        """Test error handling for non-existent collections"""
        client, mock_collection = dociq_client
        
        # Mock collection not found error
        client.client.get_collection.side_effect = Exception("Collection not found")
        
        # Should handle error gracefully
        with pytest.raises(Exception, match="Collection not found"):
            await client.query_with_metadata_filters(
                collection_name="nonexistent_collection",
                query_text="test query"
            )
    
    @pytest.mark.asyncio
    async def test_error_handling_invalid_embeddings(self, dociq_client):
        """Test error handling for invalid embedding data"""
        client, mock_collection = dociq_client
        
        # Invalid embeddings (wrong dimension)
        invalid_embeddings = [
            {
                "id": "invalid_chunk",
                "embedding": [1, 2, 3],  # Wrong dimension
                "content": "Test content",
                "metadata": {"document_id": "doc_001"}
            }
        ]
        
        # Mock ChromaDB error
        mock_collection.add.side_effect = Exception("Invalid embedding dimension")
        
        # Should handle error gracefully
        result = await client.add_embeddings(
            collection_name="financial_documents",
            embeddings=invalid_embeddings
        )
        
        assert result["success"] is False
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_metadata_filtering_complex_queries(self, dociq_client):
        """Test complex metadata filtering scenarios"""
        client, mock_collection = dociq_client
        
        # Mock complex query response
        mock_collection.query.return_value = {
            "ids": [["chunk_001", "chunk_002"]],
            "distances": [[0.1, 0.2]],
            "documents": [["Content 1", "Content 2"]],
            "metadatas": [[
                {
                    "document_id": "doc_001",
                    "filing_type": "10-K",
                    "filing_date": "2024-03-15",
                    "page_number": 45,
                    "section": "Balance Sheet"
                },
                {
                    "document_id": "doc_002",
                    "filing_type": "10-Q",
                    "filing_date": "2024-01-15",
                    "page_number": 32,
                    "section": "Income Statement"
                }
            ]]
        }
        
        # Complex metadata filters
        complex_filters = {
            "$and": [
                {"filing_type": {"$in": ["10-K", "10-Q"]}},
                {"filing_date": {"$gte": "2024-01-01"}},
                {"page_number": {"$gte": 30}},
                {"$or": [
                    {"section": {"$eq": "Balance Sheet"}},
                    {"section": {"$eq": "Income Statement"}}
                ]}
            ]
        }
        
        # Query with complex filters
        results = await client.query_with_metadata_filters(
            collection_name="financial_documents",
            query_text="financial metrics",
            metadata_filters=complex_filters,
            n_results=10
        )
        
        assert len(results["documents"][0]) == 2
        
        # Verify complex filter was passed correctly
        call_args = mock_collection.query.call_args
        assert "where" in call_args[1]
    
    @pytest.mark.asyncio
    async def test_embedding_similarity_search_accuracy(self, dociq_client):
        """Test embedding similarity search accuracy"""
        client, mock_collection = dociq_client
        
        # Mock similarity search with varying distances
        mock_collection.query.return_value = {
            "ids": [["chunk_001", "chunk_002", "chunk_003"]],
            "distances": [[0.1, 0.3, 0.8]],  # Different similarity levels
            "documents": [["Highly relevant", "Somewhat relevant", "Less relevant"]],
            "metadatas": [[
                {"document_id": "doc_001", "relevance": "high"},
                {"document_id": "doc_001", "relevance": "medium"},
                {"document_id": "doc_001", "relevance": "low"}
            ]]
        }
        
        # Query with similarity threshold
        results = await client.query_with_similarity_threshold(
            collection_name="financial_documents",
            query_text="revenue analysis",
            similarity_threshold=0.7,  # Only return results with distance < 0.3
            n_results=10
        )
        
        # Should filter out low similarity results
        assert len(results["documents"][0]) <= 2  # Only high and medium relevance
        
        # Verify filtering logic
        for distance in results["distances"][0]:
            assert distance < 0.3  # All results should meet threshold


if __name__ == "__main__":
    pytest.main([__file__])