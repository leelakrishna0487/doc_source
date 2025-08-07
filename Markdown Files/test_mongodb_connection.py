#!/usr/bin/env python3
"""
Test MongoDB connection
"""
import os
import sys
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

async def test_mongodb_connection():
    """Test MongoDB connection"""
    try:
        # Get MongoDB connection string from environment
        mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        database_name = os.getenv("DATABASE_NAME", "document_sourcing")
        
        print(f"Connecting to MongoDB at: {mongo_url}")
        print(f"Database name: {database_name}")
        
        client = AsyncIOMotorClient(mongo_url)
        database = client[database_name]
        
        # Test connection
        await client.admin.command('ping')
        print("✅ MongoDB connection successful!")
        
        # Test collections
        jobs_collection = database["jobs"]
        executions_collection = database["job_executions"]
        
        # Try to count documents (should work even if collections are empty)
        job_count = await jobs_collection.count_documents({})
        execution_count = await executions_collection.count_documents({})
        
        print(f"✅ Jobs collection accessible - {job_count} documents")
        print(f"✅ Executions collection accessible - {execution_count} documents")
        
        client.close()
        return True
        
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_mongodb_connection())
    sys.exit(0 if success else 1)