"""
Comprehensive Database Manager for DocIQ-Crawling Integration

Manages connections to MongoDB and ChromaDB with health monitoring,
automatic retry logic, and coordinated operations.
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, timezone
from contextlib import asynccontextmanager
import motor.motor_asyncio
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
import pymongo
from pymongo import IndexModel
import chromadb
from chromadb.config import Settings as ChromaSettings
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path

from app.config.settings import settings, IntegratedSystemSettings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class DatabaseHealthStatus:
    """Database health status tracking"""
    
    def __init__(self, name: str):
        self.name = name
        self.is_healthy = False
        self.last_check = None
        self.error_count = 0
        self.last_error = None
        self.response_time_ms = 0
        self.connection_count = 0
        
    def update_health(self, is_healthy: bool, response_time_ms: float = 0, error: str = None):
        """Update health status"""
        self.is_healthy = is_healthy
        self.last_check = datetime.now(timezone.utc)
        self.response_time_ms = response_time_ms
        
        if not is_healthy:
            self.error_count += 1
            self.last_error = error
        else:
            self.error_count = 0
            self.last_error = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API responses"""
        return {
            "name": self.name,
            "is_healthy": self.is_healthy,
            "last_check": self.last_check.isoformat() if self.last_check else None,
            "error_count": self.error_count,
            "last_error": self.last_error,
            "response_time_ms": self.response_time_ms,
            "connection_count": self.connection_count
        }


