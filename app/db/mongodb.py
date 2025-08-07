# MongoDB client and operations
from typing import Optional, Dict, Any, List
import motor.motor_asyncio
from motor.motor_asyncio import AsyncIOMotorCollection
import logging
from datetime import datetime
from bson import ObjectId

from app.config.settings import settings

logger = logging.getLogger(__name__)

class MongoDBClient:
    """MongoDB client for database operations"""
    
    def __init__(self):
        self.client: Optional[motor.motor_asyncio.AsyncIOMotorClient] = None
        self.database = None
        self._connected = False
    
    async def connect(self) -> bool:
        """Connect to MongoDB"""
        try:
            if settings.mongodb_url:
                self.client = motor.motor_asyncio.AsyncIOMotorClient(settings.mongodb_url)
                self.database = self.client[settings.mongodb_database]
                
                # Test the connection
                await self.client.admin.command('ping')
                self._connected = True
                logger.info(f"Connected to MongoDB database: {settings.mongodb_database}")
                return True
            else:
                logger.warning("MongoDB URL not configured")
                return False
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            self._connected = False
            return False
    
    async def disconnect(self):
        """Disconnect from MongoDB"""
        if self.client:
            self.client.close()
            self._connected = False
            logger.info("Disconnected from MongoDB")
    
    def is_connected(self) -> bool:
        """Check if connected to MongoDB"""
        return self._connected


# Global MongoDB client instance
_mongodb_client: Optional[MongoDBClient] = None


async def get_database():
    """Get or create MongoDB database connection"""
    global _mongodb_client
    
    if _mongodb_client is None:
        _mongodb_client = MongoDBClient()
        await _mongodb_client.connect()
    
    return _mongodb_client.database if _mongodb_client.is_connected() else None
    
    def get_collection(self, collection_name: str) -> AsyncIOMotorCollection:
        """Get a MongoDB collection"""
        if not self.database:
            raise RuntimeError("Database not connected")
        return self.database[collection_name]
    
    async def insert_document(self, collection_name: str, document: Dict[str, Any]) -> str:
        """Insert a document into a collection"""
        collection = self.get_collection(collection_name)
        document['created_at'] = datetime.utcnow()
        result = await collection.insert_one(document)
        return str(result.inserted_id)
    
    async def find_document(self, collection_name: str, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Find a single document in a collection"""
        collection = self.get_collection(collection_name)
        document = await collection.find_one(query)
        if document:
            document['_id'] = str(document['_id'])
        return document
    
    async def find_documents(self, collection_name: str, query: Dict[str, Any], limit: int = 100) -> List[Dict[str, Any]]:
        """Find multiple documents in a collection"""
        collection = self.get_collection(collection_name)
        cursor = collection.find(query).limit(limit)
        documents = []
        async for document in cursor:
            document['_id'] = str(document['_id'])
            documents.append(document)
        return documents
    
    async def update_document(self, collection_name: str, query: Dict[str, Any], update: Dict[str, Any]) -> bool:
        """Update a document in a collection"""
        collection = self.get_collection(collection_name)
        update['updated_at'] = datetime.utcnow()
        result = await collection.update_one(query, {'$set': update})
        return result.modified_count > 0
    
    async def delete_document(self, collection_name: str, query: Dict[str, Any]) -> bool:
        """Delete a document from a collection"""
        collection = self.get_collection(collection_name)
        result = await collection.delete_one(query)
        return result.deleted_count > 0
    
    async def create_index(self, collection_name: str, index_spec: List[tuple], unique: bool = False):
        """Create an index on a collection"""
        collection = self.get_collection(collection_name)
        await collection.create_index(index_spec, unique=unique)
        logger.info(f"Created index on {collection_name}: {index_spec}")

# Global MongoDB client instance
mongodb_client = MongoDBClient()