"""
Tests for DocIQ™ Embedding Agent

Unit tests for DocIQ™ embedding generation and management.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime
import numpy as np

from app.agents.embedding_agent import EmbeddingAgent
from app.db.chromadb_client import DocIQChromaDBClient
from app.models.pydantic.dociq_settings_models import DocIQEmbeddingConfig, DocIQProcessingConfig


class TestEmbeddingAgent:
    """Test cases for DocIQ™ embedding agent"""
    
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
    def processing_config(self):
        """Processing configuration for testing"""
        return DocIQProcessingConfig(
            chunk_size=1000,
            chunk_overlap=200
        )
    
    @pytest.fixture
    def mock_chromadb_client(self):
        """Mock ChromaDB client"""
        return MagicMock(spec=DocIQChromaDBClient)
    
    @pytest.fixture
    def mock_openai_client(self):
        """Mock OpenAI client"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.data = [
            MagicMock(embedding=[0.1] * 1536),
            MagicMock(embedding=[0.2] * 1536)
        ]
        mock_client.embeddings.create.return_value = mock_response
        return mock_client
    
    @pytest.fixture
    def embedding_agent(self, mock_chromadb_client, embedding_config, processing_config):
        """Embedding agent instance for testing"""
        with patch('openai.OpenAI') as mock_openai:
            mock_openai.return_value = MagicMock()
            agent = EmbeddingAgent(mock_chromadb_client, embedding_config, processing_config)
            return agent
    
    def test_agent_initialization(self, embedding_agent, embedding_config, processing_config):
        """Test embedding agent initialization"""
        assert embedding_agent.embedding_config == embedding_config
        assert embedding_agent.processing_config == processing_config
        assert embedding_agent.chromadb_client is not None
        assert embedding_agent.collection_manager is not None
    
    @pytest.mark.asyncio
    async def test_chunk_document(self, embedding_agent):
        """Test document chunking"""
        content = "This is the first sentence. This is the second sentence. This is the third sentence. This is the fourth sentence."
        metadata = {
            "document_id": "test_doc",
            "filing_type": "10-K",
            "filing_date": "2024-01-01"
        }
        
        chunks = await embedding_agent.chunk_document(content, metadata)
        
        assert len(chunks) > 0
        assert all("content" in chunk for chunk in chunks)
        assert all("metadata" in chunk for chunk in chunks)
        assert all("chunk_index" in chunk for chunk in chunks)
        
        # Check metadata propagation
        for chunk in chunks:
            assert chunk["metadata"]["document_id"] == "test_doc"
            assert chunk["metadata"]["filing_type"] == "10-K"
            assert chunk["metadata"]["chunk_index"] >= 0
    
    def test_split_into_sentences(self, embedding_agent):
        """Test sentence splitting"""
        text = "First sentence. Second sentence! Third sentence? Fourth sentence."
        sentences = embedding_agent._split_into_sentences(text)
        
        assert len(sentences) == 4
        assert "First sentence" in sentences[0]
        assert "Second sentence" in sentences[1]
        assert "Third sentence" in sentences[2]
        assert "Fourth sentence" in sentences[3]
    
    def test_create_chunk_metadata(self, embedding_agent):
        """Test chunk metadata creation"""
        document_metadata = {
            "document_id": "test_doc",
            "filing_type": "10-K",
            "language": "en"
        }
        sentences = ["This is about balance sheet.", "Assets and liabilities are listed."]
        
        chunk_metadata = embedding_agent._create_chunk_metadata(document_metadata, 0, sentences)
        
        assert chunk_metadata["document_id"] == "test_doc"
        assert chunk_metadata["filing_type"] == "10-K"
        assert chunk_metadata["chunk_index"] == 0
        assert chunk_metadata["chunk_type"] == "balance_sheet"  # Should detect content type
        assert chunk_metadata["sentence_count"] == 2
        assert "chunk_hash" in chunk_metadata
        assert "created_at" in chunk_metadata
    
    @pytest.mark.asyncio
    async def test_generate_embeddings(self, embedding_agent, mock_openai_client):
        """Test embedding generation"""
        # Mock the OpenAI client
        embedding_agent.embedding_client = mock_openai_client
        
        chunks = [
            {
                "content": "Test content 1",
                "metadata": {"document_id": "test_doc", "chunk_index": 0},
                "chunk_index": 0
            },
            {
                "content": "Test content 2", 
                "metadata": {"document_id": "test_doc", "chunk_index": 1},
                "chunk_index": 1
            }
        ]
        
        embeddings_data = await embedding_agent.generate_embeddings(
            chunks, "test_doc", {"filing_type": "10-K"}
        )
        
        assert len(embeddings_data) == 2
        assert all("id" in data for data in embeddings_data)
        assert all("embedding" in data for data in embeddings_data)
        assert all("document" in data for data in embeddings_data)
        assert all("metadata" in data for data in embeddings_data)
        
        # Check embedding dimensions
        for data in embeddings_data:
            assert len(data["embedding"]) == 1536
            assert data["embedding_dimension"] == 1536
    
    @pytest.mark.asyncio
    async def test_generate_openai_embeddings(self, embedding_agent, mock_openai_client):
        """Test OpenAI embedding generation"""
        embedding_agent.embedding_client = mock_openai_client
        embedding_agent.embedding_model_name = "text-embedding-ada-002"
        
        texts = ["Test text 1", "Test text 2"]
        embeddings = await embedding_agent._generate_openai_embeddings(texts)
        
        assert len(embeddings) == 2
        assert all(len(emb) == 1536 for emb in embeddings)
        mock_openai_client.embeddings.create.assert_called_once_with(
            model="text-embedding-ada-002",
            input=texts
        )
    
    @pytest.mark.asyncio
    async def test_validate_embeddings_valid(self, embedding_agent):
        """Test embedding validation with valid embeddings"""
        # Create more realistic embeddings with some variation
        embedding1 = [0.1 + i * 0.001 for i in range(1536)]
        embedding2 = [0.2 + i * 0.001 for i in range(1536)]
        
        embeddings_data = [
            {
                "id": "test_1",
                "embedding": embedding1,
                "document": "Test content 1"
            },
            {
                "id": "test_2", 
                "embedding": embedding2,
                "document": "Test content 2"
            }
        ]
        
        validation_results = await embedding_agent.validate_embeddings(embeddings_data)
        
        assert validation_results["total_embeddings"] == 2
        assert validation_results["valid_embeddings"] == 2
        assert validation_results["invalid_embeddings"] == 0
        assert validation_results["dimension_consistency"] is True
        assert validation_results["validation_passed"] is True
        assert len(validation_results["quality_scores"]) == 2
    
    @pytest.mark.asyncio
    async def test_validate_embeddings_invalid_dimension(self, embedding_agent):
        """Test embedding validation with invalid dimensions"""
        embeddings_data = [
            {
                "id": "test_1",
                "embedding": [0.1] * 1536,  # Correct dimension
                "document": "Test content 1"
            },
            {
                "id": "test_2",
                "embedding": [0.2] * 512,   # Wrong dimension
                "document": "Test content 2"
            }
        ]
        
        validation_results = await embedding_agent.validate_embeddings(embeddings_data)
        
        assert validation_results["total_embeddings"] == 2
        assert validation_results["valid_embeddings"] == 1
        assert validation_results["invalid_embeddings"] == 1
        assert validation_results["dimension_consistency"] is False
        assert validation_results["validation_passed"] is False
        assert len(validation_results["validation_errors"]) > 0
    
    @pytest.mark.asyncio
    async def test_validate_embeddings_nan_values(self, embedding_agent):
        """Test embedding validation with NaN values"""
        embeddings_data = [
            {
                "id": "test_1",
                "embedding": [0.1] * 1535 + [float('nan')],  # Contains NaN
                "document": "Test content 1"
            }
        ]
        
        validation_results = await embedding_agent.validate_embeddings(embeddings_data)
        
        assert validation_results["total_embeddings"] == 1
        assert validation_results["valid_embeddings"] == 0
        assert validation_results["invalid_embeddings"] == 1
        assert validation_results["validation_passed"] is False
        assert any("Invalid values" in error for error in validation_results["validation_errors"])
    
    @pytest.mark.asyncio
    async def test_store_embeddings(self, embedding_agent, mock_chromadb_client):
        """Test embedding storage"""
        # Mock successful storage
        mock_chromadb_client.add_embeddings = AsyncMock(return_value=True)
        
        embeddings_data = [
            {
                "id": "test_1",
                "embedding": [0.1] * 1536,
                "document": "Test content 1",
                "metadata": {"document_id": "test_doc"}
            }
        ]
        
        validation_results = {"validation_passed": True}
        
        storage_results = await embedding_agent.store_embeddings(
            "test_collection", embeddings_data, validation_results
        )
        
        assert storage_results["success"] is True
        assert storage_results["successful_count"] == 1
        assert storage_results["failed_count"] == 0
        assert storage_results["collection_name"] == "test_collection"
        
        # Verify ChromaDB was called correctly
        mock_chromadb_client.add_embeddings.assert_called_once()
        call_args = mock_chromadb_client.add_embeddings.call_args
        assert call_args[1]["collection_name"] == "test_collection"
        assert len(call_args[1]["embeddings"]) == 1
        assert len(call_args[1]["documents"]) == 1
        assert len(call_args[1]["metadatas"]) == 1
        assert len(call_args[1]["ids"]) == 1
    
    @pytest.mark.asyncio
    async def test_execute_full_pipeline(self, embedding_agent, mock_chromadb_client, mock_openai_client):
        """Test complete embedding generation pipeline"""
        # Setup mocks
        embedding_agent.embedding_client = mock_openai_client
        mock_chromadb_client.add_embeddings = AsyncMock(return_value=True)
        
        task_config = {
            "document_id": "test_doc_123",
            "document_content": "This is a test document about financial statements. It contains balance sheet information.",
            "document_metadata": {
                "filing_type": "10-K",
                "filing_date": "2024-01-01",
                "language": "en"
            },
            "collection_name": "financial_documents"
        }
        
        result = await embedding_agent.execute(task_config)
        
        assert result["document_id"] == "test_doc_123"
        assert result["collection_name"] == "financial_documents"
        assert result["total_chunks"] > 0
        assert result["successful_embeddings"] > 0
        assert "validation_score" in result
        assert "processing_time" in result
        assert "timestamp" in result
    
    @pytest.mark.asyncio
    async def test_generate_document_embeddings(self, embedding_agent, mock_chromadb_client, mock_openai_client):
        """Test high-level document embedding generation"""
        # Setup mocks
        embedding_agent.embedding_client = mock_openai_client
        mock_chromadb_client.add_embeddings = AsyncMock(return_value=True)
        
        result = await embedding_agent.generate_document_embeddings(
            document_id="test_doc",
            document_content="Test financial document content.",
            document_metadata={"filing_type": "10-K"},
            collection_name="financial_documents"
        )
        
        assert result["document_id"] == "test_doc"
        assert result["collection_name"] == "financial_documents"
        assert isinstance(result["total_chunks"], int)
        assert isinstance(result["successful_embeddings"], int)
    
    @pytest.mark.asyncio
    async def test_update_embeddings(self, embedding_agent, mock_chromadb_client):
        """Test embedding updates (delete and regenerate)"""
        # Mock collection and existing embeddings
        mock_collection = MagicMock()
        mock_collection.get.return_value = {"ids": ["test_doc_chunk_0", "test_doc_chunk_1"]}
        mock_chromadb_client.get_or_create_collection = AsyncMock(return_value=mock_collection)
        mock_chromadb_client.delete_embeddings = AsyncMock(return_value=True)
        
        result = await embedding_agent.update_embeddings("test_doc", "financial_documents")
        
        assert result["document_id"] == "test_doc"
        assert result["deleted_embeddings"] == 2
        assert result["status"] == "ready_for_regeneration"
        
        # Verify deletion was called
        mock_chromadb_client.delete_embeddings.assert_called_once_with(
            "financial_documents", ["test_doc_chunk_0", "test_doc_chunk_1"]
        )
    
    def test_agent_close(self, embedding_agent):
        """Test agent cleanup"""
        embedding_agent.close()
        # Should not raise any exceptions
    
    @pytest.mark.asyncio
    async def test_error_handling_missing_document_id(self, embedding_agent):
        """Test error handling for missing document ID"""
        task_config = {
            "document_content": "Test content"
            # Missing document_id
        }
        
        with pytest.raises(ValueError, match="document_id and document_content are required"):
            await embedding_agent.execute(task_config)
    
    @pytest.mark.asyncio
    async def test_error_handling_missing_content(self, embedding_agent):
        """Test error handling for missing document content"""
        task_config = {
            "document_id": "test_doc"
            # Missing document_content
        }
        
        with pytest.raises(ValueError, match="document_id and document_content are required"):
            await embedding_agent.execute(task_config)
    
    @pytest.mark.asyncio
    async def test_store_embeddings_no_valid_embeddings(self, embedding_agent):
        """Test storage with no valid embeddings"""
        embeddings_data = [
            {
                "id": "test_1",
                "embedding": [0.1] * 512,  # Wrong dimension
                "document": "Test content 1",
                "metadata": {"document_id": "test_doc"}
            }
        ]
        
        validation_results = {"validation_passed": False}
        
        with pytest.raises(ValueError, match="No valid embeddings to store"):
            await embedding_agent.store_embeddings(
                "test_collection", embeddings_data, validation_results
            )