"""
Tests for DocIQ™ Vector Search Service

Unit tests for DocIQ™ vector search and similarity functionality.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta

from app.services.vector_search_service import VectorSearchService
from app.db.chromadb_client import DocIQChromaDBClient
from app.agents.embedding_agent import EmbeddingAgent
from app.models.pydantic.dociq_settings_models import DocIQQAConfig, DocIQEmbeddingConfig


class TestVectorSearchService:
    """Test cases for DocIQ™ vector search service"""
    
    @pytest.fixture
    def qa_config(self):
        """Q&A configuration for testing"""
        return DocIQQAConfig(
            similarity_threshold=0.7,
            max_results=10,
            max_context_length=4000,
            enable_follow_ups=True
        )
    
    @pytest.fixture
    def embedding_config(self):
        """Embedding configuration for testing"""
        return DocIQEmbeddingConfig(
            provider="openai",
            model="text-embedding-ada-002",
            dimension=1536,
            batch_size=10
        )
    
    @pytest.fixture
    def mock_chromadb_client(self):
        """Mock ChromaDB client"""
        return MagicMock(spec=DocIQChromaDBClient)
    
    @pytest.fixture
    def mock_embedding_agent(self):
        """Mock embedding agent"""
        return MagicMock(spec=EmbeddingAgent)
    
    @pytest.fixture
    def vector_search_service(self, mock_chromadb_client, mock_embedding_agent, qa_config, embedding_config):
        """Vector search service instance for testing"""
        return VectorSearchService(
            mock_chromadb_client, mock_embedding_agent, qa_config, embedding_config
        )
    
    def test_service_initialization(self, vector_search_service, qa_config, embedding_config):
        """Test vector search service initialization"""
        assert vector_search_service.qa_config == qa_config
        assert vector_search_service.embedding_config == embedding_config
        assert vector_search_service.chromadb_client is not None
        assert vector_search_service.embedding_agent is not None
        assert vector_search_service.search_cache == {}
    
    @pytest.mark.asyncio
    async def test_semantic_search(self, vector_search_service, mock_chromadb_client, mock_embedding_agent):
        """Test semantic search functionality"""
        # Mock embedding generation
        mock_embedding_agent._generate_batch_embeddings = AsyncMock(
            return_value=[[0.1] * 1536]
        )
        
        # Mock ChromaDB search results
        mock_search_results = {
            "documents": [["Test document 1", "Test document 2"]],
            "metadatas": [[
                {"document_id": "doc1", "filing_type": "10-K"},
                {"document_id": "doc2", "filing_type": "10-Q"}
            ]],
            "distances": [[0.2, 0.3]]
        }
        mock_chromadb_client.query_with_metadata_filters = AsyncMock(
            return_value=mock_search_results
        )
        
        # Perform semantic search
        results = await vector_search_service.semantic_search(
            query="revenue growth",
            collection_name="financial_documents",
            n_results=5
        )
        
        # Verify results
        assert "results" in results
        assert len(results["results"]) == 2
        assert results["total_found"] == 2
        assert "search_timestamp" in results
        
        # Check result structure
        first_result = results["results"][0]
        assert "document" in first_result
        assert "metadata" in first_result
        assert "similarity_score" in first_result
        assert "rank" in first_result
        
        # Verify similarity scores are calculated correctly (1 - distance)
        assert first_result["similarity_score"] == 0.8  # 1 - 0.2
        
        # Verify ChromaDB was called correctly
        mock_chromadb_client.query_with_metadata_filters.assert_called_once()
        mock_embedding_agent._generate_batch_embeddings.assert_called_once_with(["revenue growth"])
    
    @pytest.mark.asyncio
    async def test_semantic_search_with_filters(self, vector_search_service, mock_chromadb_client, mock_embedding_agent):
        """Test semantic search with metadata filters"""
        # Mock embedding generation
        mock_embedding_agent._generate_batch_embeddings = AsyncMock(
            return_value=[[0.1] * 1536]
        )
        
        # Mock ChromaDB search results
        mock_search_results = {
            "documents": [["Filtered document"]],
            "metadatas": [[{"document_id": "doc1", "filing_type": "10-K", "language": "en"}]],
            "distances": [[0.1]]
        }
        mock_chromadb_client.query_with_metadata_filters = AsyncMock(
            return_value=mock_search_results
        )
        
        # Define metadata filters
        metadata_filters = {
            "filing_type": "10-K",
            "language": "en",
            "filing_date": {"$gte": "2024-01-01"}
        }
        
        # Perform filtered search
        results = await vector_search_service.semantic_search(
            query="balance sheet",
            metadata_filters=metadata_filters,
            min_similarity_threshold=0.8
        )
        
        # Verify results
        assert len(results["results"]) == 1
        assert results["results"][0]["similarity_score"] == 0.9  # 1 - 0.1
        
        # Verify filters were passed to ChromaDB
        call_args = mock_chromadb_client.query_with_metadata_filters.call_args
        assert call_args[1]["metadata_filters"] == metadata_filters
    
    @pytest.mark.asyncio
    async def test_similarity_search_by_document(self, vector_search_service, mock_chromadb_client):
        """Test similarity search by reference document"""
        # Mock collection and reference document data
        mock_collection = MagicMock()
        mock_collection.get.return_value = {
            "embeddings": [[0.1] * 1536, [0.2] * 1536],
            "metadatas": [
                {"document_id": "ref_doc", "chunk_index": 0},
                {"document_id": "ref_doc", "chunk_index": 1}
            ]
        }
        mock_chromadb_client.get_or_create_collection = AsyncMock(return_value=mock_collection)
        
        # Mock search results
        mock_search_results = {
            "documents": [["Similar document 1", "Similar document 2"]],
            "metadatas": [[
                {"document_id": "sim_doc1", "filing_type": "10-K"},
                {"document_id": "sim_doc2", "filing_type": "10-Q"}
            ]],
            "distances": [[0.15, 0.25]]
        }
        mock_chromadb_client.query_with_metadata_filters = AsyncMock(
            return_value=mock_search_results
        )
        
        # Perform similarity search
        results = await vector_search_service.similarity_search_by_document(
            document_id="ref_doc",
            collection_name="financial_documents",
            n_results=5
        )
        
        # Verify results
        assert "results" in results
        assert len(results["results"]) == 2
        assert results["reference_document_id"] == "ref_doc"
        assert results["reference_chunks_count"] == 2
        
        # Verify exclusion filter was applied
        call_args = mock_chromadb_client.query_with_metadata_filters.call_args
        assert call_args[1]["metadata_filters"]["document_id"]["$ne"] == "ref_doc"
    
    @pytest.mark.asyncio
    async def test_filtered_search(self, vector_search_service, mock_chromadb_client):
        """Test filtered search without semantic similarity"""
        # Mock collection and filtered results
        mock_collection = MagicMock()
        mock_collection.get.return_value = {
            "documents": ["Document 1", "Document 2", "Document 3"],
            "metadatas": [
                {"document_id": "doc1", "filing_date": "2024-01-01", "filing_type": "10-K"},
                {"document_id": "doc2", "filing_date": "2024-02-01", "filing_type": "10-Q"},
                {"document_id": "doc3", "filing_date": "2024-03-01", "filing_type": "10-K"}
            ]
        }
        mock_chromadb_client.get_or_create_collection = AsyncMock(return_value=mock_collection)
        
        # Perform filtered search
        metadata_filters = {"filing_type": "10-K"}
        results = await vector_search_service.filtered_search(
            metadata_filters=metadata_filters,
            sort_by="filing_date",
            sort_order="desc"
        )
        
        # Verify results
        assert "results" in results
        assert len(results["results"]) == 3
        assert results["sort_by"] == "filing_date"
        assert results["sort_order"] == "desc"
        
        # Verify collection.get was called with correct where clause
        mock_collection.get.assert_called_once()
        call_args = mock_collection.get.call_args
        assert "where" in call_args[1]
    
    @pytest.mark.asyncio
    async def test_multi_collection_search(self, vector_search_service, mock_embedding_agent):
        """Test search across multiple collections"""
        # Mock embedding generation
        mock_embedding_agent._generate_batch_embeddings = AsyncMock(
            return_value=[[0.1] * 1536]
        )
        
        # Mock search results for different collections
        def mock_search_collection(collection_name, *args, **kwargs):
            if collection_name == "financial_documents":
                return {
                    "documents": [["Financial doc"]],
                    "metadatas": [[{"document_id": "fin_doc", "collection": "financial"}]],
                    "distances": [[0.1]]
                }
            elif collection_name == "balance_sheets":
                return {
                    "documents": [["Balance sheet doc"]],
                    "metadatas": [[{"document_id": "bs_doc", "collection": "balance_sheets"}]],
                    "distances": [[0.2]]
                }
            else:
                return {"documents": [[]], "metadatas": [[]], "distances": [[]]}
        
        # Mock the search method for each collection
        with patch.object(vector_search_service, '_search_single_collection') as mock_search:
            mock_search.side_effect = [
                {
                    "results": [{
                        "document": "Financial doc",
                        "metadata": {"document_id": "fin_doc"},
                        "similarity_score": 0.9,
                        "rank": 1
                    }],
                    "total_found": 1
                },
                {
                    "results": [{
                        "document": "Balance sheet doc", 
                        "metadata": {"document_id": "bs_doc"},
                        "similarity_score": 0.8,
                        "rank": 1
                    }],
                    "total_found": 1
                }
            ]
            
            # Perform multi-collection search
            results = await vector_search_service.multi_collection_search(
                query="revenue analysis",
                collection_names=["financial_documents", "balance_sheets"],
                aggregate_results=True
            )
            
            # Verify results
            assert "financial_documents" in results
            assert "balance_sheets" in results
            assert "aggregated" in results
            assert results["collections_searched"] == 2
            assert results["successful_searches"] == 2
            
            # Verify aggregated results
            aggregated = results["aggregated"]
            assert len(aggregated["results"]) == 2
            assert aggregated["results"][0]["aggregated_rank"] == 1
    
    @pytest.mark.asyncio
    async def test_get_search_suggestions(self, vector_search_service, mock_chromadb_client):
        """Test search suggestion generation"""
        # Mock collection and sample documents
        mock_collection = MagicMock()
        mock_collection.get.return_value = {
            "documents": [
                "Revenue increased significantly this quarter",
                "Operating expenses were reduced",
                "Cash flow from operations improved",
                "Balance sheet shows strong assets"
            ],
            "metadatas": [
                {"document_id": "doc1"},
                {"document_id": "doc2"},
                {"document_id": "doc3"},
                {"document_id": "doc4"}
            ]
        }
        mock_chromadb_client.get_or_create_collection = AsyncMock(return_value=mock_collection)
        
        # Get suggestions for partial query
        suggestions = await vector_search_service.get_search_suggestions(
            partial_query="rev",
            max_suggestions=5
        )
        
        # Verify suggestions
        assert isinstance(suggestions, list)
        assert len(suggestions) <= 5
        
        # Should include terms starting with "rev" and common patterns
        suggestion_text = " ".join(suggestions).lower()
        assert "rev" in suggestion_text
    
    @pytest.mark.asyncio
    async def test_search_caching(self, vector_search_service, mock_chromadb_client, mock_embedding_agent):
        """Test search result caching"""
        # Mock embedding generation
        mock_embedding_agent._generate_batch_embeddings = AsyncMock(
            return_value=[[0.1] * 1536]
        )
        
        # Mock ChromaDB search results
        mock_search_results = {
            "documents": [["Cached document"]],
            "metadatas": [[{"document_id": "cached_doc"}]],
            "distances": [[0.1]]
        }
        mock_chromadb_client.query_with_metadata_filters = AsyncMock(
            return_value=mock_search_results
        )
        
        # Perform first search (should hit ChromaDB)
        results1 = await vector_search_service.semantic_search(
            query="test query",
            collection_name="test_collection"
        )
        
        # Perform second search with same parameters (should use cache)
        results2 = await vector_search_service.semantic_search(
            query="test query",
            collection_name="test_collection"
        )
        
        # Verify ChromaDB was only called once (second call used cache)
        assert mock_chromadb_client.query_with_metadata_filters.call_count == 1
        
        # Verify results are the same
        assert results1["total_found"] == results2["total_found"]
        assert len(results1["results"]) == len(results2["results"])
    
    @pytest.mark.asyncio
    async def test_similarity_threshold_filtering(self, vector_search_service, mock_chromadb_client, mock_embedding_agent):
        """Test filtering results by similarity threshold"""
        # Mock embedding generation
        mock_embedding_agent._generate_batch_embeddings = AsyncMock(
            return_value=[[0.1] * 1536]
        )
        
        # Mock ChromaDB search results with varying distances
        mock_search_results = {
            "documents": [["High similarity doc", "Medium similarity doc", "Low similarity doc"]],
            "metadatas": [[
                {"document_id": "high_sim"},
                {"document_id": "med_sim"},
                {"document_id": "low_sim"}
            ]],
            "distances": [[0.1, 0.4, 0.7]]  # Similarities: 0.9, 0.6, 0.3
        }
        mock_chromadb_client.query_with_metadata_filters = AsyncMock(
            return_value=mock_search_results
        )
        
        # Perform search with high similarity threshold
        results = await vector_search_service.semantic_search(
            query="test query",
            min_similarity_threshold=0.8  # Should only return first result (0.9)
        )
        
        # Verify only high similarity result is returned
        assert len(results["results"]) == 1
        assert results["results"][0]["metadata"]["document_id"] == "high_sim"
        assert results["results"][0]["similarity_score"] == 0.9
    
    def test_cache_management(self, vector_search_service):
        """Test cache management functionality"""
        # Test cache stats on empty cache
        stats = vector_search_service.get_cache_stats()
        assert stats["cache_size"] == 0
        
        # Add some mock cache entries
        vector_search_service.search_cache = {
            "key1": {"result": {"test": "data1"}, "timestamp": datetime.utcnow()},
            "key2": {"result": {"test": "data2"}, "timestamp": datetime.utcnow() - timedelta(minutes=10)}
        }
        
        # Test cache stats with entries
        stats = vector_search_service.get_cache_stats()
        assert stats["cache_size"] == 2
        assert stats["oldest_entry"] is not None
        assert stats["newest_entry"] is not None
        
        # Test cache clearing
        vector_search_service.clear_cache()
        assert len(vector_search_service.search_cache) == 0
    
    def test_cache_key_generation(self, vector_search_service):
        """Test cache key generation"""
        # Test with same parameters
        key1 = vector_search_service._generate_cache_key(
            "test query", "collection", 10, {"filter": "value"}
        )
        key2 = vector_search_service._generate_cache_key(
            "test query", "collection", 10, {"filter": "value"}
        )
        assert key1 == key2
        
        # Test with different parameters
        key3 = vector_search_service._generate_cache_key(
            "different query", "collection", 10, {"filter": "value"}
        )
        assert key1 != key3
    
    def test_where_clause_building(self, vector_search_service):
        """Test ChromaDB where clause building"""
        # Test simple filters
        filters = {"filing_type": "10-K", "language": "en"}
        where_clause = vector_search_service._build_where_clause(filters)
        assert where_clause == {"filing_type": "10-K", "language": "en"}
        
        # Test range filters
        filters = {
            "filing_date": {"$gte": "2024-01-01"},
            "filing_type": {"$in": ["10-K", "10-Q"]}
        }
        where_clause = vector_search_service._build_where_clause(filters)
        assert where_clause["filing_date"]["$gte"] == "2024-01-01"
        assert where_clause["filing_type"]["$in"] == ["10-K", "10-Q"]
        
        # Test list filters (converted to $in)
        filters = {"filing_type": ["10-K", "10-Q"]}
        where_clause = vector_search_service._build_where_clause(filters)
        assert where_clause["filing_type"]["$in"] == ["10-K", "10-Q"]
    
    @pytest.mark.asyncio
    async def test_error_handling(self, vector_search_service, mock_chromadb_client, mock_embedding_agent):
        """Test error handling in search operations"""
        # Test embedding generation failure
        mock_embedding_agent._generate_batch_embeddings = AsyncMock(
            side_effect=Exception("Embedding generation failed")
        )
        
        with pytest.raises(Exception, match="Embedding generation failed"):
            await vector_search_service.semantic_search("test query")
        
        # Test ChromaDB search failure
        mock_embedding_agent._generate_batch_embeddings = AsyncMock(
            return_value=[[0.1] * 1536]
        )
        mock_chromadb_client.query_with_metadata_filters = AsyncMock(
            side_effect=Exception("ChromaDB search failed")
        )
        
        with pytest.raises(Exception, match="ChromaDB search failed"):
            await vector_search_service.semantic_search("test query")
    
    @pytest.mark.asyncio
    async def test_result_enrichment(self, vector_search_service):
        """Test result metadata enrichment"""
        # Test result with filing metadata
        result_item = {
            "document": "This is a test document with financial information about revenue and expenses.",
            "metadata": {
                "document_id": "test_doc",
                "filing_type": "10-K",
                "filing_date": "2024-01-01",
                "period_ended_on": "2023-12-31",
                "chunk_type": "income_statement"
            }
        }
        
        enriched = await vector_search_service._enrich_result_metadata(result_item)
        
        # Verify enrichment
        assert enriched["document_type"] == "income_statement"
        assert "filing_info" in enriched
        assert enriched["filing_info"]["type"] == "10-K"
        assert enriched["filing_info"]["date"] == "2024-01-01"
        assert enriched["filing_info"]["period_ended"] == "2023-12-31"
        assert "preview" in enriched
        assert "word_count" in enriched
        assert enriched["word_count"] > 0