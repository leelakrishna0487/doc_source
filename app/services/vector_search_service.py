"""
DocIQ™ Vector Search Service

Provides advanced vector search and similarity functionality with
comprehensive metadata filtering, result caching, and performance optimization.
"""

import asyncio
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor

from app.db.chromadb_client import DocIQChromaDBClient
from app.agents.embedding_agent import EmbeddingAgent
from app.models.pydantic.dociq_settings_models import DocIQQAConfig, DocIQEmbeddingConfig
from app.utils.logger import get_logger

logger = get_logger(__name__)


class VectorSearchService:
    """
    Advanced vector search service for DocIQ™ financial documents
    
    Provides semantic search, similarity ranking, metadata filtering,
    result caching, and search result enrichment capabilities.
    """
    
    def __init__(
        self,
        chromadb_client: DocIQChromaDBClient,
        embedding_agent: EmbeddingAgent,
        qa_config: DocIQQAConfig,
        embedding_config: DocIQEmbeddingConfig
    ):
        """Initialize vector search service"""
        self.chromadb_client = chromadb_client
        self.embedding_agent = embedding_agent
        self.qa_config = qa_config
        self.embedding_config = embedding_config
        self.executor = ThreadPoolExecutor(max_workers=4)
        
        # Initialize search cache
        self.search_cache = {}
        self.cache_ttl = timedelta(minutes=30)  # Cache results for 30 minutes
        
        logger.info("Vector search service initialized")
    
    async def semantic_search(
        self,
        query: str,
        collection_name: str = "financial_documents",
        n_results: int = None,
        metadata_filters: Optional[Dict[str, Any]] = None,
        include_similarity_scores: bool = True,
        min_similarity_threshold: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Perform semantic search across financial document embeddings
        
        Args:
            query: Natural language search query
            collection_name: ChromaDB collection to search
            n_results: Maximum number of results to return
            metadata_filters: Filters to apply based on document metadata
            include_similarity_scores: Whether to include similarity scores
            min_similarity_threshold: Minimum similarity score threshold
            
        Returns:
            Search results with documents, metadata, and similarity scores
        """
        try:
            # Use default values from config if not provided
            if n_results is None:
                n_results = self.qa_config.max_results
            if min_similarity_threshold is None:
                min_similarity_threshold = self.qa_config.similarity_threshold
            
            # Check cache first
            cache_key = self._generate_cache_key(
                query, collection_name, n_results, metadata_filters
            )
            cached_result = self._get_cached_result(cache_key)
            if cached_result:
                logger.info(f"Returning cached search result for query: {query[:50]}...")
                return cached_result
            
            logger.info(f"Performing semantic search: {query[:100]}...")
            
            # Generate query embedding
            query_embedding = await self._generate_query_embedding(query)
            
            # Perform vector search with metadata filtering
            search_results = await self.chromadb_client.query_with_metadata_filters(
                collection_name=collection_name,
                query_embeddings=[query_embedding],
                metadata_filters=metadata_filters or {},
                n_results=n_results,
                include=["documents", "metadatas", "distances"]
            )
            
            # Process and enrich results
            enriched_results = await self._process_search_results(
                search_results, 
                min_similarity_threshold,
                include_similarity_scores
            )
            
            # Cache the results
            self._cache_result(cache_key, enriched_results)
            
            logger.info(f"Semantic search completed: {len(enriched_results.get('results', []))} results")
            return enriched_results
            
        except Exception as e:
            logger.error(f"Failed to perform semantic search: {str(e)}")
            raise
    
    async def similarity_search_by_document(
        self,
        document_id: str,
        collection_name: str = "financial_documents",
        n_results: int = None,
        metadata_filters: Optional[Dict[str, Any]] = None,
        exclude_self: bool = True
    ) -> Dict[str, Any]:
        """
        Find similar documents based on a reference document
        
        Args:
            document_id: ID of the reference document
            collection_name: ChromaDB collection to search
            n_results: Maximum number of results to return
            metadata_filters: Filters to apply based on document metadata
            exclude_self: Whether to exclude the reference document from results
            
        Returns:
            Similar documents with similarity scores and metadata
        """
        try:
            if n_results is None:
                n_results = self.qa_config.max_results
            
            logger.info(f"Finding similar documents to: {document_id}")
            
            # Get the reference document's embeddings
            collection = await self.chromadb_client.get_or_create_collection(collection_name)
            
            def _get_reference_embeddings():
                # Get all chunks for the reference document
                results = collection.get(
                    where={"document_id": document_id},
                    include=["embeddings", "metadatas"]
                )
                return results
            
            reference_data = await asyncio.get_event_loop().run_in_executor(
                self.executor, _get_reference_embeddings
            )
            
            if not reference_data.get("embeddings"):
                raise ValueError(f"No embeddings found for document: {document_id}")
            
            # Use the first embedding as the query (or average multiple embeddings)
            query_embedding = reference_data["embeddings"][0]
            if len(reference_data["embeddings"]) > 1:
                # Average multiple embeddings for better representation
                import numpy as np
                query_embedding = np.mean(reference_data["embeddings"], axis=0).tolist()
            
            # Add exclusion filter if needed
            if exclude_self:
                if metadata_filters is None:
                    metadata_filters = {}
                metadata_filters["document_id"] = {"$ne": document_id}
            
            # Perform similarity search
            search_results = await self.chromadb_client.query_with_metadata_filters(
                collection_name=collection_name,
                query_embeddings=[query_embedding],
                metadata_filters=metadata_filters or {},
                n_results=n_results,
                include=["documents", "metadatas", "distances"]
            )
            
            # Process results
            enriched_results = await self._process_search_results(
                search_results,
                self.qa_config.similarity_threshold,
                include_similarity_scores=True
            )
            
            # Add reference document info
            enriched_results["reference_document_id"] = document_id
            enriched_results["reference_chunks_count"] = len(reference_data["embeddings"])
            
            logger.info(f"Found {len(enriched_results.get('results', []))} similar documents")
            return enriched_results
            
        except Exception as e:
            logger.error(f"Failed to find similar documents: {str(e)}")
            raise
    
    async def filtered_search(
        self,
        metadata_filters: Dict[str, Any],
        collection_name: str = "financial_documents",
        n_results: int = None,
        sort_by: Optional[str] = None,
        sort_order: str = "desc"
    ) -> Dict[str, Any]:
        """
        Search documents based purely on metadata filters
        
        Args:
            metadata_filters: Filters to apply based on document metadata
            collection_name: ChromaDB collection to search
            n_results: Maximum number of results to return
            sort_by: Metadata field to sort by
            sort_order: Sort order ('asc' or 'desc')
            
        Returns:
            Filtered documents with metadata
        """
        try:
            if n_results is None:
                n_results = self.qa_config.max_results
            
            logger.info(f"Performing filtered search with filters: {metadata_filters}")
            
            collection = await self.chromadb_client.get_or_create_collection(collection_name)
            
            def _filtered_search():
                # Build ChromaDB where clause
                where_clause = self._build_where_clause(metadata_filters)
                
                # Get filtered results
                results = collection.get(
                    where=where_clause,
                    limit=n_results,
                    include=["documents", "metadatas"]
                )
                return results
            
            search_results = await asyncio.get_event_loop().run_in_executor(
                self.executor, _filtered_search
            )
            
            # Process and sort results
            processed_results = await self._process_filtered_results(
                search_results, sort_by, sort_order
            )
            
            logger.info(f"Filtered search completed: {len(processed_results.get('results', []))} results")
            return processed_results
            
        except Exception as e:
            logger.error(f"Failed to perform filtered search: {str(e)}")
            raise
    
    async def multi_collection_search(
        self,
        query: str,
        collection_names: List[str],
        n_results_per_collection: int = None,
        metadata_filters: Optional[Dict[str, Any]] = None,
        aggregate_results: bool = True
    ) -> Dict[str, Any]:
        """
        Search across multiple collections and aggregate results
        
        Args:
            query: Natural language search query
            collection_names: List of collections to search
            n_results_per_collection: Max results per collection
            metadata_filters: Filters to apply to all collections
            aggregate_results: Whether to merge and rank results across collections
            
        Returns:
            Search results from multiple collections
        """
        try:
            if n_results_per_collection is None:
                n_results_per_collection = self.qa_config.max_results // len(collection_names)
            
            logger.info(f"Multi-collection search across: {collection_names}")
            
            # Generate query embedding once
            query_embedding = await self._generate_query_embedding(query)
            
            # Search each collection concurrently
            search_tasks = []
            for collection_name in collection_names:
                task = self._search_single_collection(
                    query_embedding, collection_name, n_results_per_collection, metadata_filters
                )
                search_tasks.append(task)
            
            collection_results = await asyncio.gather(*search_tasks, return_exceptions=True)
            
            # Process results from each collection
            all_results = {}
            successful_searches = 0
            
            for i, result in enumerate(collection_results):
                collection_name = collection_names[i]
                
                if isinstance(result, Exception):
                    logger.warning(f"Search failed for collection {collection_name}: {str(result)}")
                    all_results[collection_name] = {"error": str(result), "results": []}
                else:
                    all_results[collection_name] = result
                    successful_searches += 1
            
            # Aggregate results if requested
            if aggregate_results and successful_searches > 0:
                aggregated = await self._aggregate_multi_collection_results(all_results)
                all_results["aggregated"] = aggregated
            
            all_results["query"] = query
            all_results["collections_searched"] = len(collection_names)
            all_results["successful_searches"] = successful_searches
            
            logger.info(f"Multi-collection search completed: {successful_searches}/{len(collection_names)} successful")
            return all_results
            
        except Exception as e:
            logger.error(f"Failed to perform multi-collection search: {str(e)}")
            raise
    
    async def get_search_suggestions(
        self,
        partial_query: str,
        collection_name: str = "financial_documents",
        max_suggestions: int = 5
    ) -> List[str]:
        """
        Generate search suggestions based on partial query and document content
        
        Args:
            partial_query: Partial search query
            collection_name: Collection to analyze for suggestions
            max_suggestions: Maximum number of suggestions to return
            
        Returns:
            List of suggested search queries
        """
        try:
            logger.info(f"Generating search suggestions for: {partial_query}")
            
            # Get sample documents to analyze common terms
            collection = await self.chromadb_client.get_or_create_collection(collection_name)
            
            def _get_sample_documents():
                # Get a sample of documents for analysis
                results = collection.get(
                    limit=100,
                    include=["documents", "metadatas"]
                )
                return results
            
            sample_data = await asyncio.get_event_loop().run_in_executor(
                self.executor, _get_sample_documents
            )
            
            # Analyze documents for relevant terms
            suggestions = await self._generate_suggestions(
                partial_query, sample_data, max_suggestions
            )
            
            logger.info(f"Generated {len(suggestions)} search suggestions")
            return suggestions
            
        except Exception as e:
            logger.error(f"Failed to generate search suggestions: {str(e)}")
            return []
    
    async def _generate_query_embedding(self, query: str) -> List[float]:
        """Generate embedding for search query"""
        try:
            # Use the embedding agent to generate query embedding
            embeddings_data = await self.embedding_agent._generate_batch_embeddings([query])
            return embeddings_data[0]
            
        except Exception as e:
            logger.error(f"Failed to generate query embedding: {str(e)}")
            raise
    
    async def _search_single_collection(
        self,
        query_embedding: List[float],
        collection_name: str,
        n_results: int,
        metadata_filters: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Search a single collection with the given parameters"""
        try:
            search_results = await self.chromadb_client.query_with_metadata_filters(
                collection_name=collection_name,
                query_embeddings=[query_embedding],
                metadata_filters=metadata_filters or {},
                n_results=n_results,
                include=["documents", "metadatas", "distances"]
            )
            
            return await self._process_search_results(
                search_results,
                self.qa_config.similarity_threshold,
                include_similarity_scores=True
            )
            
        except Exception as e:
            logger.error(f"Failed to search collection {collection_name}: {str(e)}")
            raise
    
    async def _process_search_results(
        self,
        raw_results: Dict[str, Any],
        min_similarity_threshold: float,
        include_similarity_scores: bool = True
    ) -> Dict[str, Any]:
        """Process and enrich search results"""
        try:
            processed_results = {
                "results": [],
                "total_found": 0,
                "search_timestamp": datetime.utcnow().isoformat(),
                "min_similarity_threshold": min_similarity_threshold
            }
            
            if not raw_results.get("documents") or not raw_results["documents"][0]:
                return processed_results
            
            documents = raw_results["documents"][0]
            metadatas = raw_results.get("metadatas", [[]])[0]
            distances = raw_results.get("distances", [[]])[0]
            
            for i, (document, metadata, distance) in enumerate(zip(documents, metadatas, distances)):
                # Convert distance to similarity score (ChromaDB uses cosine distance)
                similarity_score = 1.0 - distance
                
                # Apply similarity threshold
                if similarity_score < min_similarity_threshold:
                    continue
                
                result_item = {
                    "document": document,
                    "metadata": metadata or {},
                    "rank": len(processed_results["results"]) + 1
                }
                
                if include_similarity_scores:
                    result_item["similarity_score"] = similarity_score
                    result_item["distance"] = distance
                
                # Enrich with additional metadata
                result_item = await self._enrich_result_metadata(result_item)
                
                processed_results["results"].append(result_item)
            
            processed_results["total_found"] = len(processed_results["results"])
            
            # Sort by similarity score if available
            if include_similarity_scores:
                processed_results["results"].sort(
                    key=lambda x: x.get("similarity_score", 0), reverse=True
                )
                # Update ranks after sorting
                for i, result in enumerate(processed_results["results"]):
                    result["rank"] = i + 1
            
            return processed_results
            
        except Exception as e:
            logger.error(f"Failed to process search results: {str(e)}")
            raise
    
    async def _process_filtered_results(
        self,
        raw_results: Dict[str, Any],
        sort_by: Optional[str],
        sort_order: str
    ) -> Dict[str, Any]:
        """Process filtered search results"""
        try:
            processed_results = {
                "results": [],
                "total_found": 0,
                "search_timestamp": datetime.utcnow().isoformat(),
                "sort_by": sort_by,
                "sort_order": sort_order
            }
            
            if not raw_results.get("documents"):
                return processed_results
            
            documents = raw_results["documents"]
            metadatas = raw_results.get("metadatas", [])
            
            for i, (document, metadata) in enumerate(zip(documents, metadatas)):
                result_item = {
                    "document": document,
                    "metadata": metadata or {},
                    "rank": i + 1
                }
                
                # Enrich with additional metadata
                result_item = await self._enrich_result_metadata(result_item)
                processed_results["results"].append(result_item)
            
            # Sort results if requested
            if sort_by and processed_results["results"]:
                reverse_order = sort_order.lower() == "desc"
                try:
                    processed_results["results"].sort(
                        key=lambda x: x["metadata"].get(sort_by, ""),
                        reverse=reverse_order
                    )
                    # Update ranks after sorting
                    for i, result in enumerate(processed_results["results"]):
                        result["rank"] = i + 1
                except Exception as e:
                    logger.warning(f"Failed to sort results by {sort_by}: {str(e)}")
            
            processed_results["total_found"] = len(processed_results["results"])
            return processed_results
            
        except Exception as e:
            logger.error(f"Failed to process filtered results: {str(e)}")
            raise
    
    async def _enrich_result_metadata(self, result_item: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich result with additional metadata and context"""
        try:
            metadata = result_item.get("metadata", {})
            
            # Add document type classification
            if "chunk_type" in metadata:
                result_item["document_type"] = metadata["chunk_type"]
            
            # Add filing information if available
            filing_info = {}
            if "filing_type" in metadata:
                filing_info["type"] = metadata["filing_type"]
            if "filing_date" in metadata:
                filing_info["date"] = metadata["filing_date"]
            if "period_ended_on" in metadata:
                filing_info["period_ended"] = metadata["period_ended_on"]
            
            if filing_info:
                result_item["filing_info"] = filing_info
            
            # Add content preview (first 200 characters)
            document_text = result_item.get("document", "")
            if len(document_text) > 200:
                result_item["preview"] = document_text[:200] + "..."
            else:
                result_item["preview"] = document_text
            
            # Add word count
            result_item["word_count"] = len(document_text.split())
            
            return result_item
            
        except Exception as e:
            logger.warning(f"Failed to enrich result metadata: {str(e)}")
            return result_item
    
    async def _aggregate_multi_collection_results(
        self, 
        collection_results: Dict[str, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Aggregate and rank results from multiple collections"""
        try:
            all_results = []
            
            # Collect all results with collection info
            for collection_name, collection_data in collection_results.items():
                if collection_name == "aggregated" or "error" in collection_data:
                    continue
                
                for result in collection_data.get("results", []):
                    result["source_collection"] = collection_name
                    all_results.append(result)
            
            # Sort by similarity score if available
            if all_results and "similarity_score" in all_results[0]:
                all_results.sort(key=lambda x: x.get("similarity_score", 0), reverse=True)
            
            # Update ranks
            for i, result in enumerate(all_results):
                result["aggregated_rank"] = i + 1
            
            # Limit to max results
            max_results = self.qa_config.max_results
            if len(all_results) > max_results:
                all_results = all_results[:max_results]
            
            return {
                "results": all_results,
                "total_found": len(all_results),
                "aggregation_timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to aggregate multi-collection results: {str(e)}")
            return {"results": [], "total_found": 0, "error": str(e)}
    
    def _build_where_clause(self, metadata_filters: Dict[str, Any]) -> Dict[str, Any]:
        """Build ChromaDB where clause from metadata filters"""
        where_clause = {}
        
        for key, value in metadata_filters.items():
            if isinstance(value, dict):
                # Handle range queries and operators
                where_clause[key] = value
            elif isinstance(value, list):
                # Handle 'in' queries
                where_clause[key] = {"$in": value}
            else:
                # Direct equality match
                where_clause[key] = value
        
        return where_clause
    
    async def _generate_suggestions(
        self,
        partial_query: str,
        sample_data: Dict[str, Any],
        max_suggestions: int
    ) -> List[str]:
        """Generate search suggestions based on document content"""
        try:
            suggestions = []
            
            # Extract common financial terms from documents
            financial_terms = set()
            documents = sample_data.get("documents", [])
            
            for document in documents[:50]:  # Analyze first 50 documents
                # Simple term extraction (can be enhanced with NLP)
                words = document.lower().split()
                for word in words:
                    if len(word) > 3 and word.isalpha():
                        financial_terms.add(word)
            
            # Filter terms that match partial query
            partial_lower = partial_query.lower()
            matching_terms = [
                term for term in financial_terms 
                if term.startswith(partial_lower) and term != partial_lower
            ]
            
            # Add common financial query patterns
            common_patterns = [
                f"{partial_query} revenue",
                f"{partial_query} expenses",
                f"{partial_query} assets",
                f"{partial_query} liabilities",
                f"{partial_query} cash flow",
                f"{partial_query} balance sheet",
                f"{partial_query} income statement"
            ]
            
            # Combine and limit suggestions
            all_suggestions = list(matching_terms) + common_patterns
            suggestions = all_suggestions[:max_suggestions]
            
            return suggestions
            
        except Exception as e:
            logger.error(f"Failed to generate suggestions: {str(e)}")
            return []
    
    def _generate_cache_key(
        self,
        query: str,
        collection_name: str,
        n_results: int,
        metadata_filters: Optional[Dict[str, Any]]
    ) -> str:
        """Generate cache key for search results"""
        cache_data = {
            "query": query,
            "collection": collection_name,
            "n_results": n_results,
            "filters": metadata_filters or {}
        }
        cache_string = json.dumps(cache_data, sort_keys=True)
        return hashlib.md5(cache_string.encode()).hexdigest()
    
    def _get_cached_result(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Get cached search result if still valid"""
        if cache_key in self.search_cache:
            cached_data = self.search_cache[cache_key]
            if datetime.utcnow() - cached_data["timestamp"] < self.cache_ttl:
                return cached_data["result"]
            else:
                # Remove expired cache entry
                del self.search_cache[cache_key]
        return None
    
    def _cache_result(self, cache_key: str, result: Dict[str, Any]):
        """Cache search result"""
        self.search_cache[cache_key] = {
            "result": result,
            "timestamp": datetime.utcnow()
        }
        
        # Clean up old cache entries (simple cleanup)
        if len(self.search_cache) > 100:
            # Remove oldest entries
            sorted_keys = sorted(
                self.search_cache.keys(),
                key=lambda k: self.search_cache[k]["timestamp"]
            )
            for key in sorted_keys[:20]:  # Remove oldest 20 entries
                del self.search_cache[key]
    
    def clear_cache(self):
        """Clear search result cache"""
        self.search_cache.clear()
        logger.info("Search cache cleared")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return {
            "cache_size": len(self.search_cache),
            "cache_ttl_minutes": self.cache_ttl.total_seconds() / 60,
            "oldest_entry": min(
                (entry["timestamp"] for entry in self.search_cache.values()),
                default=None
            ),
            "newest_entry": max(
                (entry["timestamp"] for entry in self.search_cache.values()),
                default=None
            )
        }


# Global vector search service instance
_vector_search_service: Optional[VectorSearchService] = None


async def get_vector_search_service(
    chromadb_client: Optional[DocIQChromaDBClient] = None,
    embedding_agent: Optional[EmbeddingAgent] = None,
    qa_config: Optional[DocIQQAConfig] = None,
    embedding_config: Optional[DocIQEmbeddingConfig] = None
) -> VectorSearchService:
    """Get or create vector search service instance"""
    global _vector_search_service
    
    if _vector_search_service is None:
        if chromadb_client is None:
            from app.db.chromadb_client import get_chromadb_client
            chromadb_client = await get_chromadb_client()
        
        if embedding_agent is None:
            from app.agents.embedding_agent import get_embedding_agent
            embedding_agent = await get_embedding_agent(chromadb_client)
        
        if qa_config is None:
            qa_config = DocIQQAConfig()
        
        if embedding_config is None:
            embedding_config = DocIQEmbeddingConfig()
        
        _vector_search_service = VectorSearchService(
            chromadb_client, embedding_agent, qa_config, embedding_config
        )
    
    return _vector_search_service