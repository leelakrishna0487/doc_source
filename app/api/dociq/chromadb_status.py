"""
DocIQ™ ChromaDB Status API
Provides endpoints for checking ChromaDB connection status and health.
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import logging

from app.db.chromadb_client import get_chromadb_client
from app.models.pydantic.dociq_settings_models import DocIQChromaDBConfig
from app.config.settings import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/dociq/chromadb", tags=["DocIQ ChromaDB"])

async def get_chromadb_status() -> Dict[str, Any]:
    """
    Get ChromaDB connection status and configuration information
    Returns:
        Dictionary with connection status and configuration details
    """
    try:
        # Create ChromaDB configuration
        chromadb_config = DocIQChromaDBConfig(
            host="localhost",
            port=8000,
            persist_directory=getattr(settings, 'chromadb_path', './data/chromadb'),
            collection_prefix="dociq",
            max_batch_size=1000
        )
        
        client = await get_chromadb_client(chromadb_config)
        
        # Get connection info
        connection_info = {
            "is_connected": True,
            "connection_info": chromadb_config.persist_directory,
            "client_type": "DocIQChromaDBClient",
            "environment": settings.environment,
            "configuration": {
                "host": chromadb_config.host,
                "port": chromadb_config.port,
                "persist_directory": chromadb_config.persist_directory,
                "collection_prefix": chromadb_config.collection_prefix,
                "max_batch_size": chromadb_config.max_batch_size
            }
        }
        
        # Test basic operations
        try:
            collections = await client.list_collections()
            connection_info["collections_count"] = len(collections)
            connection_info["status"] = "healthy"
        except Exception as e:
            connection_info["status"] = "connected_but_error"
            connection_info["error"] = str(e)
        
        return connection_info
        
    except Exception as e:
        logger.error(f"ChromaDB status check failed: {str(e)}")
        return {
            "is_connected": False,
            "status": "error",
            "error": str(e),
            "connection_info": None
        }

@router.get("/status")
async def chromadb_status_endpoint() -> Dict[str, Any]:
    """
    Get ChromaDB connection status and configuration information
    """
    return await get_chromadb_status()

@router.get("/health")
async def chromadb_health_check() -> Dict[str, str]:
    """
    Simple health check endpoint for ChromaDB
    Returns:
        Health status
    """
    try:
        # Create ChromaDB configuration
        chromadb_config = DocIQChromaDBConfig(
            host="localhost",
            port=8000,
            persist_directory=getattr(settings, 'chromadb_path', './data/chromadb'),
            collection_prefix="dociq",
            max_batch_size=1000
        )
        
        client = await get_chromadb_client(chromadb_config)
        
        # Test basic operation
        collections = await client.list_collections()
        return {
            "status": "healthy",
            "message": f"ChromaDB is operational with {len(collections)} collections"
        }
    except Exception as e:
        logger.error(f"ChromaDB health check failed: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail=f"ChromaDB is not healthy: {str(e)}"
        )

@router.get("/collections")
async def list_chromadb_collections() -> Dict[str, Any]:
    """
    List all ChromaDB collections
    Returns:
        List of collections with metadata
    """
    try:
        # Create ChromaDB configuration
        chromadb_config = DocIQChromaDBConfig(
            host="localhost",
            port=8000,
            persist_directory=getattr(settings, 'chromadb_path', './data/chromadb'),
            collection_prefix="dociq",
            max_batch_size=1000
        )
        
        client = await get_chromadb_client(chromadb_config)
        collections = await client.list_collections()
        
        return {
            "collections": collections,
            "total_count": len(collections)
        }
    except Exception as e:
        logger.error(f"Failed to list ChromaDB collections: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list collections: {str(e)}"
        )