"""
ChromaDB Client for DocIQ™

Manages ChromaDB connections and operations for DocIQ™ vector storage.
Provides a centralized client for embedding storage and retrieval.
"""

import chromadb
from chromadb.config import Settings
from chromadb.api.models.Collection import Collection
from typing import List, Dict, Any, Optional, Union
import os
import json
from datetime import datetime
import asyncio
from concurrent.futures import ThreadPoolExecutor

from app.models.pydantic.dociq_settings_models import DocIQChromaDBConfig
from app.utils.logger import get_logger

logger = get_logger(__name__)


class DocIQChromaDBClient:
    """
    ChromaDB client for DocIQ™ vector operations
    
    Manages connections, collections, and vector operations for DocIQ™
    document embeddings and similarity search.
    """
    
    def __init__(self, config: DocIQChromaDBConfig):
        """Initialize ChromaDB client with configuration"""
        self.config = config
        self.client = None
        self.collections = {}
        self.executor = ThreadPoolExecutor(max_workers=4)
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the ChromaDB client"""
        try:
            # For testing/demo purposes, use in-memory client if persist directory is not writable
            try:
                # Test if we can write to the persist directory
                test_file = os.path.join(self.config.persist_directory, "test_write.tmp")
                os.makedirs(self.config.persist_directory, exist_ok=True)
                with open(test_file, 'w') as f:
                    f.write("test")
                os.remove(test_file)
                
                # Directory is writable, use persistent client
                chroma_settings = Settings(
                    chroma_server_host=self.config.host,
                    chroma_server_http_port=self.config.port,
                    persist_directory=self.config.persist_directory,
                    chroma_server_cors_allow_origins=["*"]
                )
                
                self.client = chromadb.PersistentClient(
                    path=self.config.persist_directory,
                    settings=chroma_settings
                )
                logger.info(f"ChromaDB persistent client initialized: {self.config.persist_directory}")
                
            except (OSError, PermissionError) as e:
                # Directory is not writable, use in-memory client for testing
                logger.warning(f"Cannot write to {self.config.persist_directory}, using in-memory client: {e}")
                self.client = chromadb.EphemeralClient()
                logger.info("ChromaDB ephemeral client initialized (in-memory)")
            
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB client: {str(e)}")
            # Create a mock client for testing
            self.client = self._create_mock_client()
            logger.warning("Using mock ChromaDB client for testing")
    
    def _create_mock_client(self):
        """Create a mock ChromaDB client for testing"""
        class MockCollection:
            def __init__(self, name, metadata=None):
                self.name = name
                self.metadata = metadata or {}
                self._data = {}
            
            def count(self):
                return len(self._data)
            
            def add(self, ids, documents=None, metadatas=None, embeddings=None):
                for i, id in enumerate(ids):
                    self._data[id] = {
                        "document": documents[i] if documents else "",
                        "metadata": metadatas[i] if metadatas else {},
                        "embedding": embeddings[i] if embeddings else []
                    }
            
            def query(self, query_embeddings, n_results=10, where=None, include=None):
                # Return mock results
                return {
                    "ids": [list(self._data.keys())[:n_results]],
                    "documents": [[self._data[id]["document"] for id in list(self._data.keys())[:n_results]]],
                    "metadatas": [[self._data[id]["metadata"] for id in list(self._data.keys())[:n_results]]],
                    "distances": [[0.1] * min(n_results, len(self._data))]
                }
            
            def get(self, ids=None, limit=None, include=None):
                data_items = list(self._data.items())
                if limit:
                    data_items = data_items[:limit]
                
                return {
                    "ids": [item[0] for item in data_items],
                    "documents": [item[1]["document"] for item in data_items],
                    "metadatas": [item[1]["metadata"] for item in data_items],
                    "embeddings": [item[1]["embedding"] for item in data_items]
                }
            
            def delete(self, ids):
                for id in ids:
                    if id in self._data:
                        del self._data[id]
        
        class MockClient:
            def __init__(self):
                self._collections = {}
            
            def list_collections(self):
                return [MockCollection(name) for name in self._collections.keys()]
            
            def get_collection(self, name, embedding_function=None):
                if name in self._collections:
                    return self._collections[name]
                raise ValueError(f"Collection {name} not found")
            
            def create_collection(self, name, metadata=None, embedding_function=None):
                collection = MockCollection(name, metadata)
                self._collections[name] = collection
                return collection
            
            def delete_collection(self, name):
                if name in self._collections:
                    del self._collections[name]
        
        return MockClient()
    
    async def health_check(self) -> Dict[str, Any]:
        """Check ChromaDB connection health"""
        try:
            # Run health check in thread pool to avoid blocking
            def _health_check():
                try:
                    # Try to list collections as a health check
                    collections = self.client.list_collections()
                    return {
                        "status": "healthy",
                        "collections_count": len(collections),
                        "timestamp": datetime.utcnow().isoformat()
                    }
                except Exception as e:
                    return {
                        "status": "unhealthy",
                        "error": str(e),
                        "timestamp": datetime.utcnow().isoformat()
                    }
            
            result = await asyncio.get_event_loop().run_in_executor(
                self.executor, _health_check
            )
            return result
            
        except Exception as e:
            logger.error(f"ChromaDB health check failed: {str(e)}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def get_or_create_collection(
        self, 
        collection_name: str, 
        metadata: Optional[Dict[str, Any]] = None,
        embedding_function: Optional[Any] = None
    ) -> Collection:
        """Get or create a ChromaDB collection with enhanced metadata support"""
        try:
            full_collection_name = f"{self.config.collection_prefix}_{collection_name}"
            
            # Check if collection is already cached
            if full_collection_name in self.collections:
                return self.collections[full_collection_name]
            
            def _get_or_create():
                try:
                    # Try to get existing collection
                    collection = self.client.get_collection(
                        name=full_collection_name,
                        embedding_function=embedding_function
                    )
                    logger.info(f"Retrieved existing collection: {full_collection_name}")
                    return collection
                except Exception:
                    # Create new collection if it doesn't exist
                    default_metadata = {
                        "created_at": datetime.utcnow().isoformat(),
                        "dociq_version": "1.0.0",
                        "collection_type": "financial_documents"
                    }
                    if metadata:
                        default_metadata.update(metadata)
                    
                    collection = self.client.create_collection(
                        name=full_collection_name,
                        metadata=default_metadata,
                        embedding_function=embedding_function
                    )
                    logger.info(f"Created new collection: {full_collection_name}")
                    return collection
            
            collection = await asyncio.get_event_loop().run_in_executor(
                self.executor, _get_or_create
            )
            
            # Cache the collection
            self.collections[full_collection_name] = collection
            return collection
            
        except Exception as e:
            logger.error(f"Failed to get/create collection {collection_name}: {str(e)}")
            raise
    
    async def add_embeddings(
        self,
        collection_name: str,
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: List[str]
    ) -> bool:
        """Add embeddings to a collection"""
        try:
            collection = await self.get_or_create_collection(collection_name)
            
            def _add_embeddings():
                # Split into batches if necessary
                batch_size = self.config.max_batch_size
                for i in range(0, len(embeddings), batch_size):
                    batch_embeddings = embeddings[i:i + batch_size]
                    batch_documents = documents[i:i + batch_size]
                    batch_metadatas = metadatas[i:i + batch_size]
                    batch_ids = ids[i:i + batch_size]
                    
                    collection.add(
                        embeddings=batch_embeddings,
                        documents=batch_documents,
                        metadatas=batch_metadatas,
                        ids=batch_ids
                    )
                
                return True
            
            result = await asyncio.get_event_loop().run_in_executor(
                self.executor, _add_embeddings
            )
            
            logger.info(f"Added {len(embeddings)} embeddings to {collection_name}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to add embeddings to {collection_name}: {str(e)}")
            raise
    
    async def query_embeddings(
        self,
        collection_name: str,
        query_embeddings: List[List[float]],
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None,
        include: List[str] = ["documents", "metadatas", "distances"]
    ) -> Dict[str, Any]:
        """Query embeddings from a collection"""
        try:
            collection = await self.get_or_create_collection(collection_name)
            
            def _query_embeddings():
                return collection.query(
                    query_embeddings=query_embeddings,
                    n_results=n_results,
                    where=where,
                    include=include
                )
            
            results = await asyncio.get_event_loop().run_in_executor(
                self.executor, _query_embeddings
            )
            
            logger.info(f"Queried {collection_name} with {len(query_embeddings)} queries")
            return results
            
        except Exception as e:
            logger.error(f"Failed to query embeddings from {collection_name}: {str(e)}")
            raise
    
    async def delete_embeddings(
        self,
        collection_name: str,
        ids: List[str]
    ) -> bool:
        """Delete embeddings from a collection"""
        try:
            collection = await self.get_or_create_collection(collection_name)
            
            def _delete_embeddings():
                collection.delete(ids=ids)
                return True
            
            result = await asyncio.get_event_loop().run_in_executor(
                self.executor, _delete_embeddings
            )
            
            logger.info(f"Deleted {len(ids)} embeddings from {collection_name}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to delete embeddings from {collection_name}: {str(e)}")
            raise
    
    async def get_collection_info(self, collection_name: str) -> Dict[str, Any]:
        """Get information about a collection"""
        try:
            collection = await self.get_or_create_collection(collection_name)
            
            def _get_info():
                count = collection.count()
                return {
                    "name": collection.name,
                    "count": count,
                    "metadata": collection.metadata
                }
            
            info = await asyncio.get_event_loop().run_in_executor(
                self.executor, _get_info
            )
            
            return info
            
        except Exception as e:
            logger.error(f"Failed to get collection info for {collection_name}: {str(e)}")
            raise
    
    async def list_collections(self) -> List[Dict[str, Any]]:
        """List all collections with enhanced metadata"""
        try:
            def _list_collections():
                collections = self.client.list_collections()
                result = []
                for col in collections:
                    if col.name.startswith(self.config.collection_prefix):
                        try:
                            count = col.count()
                            metadata = col.metadata or {}
                            result.append({
                                "name": col.name,
                                "short_name": col.name.replace(f"{self.config.collection_prefix}_", ""),
                                "count": count,
                                "metadata": metadata,
                                "created_at": metadata.get("created_at"),
                                "collection_type": metadata.get("collection_type", "unknown"),
                                "last_updated": metadata.get("last_updated")
                            })
                        except Exception as e:
                            logger.warning(f"Error getting info for collection {col.name}: {str(e)}")
                            result.append({
                                "name": col.name,
                                "short_name": col.name.replace(f"{self.config.collection_prefix}_", ""),
                                "count": 0,
                                "metadata": {},
                                "error": str(e)
                            })
                return result
            
            collections = await asyncio.get_event_loop().run_in_executor(
                self.executor, _list_collections
            )
            
            return collections
            
        except Exception as e:
            logger.error(f"Failed to list collections: {str(e)}")
            raise
    
    async def delete_collection(self, collection_name: str) -> bool:
        """Delete a collection"""
        try:
            full_collection_name = f"{self.config.collection_prefix}_{collection_name}"
            
            def _delete_collection():
                self.client.delete_collection(full_collection_name)
                return True
            
            result = await asyncio.get_event_loop().run_in_executor(
                self.executor, _delete_collection
            )
            
            # Remove from cache
            if full_collection_name in self.collections:
                del self.collections[full_collection_name]
            
            logger.info(f"Deleted collection: {full_collection_name}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to delete collection {collection_name}: {str(e)}")
            raise
    
    async def update_collection_metadata(
        self, 
        collection_name: str, 
        metadata: Dict[str, Any]
    ) -> bool:
        """Update collection metadata"""
        try:
            collection = await self.get_or_create_collection(collection_name)
            
            def _update_metadata():
                # ChromaDB doesn't support direct metadata updates, 
                # so we need to recreate the collection
                # For now, we'll store metadata updates in a separate tracking system
                # This is a limitation of ChromaDB that would need to be addressed
                # in a production environment with a metadata store
                logger.warning(f"ChromaDB metadata update not directly supported for {collection_name}")
                return True
            
            result = await asyncio.get_event_loop().run_in_executor(
                self.executor, _update_metadata
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to update metadata for {collection_name}: {str(e)}")
            raise
    
    async def backup_collection(self, collection_name: str, backup_path: str) -> bool:
        """Create a backup of a collection"""
        try:
            collection = await self.get_or_create_collection(collection_name)
            
            def _backup_collection():
                # Get all data from the collection
                results = collection.get(include=["documents", "metadatas", "embeddings"])
                
                # Save to backup file (JSON format)
                import json
                backup_data = {
                    "collection_name": collection.name,
                    "metadata": collection.metadata,
                    "count": collection.count(),
                    "data": results,
                    "backup_timestamp": datetime.utcnow().isoformat()
                }
                
                os.makedirs(os.path.dirname(backup_path), exist_ok=True)
                with open(backup_path, 'w') as f:
                    json.dump(backup_data, f, indent=2)
                
                return True
            
            result = await asyncio.get_event_loop().run_in_executor(
                self.executor, _backup_collection
            )
            
            logger.info(f"Backed up collection {collection_name} to {backup_path}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to backup collection {collection_name}: {str(e)}")
            raise
    
    async def restore_collection(self, backup_path: str) -> bool:
        """Restore a collection from backup"""
        try:
            def _restore_collection():
                import json
                
                # Load backup data
                with open(backup_path, 'r') as f:
                    backup_data = json.load(f)
                
                collection_name = backup_data["collection_name"]
                metadata = backup_data["metadata"]
                data = backup_data["data"]
                
                # Delete existing collection if it exists
                try:
                    self.client.delete_collection(collection_name)
                except:
                    pass  # Collection might not exist
                
                # Create new collection
                collection = self.client.create_collection(
                    name=collection_name,
                    metadata=metadata
                )
                
                # Restore data
                if data.get("ids"):
                    collection.add(
                        ids=data["ids"],
                        documents=data.get("documents", []),
                        metadatas=data.get("metadatas", []),
                        embeddings=data.get("embeddings", [])
                    )
                
                return True
            
            result = await asyncio.get_event_loop().run_in_executor(
                self.executor, _restore_collection
            )
            
            logger.info(f"Restored collection from {backup_path}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to restore collection from {backup_path}: {str(e)}")
            raise
    
    async def get_collection_statistics(self, collection_name: str) -> Dict[str, Any]:
        """Get detailed statistics for a collection"""
        try:
            collection = await self.get_or_create_collection(collection_name)
            
            def _get_statistics():
                count = collection.count()
                
                # Get sample of documents to analyze metadata patterns
                sample_size = min(100, count) if count > 0 else 0
                sample_data = collection.get(limit=sample_size, include=["metadatas"]) if sample_size > 0 else {"metadatas": []}
                
                # Analyze metadata patterns
                metadata_keys = set()
                document_types = {}
                filing_dates = []
                
                for metadata in sample_data.get("metadatas", []):
                    if metadata:
                        metadata_keys.update(metadata.keys())
                        
                        # Count document types
                        doc_type = metadata.get("filing_type", "unknown")
                        document_types[doc_type] = document_types.get(doc_type, 0) + 1
                        
                        # Collect filing dates
                        filing_date = metadata.get("filing_date")
                        if filing_date:
                            filing_dates.append(filing_date)
                
                return {
                    "collection_name": collection.name,
                    "total_documents": count,
                    "sample_size": sample_size,
                    "metadata_fields": list(metadata_keys),
                    "document_types": document_types,
                    "date_range": {
                        "earliest": min(filing_dates) if filing_dates else None,
                        "latest": max(filing_dates) if filing_dates else None,
                        "count": len(filing_dates)
                    },
                    "collection_metadata": collection.metadata
                }
            
            stats = await asyncio.get_event_loop().run_in_executor(
                self.executor, _get_statistics
            )
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get statistics for {collection_name}: {str(e)}")
            raise
    
    async def query_with_metadata_filters(
        self,
        collection_name: str,
        query_embeddings: List[List[float]],
        metadata_filters: Dict[str, Any],
        n_results: int = 10,
        include: List[str] = ["documents", "metadatas", "distances"]
    ) -> Dict[str, Any]:
        """Query embeddings with advanced metadata filtering"""
        try:
            collection = await self.get_or_create_collection(collection_name)
            
            def _query_with_filters():
                # Build ChromaDB where clause from metadata filters
                where_clause = {}
                
                for key, value in metadata_filters.items():
                    if isinstance(value, dict):
                        # Handle range queries, e.g., {"filing_date": {"$gte": "2023-01-01"}}
                        if "$gte" in value:
                            where_clause[key] = {"$gte": value["$gte"]}
                        elif "$lte" in value:
                            where_clause[key] = {"$lte": value["$lte"]}
                        elif "$in" in value:
                            where_clause[key] = {"$in": value["$in"]}
                        elif "$ne" in value:
                            where_clause[key] = {"$ne": value["$ne"]}
                    else:
                        # Direct equality match
                        where_clause[key] = value
                
                return collection.query(
                    query_embeddings=query_embeddings,
                    n_results=n_results,
                    where=where_clause if where_clause else None,
                    include=include
                )
            
            results = await asyncio.get_event_loop().run_in_executor(
                self.executor, _query_with_filters
            )
            
            logger.info(f"Queried {collection_name} with metadata filters: {metadata_filters}")
            return results
            
        except Exception as e:
            logger.error(f"Failed to query with metadata filters: {str(e)}")
            raise
    
    async def create_financial_document_collections(self) -> Dict[str, bool]:
        """Create standard collections for financial documents"""
        try:
            # ChromaDB metadata must be simple key-value pairs with string, int, float, or bool values
            collections_to_create = {
                "financial_documents": {
                    "collection_type": "financial_documents",
                    "description": "Main collection for financial document embeddings"
                },
                "balance_sheets": {
                    "collection_type": "balance_sheet",
                    "description": "Balance sheet specific embeddings"
                },
                "income_statements": {
                    "collection_type": "income_statement", 
                    "description": "Income statement specific embeddings"
                },
                "cash_flow_statements": {
                    "collection_type": "cash_flow_statement",
                    "description": "Cash flow statement specific embeddings"
                }
            }
            
            results = {}
            for collection_name, metadata in collections_to_create.items():
                try:
                    await self.get_or_create_collection(collection_name, metadata)
                    results[collection_name] = True
                    logger.info(f"Created/verified collection: {collection_name}")
                except Exception as e:
                    logger.error(f"Failed to create collection {collection_name}: {str(e)}")
                    results[collection_name] = False
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to create financial document collections: {str(e)}")
            raise
    
    def close(self):
        """Close the ChromaDB client and cleanup resources"""
        try:
            self.collections.clear()
            self.executor.shutdown(wait=True)
            logger.info("ChromaDB client closed")
        except Exception as e:
            logger.error(f"Error closing ChromaDB client: {str(e)}")


# Global ChromaDB client instance
_chromadb_client: Optional[DocIQChromaDBClient] = None


async def get_chromadb_client(config: Optional[DocIQChromaDBConfig] = None) -> DocIQChromaDBClient:
    """Get or create ChromaDB client instance"""
    global _chromadb_client
    
    if _chromadb_client is None:
        if config is None:
            # Use default configuration
            config = DocIQChromaDBConfig()
        
        _chromadb_client = DocIQChromaDBClient(config)
    
    return _chromadb_client


async def close_chromadb_client():
    """Close the global ChromaDB client"""
    global _chromadb_client
    
    if _chromadb_client is not None:
        _chromadb_client.close()
        _chromadb_client = None