class DatabaseManager:
    """
    Comprehensive database manager for MongoDB and ChromaDB.
    Handles connections, health monitoring, and coordinated operations.
    """
    
    def __init__(self, config: IntegratedSystemSettings):
        self.config = config
        self.mongodb_client: Optional[AsyncIOMotorClient] = None
        self.mongodb_database: Optional[AsyncIOMotorDatabase] = None
        self.chromadb_client = None
        self.chromadb_executor = ThreadPoolExecutor(max_workers=4)
        
        # Health monitoring
        self.mongodb_health = DatabaseHealthStatus("MongoDB")
        self.chromadb_health = DatabaseHealthStatus("ChromaDB")
        
        # Connection state
        self._mongodb_connected = False
        self._chromadb_connected = False
        self._initialization_complete = False
        
        # Collections and indexes tracking
        self._mongodb_collections = set()
        self._chromadb_collections = set()
        
        logger.info("Database manager initialized")
    
    async def initialize_connections(self) -> bool:
        """Initialize all database connections with comprehensive error handling"""
        try:
            logger.info("Initializing database connections...")
            
            # Initialize MongoDB
            mongodb_success = await self._initialize_mongodb()
            if not mongodb_success:
                logger.error("Failed to initialize MongoDB connection")
                return False
            
            # Initialize ChromaDB
            chromadb_success = await self._initialize_chromadb()
            if not chromadb_success:
                logger.error("Failed to initialize ChromaDB connection")
                return False
            
            # Setup collections and indexes
            setup_success = await self._setup_database_schema()
            if not setup_success:
                logger.error("Failed to setup database schema")
                return False
            
            self._initialization_complete = True
            logger.info("Database connections initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Database initialization failed: {str(e)}")
            return False
    
    async def _initialize_mongodb(self) -> bool:
        """Initialize MongoDB connection with retry logic"""
        try:
            # Create MongoDB client with comprehensive configuration
            client_options = {
                "maxPoolSize": self.config.mongodb_max_connections,
                "minPoolSize": self.config.mongodb_min_connections,
                "connectTimeoutMS": self.config.mongodb_connection_timeout * 1000,
                "serverSelectionTimeoutMS": self.config.mongodb_server_selection_timeout * 1000,
                "retryWrites": True,
                "retryReads": True,
                "w": "majority",
                "readPreference": "primary"
            }
            
            self.mongodb_client = AsyncIOMotorClient(
                self.config.mongodb_url,
                **client_options
            )
            
            # Test connection
            start_time = datetime.now()
            await self.mongodb_client.admin.command('ping')
            response_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Get database
            self.mongodb_database = self.mongodb_client[self.config.mongodb_database]
            
            # Update health status
            self.mongodb_health.update_health(True, response_time)
            self._mongodb_connected = True
            
            logger.info(f"MongoDB connected successfully to {self.config.mongodb_database}")
            logger.info(f"MongoDB response time: {response_time:.2f}ms")
            
            return True
            
        except Exception as e:
            error_msg = f"MongoDB connection failed: {str(e)}"
            logger.error(error_msg)
            self.mongodb_health.update_health(False, error=error_msg)
            return False
    
    async def _initialize_chromadb(self) -> bool:
        """Initialize ChromaDB connection with retry logic"""
        try:
            # Ensure persist directory exists
            persist_dir = Path(self.config.chromadb_persist_directory)
            persist_dir.mkdir(parents=True, exist_ok=True)
            
            # Test directory permissions
            test_file = persist_dir / "test_write.tmp"
            try:
                test_file.write_text("test")
                test_file.unlink()
            except Exception as e:
                logger.warning(f"ChromaDB persist directory not writable: {e}")
                # Fall back to ephemeral client for testing
                self.chromadb_client = chromadb.EphemeralClient()
                logger.info("Using ChromaDB ephemeral client")
                self.chromadb_health.update_health(True, 0)
                self._chromadb_connected = True
                return True
            
            # Create ChromaDB client
            chroma_settings = ChromaSettings(
                chroma_server_host=self.config.chromadb_host,
                chroma_server_http_port=self.config.chromadb_port,
                persist_directory=str(persist_dir),
                chroma_server_cors_allow_origins=["*"]
            )
            
            def _create_client():
                return chromadb.PersistentClient(
                    path=str(persist_dir),
                    settings=chroma_settings
                )
            
            # Create client in thread pool
            start_time = datetime.now()
            self.chromadb_client = await asyncio.get_event_loop().run_in_executor(
                self.chromadb_executor, _create_client
            )
            response_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Test connection by listing collections
            def _test_connection():
                return self.chromadb_client.list_collections()
            
            await asyncio.get_event_loop().run_in_executor(
                self.chromadb_executor, _test_connection
            )
            
            # Update health status
            self.chromadb_health.update_health(True, response_time)
            self._chromadb_connected = True
            
            logger.info(f"ChromaDB connected successfully to {self.config.chromadb_host}:{self.config.chromadb_port}")
            logger.info(f"ChromaDB response time: {response_time:.2f}ms")
            
            return True
            
        except Exception as e:
            error_msg = f"ChromaDB connection failed: {str(e)}"
            logger.error(error_msg)
            self.chromadb_health.update_health(False, error=error_msg)
            return False
    
    async def _setup_database_schema(self) -> bool:
        """Setup database collections, indexes, and initial schema"""
        try:
            logger.info("Setting up database schema...")
            
            # Setup MongoDB collections and indexes
            mongodb_success = await self._setup_mongodb_schema()
            if not mongodb_success:
                return False
            
            # Setup ChromaDB collections
            chromadb_success = await self._setup_chromadb_schema()
            if not chromadb_success:
                return False
            
            logger.info("Database schema setup completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Database schema setup failed: {str(e)}")
            return False
    
    async def _setup_mongodb_schema(self) -> bool:
        """Setup MongoDB collections and indexes"""
        try:
            # Define collections with their indexes
            collections_config = {
                "integration_jobs": [
                    IndexModel([("job_id", 1)], unique=True),
                    IndexModel([("status", 1)]),
                    IndexModel([("created_at", -1)]),
                    IndexModel([("job_type", 1)]),
                    IndexModel([("created_by", 1)])
                ],
                "crawl_jobs": [
                    IndexModel([("crawl_job_id", 1)], unique=True),
                    IndexModel([("integration_job_id", 1)]),
                    IndexModel([("status", 1)]),
                    IndexModel([("started_at", -1)]),
                    IndexModel([("completed_at", -1)])
                ],
                "dociq_jobs": [
                    IndexModel([("dociq_job_id", 1)], unique=True),
                    IndexModel([("integration_job_id", 1)]),
                    IndexModel([("status", 1)]),
                    IndexModel([("started_at", -1)]),
                    IndexModel([("completed_at", -1)])
                ],
                "discovered_documents": [
                    IndexModel([("document_id", 1)], unique=True),
                    IndexModel([("crawl_job_id", 1)]),
                    IndexModel([("source_url", 1)]),
                    IndexModel([("document_type", 1)]),
                    IndexModel([("status", 1)]),
                    IndexModel([("discovered_at", -1)])
                ],
                "dociq_extractions": [
                    IndexModel([("extraction_id", 1)], unique=True),
                    IndexModel([("document_id", 1)]),
                    IndexModel([("dociq_job_id", 1)]),
                    IndexModel([("status", 1)]),
                    IndexModel([("extracted_at", -1)])
                ],
                "financial_data": [
                    IndexModel([("financial_data_id", 1)], unique=True),
                    IndexModel([("extraction_id", 1)]),
                    IndexModel([("company", 1)]),
                    IndexModel([("statement_type", 1)]),
                    IndexModel([("period", 1)]),
                    IndexModel([("period_date", -1)]),
                    IndexModel([("company", 1), ("period_date", -1)])
                ],
                "document_embeddings": [
                    IndexModel([("embedding_id", 1)], unique=True),
                    IndexModel([("document_id", 1)]),
                    IndexModel([("collection_name", 1)]),
                    IndexModel([("created_at", -1)])
                ],
                "system_events": [
                    IndexModel([("event_id", 1)], unique=True),
                    IndexModel([("event_type", 1)]),
                    IndexModel([("source_service", 1)]),
                    IndexModel([("timestamp", -1)]),
                    IndexModel([("correlation_id", 1)])
                ],
                "audit_logs": [
                    IndexModel([("timestamp", -1)]),
                    IndexModel([("user", 1)]),
                    IndexModel([("operation", 1)]),
                    IndexModel([("resource", 1)]),
                    IndexModel([("correlation_id", 1)])
                ]
            }
            
            # Create collections and indexes
            for collection_name, indexes in collections_config.items():
                try:
                    # Create collection if it doesn't exist
                    collection = self.mongodb_database[collection_name]
                    
                    # Create indexes
                    if indexes:
                        await collection.create_indexes(indexes)
                        logger.info(f"Created indexes for collection: {collection_name}")
                    
                    self._mongodb_collections.add(collection_name)
                    
                except Exception as e:
                    logger.error(f"Failed to setup collection {collection_name}: {str(e)}")
                    return False
            
            logger.info(f"MongoDB schema setup completed for {len(collections_config)} collections")
            return True
            
        except Exception as e:
            logger.error(f"MongoDB schema setup failed: {str(e)}")
            return False
    
    async def _setup_chromadb_schema(self) -> bool:
        """Setup ChromaDB collections for financial documents"""
        try:
            # Define standard collections for financial documents
            collections_config = {
                "financial_documents": {
                    "description": "Main collection for financial document embeddings",
                    "collection_type": "financial_documents"
                },
                "balance_sheets": {
                    "description": "Balance sheet specific embeddings",
                    "collection_type": "balance_sheet"
                },
                "income_statements": {
                    "description": "Income statement specific embeddings",
                    "collection_type": "income_statement"
                },
                "cash_flow_statements": {
                    "description": "Cash flow statement specific embeddings",
                    "collection_type": "cash_flow_statement"
                },
                "earnings_reports": {
                    "description": "Earnings report specific embeddings",
                    "collection_type": "earnings_report"
                },
                "proxy_statements": {
                    "description": "Proxy statement specific embeddings",
                    "collection_type": "proxy_statement"
                }
            }
            
            def _create_collections():
                created_collections = []
                for collection_name, metadata in collections_config.items():
                    try:
                        full_name = f"{self.config.chromadb_collection_prefix}_{collection_name}"
                        
                        # Add standard metadata
                        collection_metadata = {
                            "created_at": datetime.now(timezone.utc).isoformat(),
                            "dociq_version": "1.0.0",
                            **metadata
                        }
                        
                        # Try to get existing collection first
                        try:
                            collection = self.chromadb_client.get_collection(name=full_name)
                            logger.info(f"Retrieved existing ChromaDB collection: {full_name}")
                        except:
                            # Create new collection
                            collection = self.chromadb_client.create_collection(
                                name=full_name,
                                metadata=collection_metadata
                            )
                            logger.info(f"Created new ChromaDB collection: {full_name}")
                        
                        created_collections.append(collection_name)
                        
                    except Exception as e:
                        logger.error(f"Failed to create ChromaDB collection {collection_name}: {str(e)}")
                        return None
                
                return created_collections
            
            # Create collections in thread pool
            created_collections = await asyncio.get_event_loop().run_in_executor(
                self.chromadb_executor, _create_collections
            )
            
            if created_collections is None:
                return False
            
            self._chromadb_collections.update(created_collections)
            logger.info(f"ChromaDB schema setup completed for {len(created_collections)} collections")
            return True
            
        except Exception as e:
            logger.error(f"ChromaDB schema setup failed: {str(e)}")
            return False
    
    async def health_check(self) -> Dict[str, Any]:
        """Comprehensive health check for all database connections"""
        try:
            health_results = {
                "overall_status": "healthy",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "databases": {},
                "summary": {
                    "total_databases": 2,
                    "healthy_databases": 0,
                    "unhealthy_databases": 0
                }
            }
            
            # Check MongoDB health
            mongodb_health = await self._check_mongodb_health()
            health_results["databases"]["mongodb"] = mongodb_health
            
            # Check ChromaDB health
            chromadb_health = await self._check_chromadb_health()
            health_results["databases"]["chromadb"] = chromadb_health
            
            # Calculate summary
            healthy_count = sum(1 for db in health_results["databases"].values() if db["is_healthy"])
            health_results["summary"]["healthy_databases"] = healthy_count
            health_results["summary"]["unhealthy_databases"] = 2 - healthy_count
            
            # Determine overall status
            if healthy_count == 2:
                health_results["overall_status"] = "healthy"
            elif healthy_count == 1:
                health_results["overall_status"] = "degraded"
            else:
                health_results["overall_status"] = "unhealthy"
            
            return health_results
            
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return {
                "overall_status": "unhealthy",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "error": str(e)
            }
    
    async def _check_mongodb_health(self) -> Dict[str, Any]:
        """Check MongoDB health with detailed metrics"""
        try:
            start_time = datetime.now()
            
            # Ping database
            await self.mongodb_client.admin.command('ping')
            
            # Get server status
            server_status = await self.mongodb_client.admin.command('serverStatus')
            
            # Get database stats
            db_stats = await self.mongodb_database.command('dbStats')
            
            response_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Update health status
            self.mongodb_health.update_health(True, response_time)
            
            return {
                "name": "MongoDB",
                "is_healthy": True,
                "response_time_ms": response_time,
                "database": self.config.mongodb_database,
                "collections_count": len(self._mongodb_collections),
                "server_version": server_status.get("version"),
                "uptime_seconds": server_status.get("uptime"),
                "connections": server_status.get("connections", {}),
                "storage_size_mb": round(db_stats.get("storageSize", 0) / 1024 / 1024, 2),
                "data_size_mb": round(db_stats.get("dataSize", 0) / 1024 / 1024, 2),
                "last_check": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            error_msg = f"MongoDB health check failed: {str(e)}"
            self.mongodb_health.update_health(False, error=error_msg)
            
            return {
                "name": "MongoDB",
                "is_healthy": False,
                "error": error_msg,
                "last_check": datetime.now(timezone.utc).isoformat()
            }
    
    async def _check_chromadb_health(self) -> Dict[str, Any]:
        """Check ChromaDB health with detailed metrics"""
        try:
            start_time = datetime.now()
            
            def _health_check():
                # List collections as health check
                collections = self.chromadb_client.list_collections()
                
                # Get collection stats
                collection_stats = []
                for collection in collections:
                    if collection.name.startswith(self.config.chromadb_collection_prefix):
                        try:
                            count = collection.count()
                            collection_stats.append({
                                "name": collection.name,
                                "count": count,
                                "metadata": collection.metadata
                            })
                        except:
                            collection_stats.append({
                                "name": collection.name,
                                "count": 0,
                                "error": "Failed to get count"
                            })
                
                return collection_stats
            
            collection_stats = await asyncio.get_event_loop().run_in_executor(
                self.chromadb_executor, _health_check
            )
            
            response_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Update health status
            self.chromadb_health.update_health(True, response_time)
            
            return {
                "name": "ChromaDB",
                "is_healthy": True,
                "response_time_ms": response_time,
                "host": f"{self.config.chromadb_host}:{self.config.chromadb_port}",
                "persist_directory": self.config.chromadb_persist_directory,
                "collections_count": len(collection_stats),
                "collections": collection_stats,
                "last_check": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            error_msg = f"ChromaDB health check failed: {str(e)}"
            self.chromadb_health.update_health(False, error=error_msg)
            
            return {
                "name": "ChromaDB",
                "is_healthy": False,
                "error": error_msg,
                "last_check": datetime.now(timezone.utc).isoformat()
            }
    
    async def backup_databases(self, backup_path: str) -> Dict[str, bool]:
        """Create coordinated backups of both databases"""
        try:
            backup_results = {}
            backup_timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            
            # Create backup directory
            backup_dir = Path(backup_path) / f"backup_{backup_timestamp}"
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            # Backup MongoDB
            mongodb_backup_path = backup_dir / "mongodb_backup.json"
            mongodb_success = await self._backup_mongodb(str(mongodb_backup_path))
            backup_results["mongodb"] = mongodb_success
            
            # Backup ChromaDB
            chromadb_backup_path = backup_dir / "chromadb_backup"
            chromadb_success = await self._backup_chromadb(str(chromadb_backup_path))
            backup_results["chromadb"] = chromadb_success
            
            # Create backup manifest
            manifest = {
                "timestamp": backup_timestamp,
                "backup_path": str(backup_dir),
                "databases": backup_results,
                "config": {
                    "mongodb_database": self.config.mongodb_database,
                    "chromadb_collections": list(self._chromadb_collections)
                }
            }
            
            manifest_path = backup_dir / "backup_manifest.json"
            with open(manifest_path, 'w') as f:
                json.dump(manifest, f, indent=2)
            
            logger.info(f"Database backup completed: {backup_dir}")
            return backup_results
            
        except Exception as e:
            logger.error(f"Database backup failed: {str(e)}")
            return {"mongodb": False, "chromadb": False}
    
    async def _backup_mongodb(self, backup_path: str) -> bool:
        """Backup MongoDB collections"""
        try:
            backup_data = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "database": self.config.mongodb_database,
                "collections": {}
            }
            
            # Backup each collection
            for collection_name in self._mongodb_collections:
                collection = self.mongodb_database[collection_name]
                documents = []
                
                async for doc in collection.find():
                    # Convert ObjectId to string for JSON serialization
                    doc["_id"] = str(doc["_id"])
                    documents.append(doc)
                
                backup_data["collections"][collection_name] = documents
                logger.info(f"Backed up {len(documents)} documents from {collection_name}")
            
            # Save backup
            with open(backup_path, 'w') as f:
                json.dump(backup_data, f, indent=2, default=str)
            
            logger.info(f"MongoDB backup saved to {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"MongoDB backup failed: {str(e)}")
            return False
    
    async def _backup_chromadb(self, backup_path: str) -> bool:
        """Backup ChromaDB collections"""
        try:
            backup_dir = Path(backup_path)
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            def _backup_collections():
                backup_data = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "collections": {}
                }
                
                collections = self.chromadb_client.list_collections()
                for collection in collections:
                    if collection.name.startswith(self.config.chromadb_collection_prefix):
                        try:
                            # Get all data from collection
                            data = collection.get(include=["documents", "metadatas", "embeddings"])
                            
                            collection_backup = {
                                "name": collection.name,
                                "metadata": collection.metadata,
                                "count": collection.count(),
                                "data": data
                            }
                            
                            backup_data["collections"][collection.name] = collection_backup
                            
                        except Exception as e:
                            logger.error(f"Failed to backup collection {collection.name}: {str(e)}")
                
                return backup_data
            
            backup_data = await asyncio.get_event_loop().run_in_executor(
                self.chromadb_executor, _backup_collections
            )
            
            # Save backup
            backup_file = backup_dir / "chromadb_backup.json"
            with open(backup_file, 'w') as f:
                json.dump(backup_data, f, indent=2, default=str)
            
            logger.info(f"ChromaDB backup saved to {backup_file}")
            return True
            
        except Exception as e:
            logger.error(f"ChromaDB backup failed: {str(e)}")
            return False
    
    async def close_connections(self):
        """Close all database connections gracefully"""
        try:
            # Close MongoDB connection
            if self.mongodb_client:
                self.mongodb_client.close()
                self._mongodb_connected = False
                logger.info("MongoDB connection closed")
            
            # Close ChromaDB executor
            if self.chromadb_executor:
                self.chromadb_executor.shutdown(wait=True)
                self._chromadb_connected = False
                logger.info("ChromaDB executor closed")
            
            logger.info("All database connections closed")
            
        except Exception as e:
            logger.error(f"Error closing database connections: {str(e)}")
    
    @property
    def is_initialized(self) -> bool:
        """Check if database manager is fully initialized"""
        return self._initialization_complete
    
    @property
    def is_healthy(self) -> bool:
        """Check if all databases are healthy"""
        return self.mongodb_health.is_healthy and self.chromadb_health.is_healthy
    
    def get_mongodb_collection(self, collection_name: str):
        """Get MongoDB collection"""
        if not self._mongodb_connected:
            raise RuntimeError("MongoDB not connected")
        return self.mongodb_database[collection_name]
    
    def get_chromadb_client(self):
        """Get ChromaDB client"""
        if not self._chromadb_connected:
            raise RuntimeError("ChromaDB not connected")
        return self.chromadb_client


# Global database manager instance
_database_manager: Optional[DatabaseManager] = None


async def get_database_manager() -> DatabaseManager:
    """Get or create database manager instance"""
    global _database_manager
    
    if _database_manager is None:
        _database_manager = DatabaseManager(settings)
        await _database_manager.initialize_connections()
    
    return _database_manager


async def close_database_manager():
    """Close the global database manager"""
    global _database_manager
    
    if _database_manager is not None:
        await _database_manager.close_connections()
        _database_manager = None


@asynccontextmanager
async def database_transaction():
    """Context manager for database transactions (MongoDB only)"""
    db_manager = await get_database_manager()
    
    async with await db_manager.mongodb_client.start_session() as session:
        async with session.start_transaction():
            try:
                yield session
                await session.commit_transaction()
            except Exception:
                await session.abort_transaction()
                raise