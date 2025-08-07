"""
DocIQ™ Embedding Generation Agent

Generates and manages vector embeddings for financial documents with
comprehensive metadata integration and quality validation.
"""

import asyncio
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import hashlib
import numpy as np
from concurrent.futures import ThreadPoolExecutor

from app.agents.base import BaseAgent
from app.db.chromadb_client import DocIQChromaDBClient
from app.db.collection_manager import DocIQCollectionManager
from app.models.pydantic.dociq_settings_models import DocIQEmbeddingConfig, DocIQProcessingConfig
from app.utils.logger import get_logger

logger = get_logger(__name__)


class EmbeddingAgent(BaseAgent):
    """
    Agent for generating and managing document embeddings with metadata integration
    
    Handles document chunking, embedding generation, quality validation,
    and storage in ChromaDB with comprehensive metadata support.
    """
    
    def __init__(
        self, 
        chromadb_client: DocIQChromaDBClient,
        embedding_config: DocIQEmbeddingConfig,
        processing_config: DocIQProcessingConfig
    ):
        """Initialize embedding agent with configuration"""
        super().__init__()
        self.chromadb_client = chromadb_client
        self.embedding_config = embedding_config
        self.processing_config = processing_config
        self.collection_manager = DocIQCollectionManager(chromadb_client)
        self.executor = ThreadPoolExecutor(max_workers=4)
        
        # Initialize embedding model based on provider
        self._initialize_embedding_model()
    
    def _initialize_embedding_model(self):
        """Initialize the embedding model based on configuration"""
        try:
            if self.embedding_config.provider == "openai":
                import openai
                self.embedding_client = openai.OpenAI()
                self.embedding_model_name = self.embedding_config.model
                
            elif self.embedding_config.provider == "huggingface":
                from transformers import AutoTokenizer, AutoModel
                self.tokenizer = AutoTokenizer.from_pretrained(self.embedding_config.model)
                self.model = AutoModel.from_pretrained(self.embedding_config.model)
                
            elif self.embedding_config.provider == "sentence_transformers":
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer(self.embedding_config.model)
            
            logger.info(f"Initialized embedding model: {self.embedding_config.provider}/{self.embedding_config.model}")
            
        except Exception as e:
            logger.error(f"Failed to initialize embedding model: {str(e)}")
            raise
    
    async def execute(self, task_config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute embedding generation task"""
        try:
            document_id = task_config.get("document_id")
            document_content = task_config.get("document_content")
            document_metadata = task_config.get("document_metadata", {})
            collection_name = task_config.get("collection_name", "financial_documents")
            
            if not document_id or not document_content:
                raise ValueError("document_id and document_content are required")
            
            logger.info(f"Starting embedding generation for document: {document_id}")
            
            # Step 1: Chunk the document
            chunks = await self.chunk_document(document_content, document_metadata)
            
            # Step 2: Generate embeddings for chunks
            embeddings_data = await self.generate_embeddings(chunks, document_id, document_metadata)
            
            # Step 3: Validate embedding quality
            validation_results = await self.validate_embeddings(embeddings_data)
            
            # Step 4: Store embeddings in ChromaDB
            storage_results = await self.store_embeddings(
                collection_name, embeddings_data, validation_results
            )
            
            # Step 5: Generate summary
            summary = {
                "document_id": document_id,
                "collection_name": collection_name,
                "total_chunks": len(chunks),
                "successful_embeddings": storage_results.get("successful_count", 0),
                "failed_embeddings": storage_results.get("failed_count", 0),
                "validation_score": validation_results.get("average_quality_score", 0.0),
                "processing_time": storage_results.get("processing_time", 0.0),
                "timestamp": datetime.utcnow().isoformat()
            }
            
            logger.info(f"Completed embedding generation for {document_id}: {summary}")
            return summary
            
        except Exception as e:
            logger.error(f"Failed to execute embedding generation: {str(e)}")
            raise
    
    async def chunk_document(
        self, 
        content: str, 
        metadata: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Chunk document content with intelligent splitting"""
        try:
            chunks = []
            chunk_size = self.processing_config.chunk_size
            chunk_overlap = self.processing_config.chunk_overlap
            
            # Split content into sentences for better chunking
            sentences = self._split_into_sentences(content)
            
            current_chunk = ""
            current_chunk_sentences = []
            chunk_index = 0
            
            for sentence in sentences:
                # Check if adding this sentence would exceed chunk size
                if len(current_chunk + sentence) > chunk_size and current_chunk:
                    # Create chunk with current content
                    chunk_metadata = self._create_chunk_metadata(
                        metadata, chunk_index, current_chunk_sentences
                    )
                    
                    chunks.append({
                        "content": current_chunk.strip(),
                        "metadata": chunk_metadata,
                        "chunk_index": chunk_index,
                        "sentence_count": len(current_chunk_sentences)
                    })
                    
                    # Start new chunk with overlap
                    overlap_sentences = current_chunk_sentences[-chunk_overlap:] if chunk_overlap > 0 else []
                    current_chunk = " ".join(overlap_sentences) + " " if overlap_sentences else ""
                    current_chunk_sentences = overlap_sentences.copy()
                    chunk_index += 1
                
                current_chunk += sentence + " "
                current_chunk_sentences.append(sentence)
            
            # Add final chunk if there's remaining content
            if current_chunk.strip():
                chunk_metadata = self._create_chunk_metadata(
                    metadata, chunk_index, current_chunk_sentences
                )
                
                chunks.append({
                    "content": current_chunk.strip(),
                    "metadata": chunk_metadata,
                    "chunk_index": chunk_index,
                    "sentence_count": len(current_chunk_sentences)
                })
            
            logger.info(f"Created {len(chunks)} chunks from document")
            return chunks
            
        except Exception as e:
            logger.error(f"Failed to chunk document: {str(e)}")
            raise
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences using simple heuristics"""
        import re
        
        # Simple sentence splitting - can be enhanced with more sophisticated NLP
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences
    
    def _create_chunk_metadata(
        self, 
        document_metadata: Dict[str, Any], 
        chunk_index: int,
        sentences: List[str]
    ) -> Dict[str, Any]:
        """Create comprehensive metadata for a chunk"""
        chunk_metadata = document_metadata.copy()
        
        # Add chunk-specific metadata
        chunk_metadata.update({
            "chunk_index": chunk_index,
            "chunk_type": "text",
            "sentence_count": len(sentences),
            "character_count": sum(len(s) for s in sentences),
            "chunk_hash": hashlib.md5(" ".join(sentences).encode()).hexdigest(),
            "created_at": datetime.utcnow().isoformat()
        })
        
        # Detect chunk content type based on keywords
        content_text = " ".join(sentences).lower()
        if any(keyword in content_text for keyword in ["balance sheet", "assets", "liabilities", "equity"]):
            chunk_metadata["chunk_type"] = "balance_sheet"
        elif any(keyword in content_text for keyword in ["income statement", "revenue", "expenses", "net income"]):
            chunk_metadata["chunk_type"] = "income_statement"
        elif any(keyword in content_text for keyword in ["cash flow", "operating activities", "investing activities"]):
            chunk_metadata["chunk_type"] = "cash_flow_statement"
        elif any(keyword in content_text for keyword in ["notes", "footnote", "accounting policy"]):
            chunk_metadata["chunk_type"] = "notes"
        
        return chunk_metadata
    
    async def generate_embeddings(
        self, 
        chunks: List[Dict[str, Any]], 
        document_id: str,
        document_metadata: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate embeddings for document chunks"""
        try:
            embeddings_data = []
            batch_size = self.embedding_config.batch_size
            
            # Process chunks in batches
            for i in range(0, len(chunks), batch_size):
                batch_chunks = chunks[i:i + batch_size]
                batch_texts = [chunk["content"] for chunk in batch_chunks]
                
                # Generate embeddings for batch
                batch_embeddings = await self._generate_batch_embeddings(batch_texts)
                
                # Create embedding data with metadata
                for j, (chunk, embedding) in enumerate(zip(batch_chunks, batch_embeddings)):
                    embedding_id = f"{document_id}_chunk_{chunk['chunk_index']}"
                    
                    embeddings_data.append({
                        "id": embedding_id,
                        "embedding": embedding,
                        "document": chunk["content"],
                        "metadata": chunk["metadata"],
                        "document_id": document_id,
                        "chunk_index": chunk["chunk_index"],
                        "embedding_model": f"{self.embedding_config.provider}/{self.embedding_config.model}",
                        "embedding_dimension": len(embedding),
                        "generated_at": datetime.utcnow().isoformat()
                    })
                
                logger.info(f"Generated embeddings for batch {i//batch_size + 1}/{(len(chunks) + batch_size - 1)//batch_size}")
            
            return embeddings_data
            
        except Exception as e:
            logger.error(f"Failed to generate embeddings: {str(e)}")
            raise
    
    async def _generate_batch_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a batch of texts"""
        try:
            if self.embedding_config.provider == "openai":
                return await self._generate_openai_embeddings(texts)
            elif self.embedding_config.provider == "huggingface":
                return await self._generate_huggingface_embeddings(texts)
            elif self.embedding_config.provider == "sentence_transformers":
                return await self._generate_sentence_transformer_embeddings(texts)
            else:
                raise ValueError(f"Unsupported embedding provider: {self.embedding_config.provider}")
                
        except Exception as e:
            logger.error(f"Failed to generate batch embeddings: {str(e)}")
            raise
    
    async def _generate_openai_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using OpenAI API"""
        def _generate():
            response = self.embedding_client.embeddings.create(
                model=self.embedding_model_name,
                input=texts
            )
            return [embedding.embedding for embedding in response.data]
        
        return await asyncio.get_event_loop().run_in_executor(self.executor, _generate)
    
    async def _generate_huggingface_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using HuggingFace transformers"""
        def _generate():
            import torch
            
            # Tokenize texts
            inputs = self.tokenizer(texts, padding=True, truncation=True, return_tensors="pt")
            
            # Generate embeddings
            with torch.no_grad():
                outputs = self.model(**inputs)
                # Use mean pooling of last hidden states
                embeddings = outputs.last_hidden_state.mean(dim=1)
                return embeddings.numpy().tolist()
        
        return await asyncio.get_event_loop().run_in_executor(self.executor, _generate)
    
    async def _generate_sentence_transformer_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using SentenceTransformers"""
        def _generate():
            embeddings = self.model.encode(texts)
            return embeddings.tolist()
        
        return await asyncio.get_event_loop().run_in_executor(self.executor, _generate)
    
    async def validate_embeddings(self, embeddings_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate embedding quality and consistency"""
        try:
            validation_results = {
                "total_embeddings": len(embeddings_data),
                "valid_embeddings": 0,
                "invalid_embeddings": 0,
                "quality_scores": [],
                "dimension_consistency": True,
                "validation_errors": []
            }
            
            expected_dimension = self.embedding_config.dimension
            
            for embedding_data in embeddings_data:
                embedding = embedding_data["embedding"]
                
                # Check dimension consistency
                if len(embedding) != expected_dimension:
                    validation_results["dimension_consistency"] = False
                    validation_results["validation_errors"].append(
                        f"Dimension mismatch for {embedding_data['id']}: expected {expected_dimension}, got {len(embedding)}"
                    )
                    validation_results["invalid_embeddings"] += 1
                    continue
                
                # Check for NaN or infinite values
                if any(not np.isfinite(val) for val in embedding):
                    validation_results["validation_errors"].append(
                        f"Invalid values (NaN/Inf) in embedding {embedding_data['id']}"
                    )
                    validation_results["invalid_embeddings"] += 1
                    continue
                
                # Calculate quality score (based on vector magnitude and distribution)
                magnitude = np.linalg.norm(embedding)
                std_dev = np.std(embedding)
                quality_score = min(1.0, max(0.1, magnitude * std_dev))  # Heuristic quality measure
                
                validation_results["quality_scores"].append(quality_score)
                validation_results["valid_embeddings"] += 1
            
            # Calculate summary statistics
            if validation_results["quality_scores"]:
                validation_results["average_quality_score"] = np.mean(validation_results["quality_scores"])
                validation_results["min_quality_score"] = np.min(validation_results["quality_scores"])
                validation_results["max_quality_score"] = np.max(validation_results["quality_scores"])
            else:
                validation_results["average_quality_score"] = 0.0
                validation_results["min_quality_score"] = 0.0
                validation_results["max_quality_score"] = 0.0
            
            validation_results["validation_passed"] = bool(
                validation_results["invalid_embeddings"] == 0 and
                validation_results["dimension_consistency"] and
                validation_results["average_quality_score"] > 0.1
            )
            
            logger.info(f"Embedding validation completed: {validation_results['valid_embeddings']}/{validation_results['total_embeddings']} valid")
            return validation_results
            
        except Exception as e:
            logger.error(f"Failed to validate embeddings: {str(e)}")
            raise
    
    async def store_embeddings(
        self, 
        collection_name: str, 
        embeddings_data: List[Dict[str, Any]],
        validation_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Store validated embeddings in ChromaDB"""
        try:
            start_time = datetime.utcnow()
            
            # Filter out invalid embeddings
            valid_embeddings = [
                data for data in embeddings_data 
                if len(data["embedding"]) == self.embedding_config.dimension and
                all(np.isfinite(val) for val in data["embedding"])
            ]
            
            if not valid_embeddings:
                raise ValueError("No valid embeddings to store")
            
            # Prepare data for ChromaDB
            ids = [data["id"] for data in valid_embeddings]
            embeddings = [data["embedding"] for data in valid_embeddings]
            documents = [data["document"] for data in valid_embeddings]
            metadatas = [data["metadata"] for data in valid_embeddings]
            
            # Store in ChromaDB
            success = await self.chromadb_client.add_embeddings(
                collection_name=collection_name,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            
            end_time = datetime.utcnow()
            processing_time = (end_time - start_time).total_seconds()
            
            storage_results = {
                "success": success,
                "collection_name": collection_name,
                "successful_count": len(valid_embeddings) if success else 0,
                "failed_count": len(embeddings_data) - len(valid_embeddings),
                "processing_time": processing_time,
                "storage_timestamp": end_time.isoformat()
            }
            
            logger.info(f"Stored {len(valid_embeddings)} embeddings in collection {collection_name}")
            return storage_results
            
        except Exception as e:
            logger.error(f"Failed to store embeddings: {str(e)}")
            raise
    
    async def generate_document_embeddings(
        self, 
        document_id: str,
        document_content: str,
        document_metadata: Dict[str, Any],
        collection_name: str = "financial_documents"
    ) -> Dict[str, Any]:
        """High-level method to generate embeddings for a complete document"""
        try:
            task_config = {
                "document_id": document_id,
                "document_content": document_content,
                "document_metadata": document_metadata,
                "collection_name": collection_name
            }
            
            return await self.execute(task_config)
            
        except Exception as e:
            logger.error(f"Failed to generate document embeddings: {str(e)}")
            raise
    
    async def update_embeddings(
        self, 
        document_id: str,
        collection_name: str = "financial_documents"
    ) -> Dict[str, Any]:
        """Update embeddings for a document (delete old, generate new)"""
        try:
            # Get existing embedding IDs for the document
            collection = await self.chromadb_client.get_or_create_collection(collection_name)
            
            def _get_existing_ids():
                # Query for existing embeddings with this document_id
                results = collection.get(
                    where={"document_id": document_id},
                    include=["metadatas"]
                )
                return results.get("ids", [])
            
            existing_ids = await asyncio.get_event_loop().run_in_executor(
                self.executor, _get_existing_ids
            )
            
            # Delete existing embeddings
            if existing_ids:
                await self.chromadb_client.delete_embeddings(collection_name, existing_ids)
                logger.info(f"Deleted {len(existing_ids)} existing embeddings for document {document_id}")
            
            # Note: This method would need the new document content and metadata
            # to generate new embeddings. In practice, this would be called with
            # the updated document data.
            
            return {
                "document_id": document_id,
                "deleted_embeddings": len(existing_ids),
                "status": "ready_for_regeneration"
            }
            
        except Exception as e:
            logger.error(f"Failed to update embeddings: {str(e)}")
            raise
    
    def close(self):
        """Clean up resources"""
        try:
            self.executor.shutdown(wait=True)
            logger.info("Embedding agent closed")
        except Exception as e:
            logger.error(f"Error closing embedding agent: {str(e)}")


# Global embedding agent instance
_embedding_agent: Optional[EmbeddingAgent] = None


async def get_embedding_agent(
    chromadb_client: Optional[DocIQChromaDBClient] = None,
    embedding_config: Optional[DocIQEmbeddingConfig] = None,
    processing_config: Optional[DocIQProcessingConfig] = None
) -> EmbeddingAgent:
    """Get or create embedding agent instance"""
    global _embedding_agent
    
    if _embedding_agent is None:
        if chromadb_client is None:
            from app.db.chromadb_client import get_chromadb_client
            chromadb_client = await get_chromadb_client()
        
        if embedding_config is None:
            embedding_config = DocIQEmbeddingConfig()
        
        if processing_config is None:
            processing_config = DocIQProcessingConfig()
        
        _embedding_agent = EmbeddingAgent(chromadb_client, embedding_config, processing_config)
    
    return _embedding_agent


async def close_embedding_agent():
    """Close the global embedding agent"""
    global _embedding_agent
    
    if _embedding_agent is not None:
        _embedding_agent.close()
        _embedding_agent = None