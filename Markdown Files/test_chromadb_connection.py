#!/usr/bin/env python3
"""
ChromaDB Connection Test Script
This script tests the ChromaDB connection configuration and verifies
that the system can connect to and interact with ChromaDB.
"""
import asyncio
import sys
import os
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.db.chromadb_client import get_chromadb_client
from app.models.pydantic.dociq_settings_models import DocIQChromaDBConfig
from app.config.settings import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

async def test_chromadb_connection():
    """Test ChromaDB connection and basic operations"""
    print("🔍 Testing ChromaDB Connection...")
    print(f"Environment: {settings.environment}")
    
    # Create ChromaDB configuration from settings
    chromadb_config = DocIQChromaDBConfig(
        host="localhost",
        port=8000,
        persist_directory=getattr(settings, 'chromadb_path', './data/chromadb'),
        collection_prefix="dociq_test",
        max_batch_size=100
    )
    
    print(f"Connection Type: Local Persistent")
    print(f"Connection Info: {chromadb_config.persist_directory}")
    print(f"Collection Prefix: {chromadb_config.collection_prefix}")
    
    print("-" * 50)
    
    try:
        # Test connection
        print("1. Testing connection...")
        client = await get_chromadb_client(chromadb_config)
        print("   ✅ Connection established successfully!")
        
        # Test health check
        print("2. Testing health check...")
        health = await client.health_check()
        print(f"   ✅ Health status: {health['status']}")
        if health['status'] == 'healthy':
            print(f"   📊 Collections found: {health.get('collections_count', 0)}")
        
        # Test listing collections
        print("3. Testing collection listing...")
        collections = await client.list_collections()
        print(f"   ✅ Found {len(collections)} existing collections")
        
        if collections:
            print("   Existing collections:")
            for collection in collections:
                print(f"     - {collection['name']} ({collection['count']} documents)")
        
        # Test creating a test collection
        print("4. Testing collection creation...")
        test_collection_name = "connection_test"
        
        try:
            # Clean up any existing test collection
            try:
                await client.delete_collection(test_collection_name)
                print(f"   🧹 Cleaned up existing test collection")
            except:
                pass  # Collection doesn't exist, which is fine
            
            # Create test collection
            test_collection = await client.get_or_create_collection(
                collection_name=test_collection_name,
                metadata={"description": "Test collection for connection verification"}
            )
            print(f"   ✅ Created test collection: {test_collection_name}")
            
            # Test adding embeddings
            print("5. Testing document operations...")
            test_embeddings = [[0.1, 0.2, 0.3, 0.4, 0.5]]
            test_documents = ["This is a test document for ChromaDB connection verification."]
            test_metadatas = [{"test": True, "timestamp": "2024-01-01"}]
            test_ids = ["test_doc_1"]
            
            await client.add_embeddings(
                collection_name=test_collection_name,
                embeddings=test_embeddings,
                documents=test_documents,
                metadatas=test_metadatas,
                ids=test_ids
            )
            print("   ✅ Added test document successfully!")
            
            # Test querying
            print("6. Testing query operations...")
            query_embeddings = [[0.1, 0.2, 0.3, 0.4, 0.5]]
            results = await client.query_embeddings(
                collection_name=test_collection_name,
                query_embeddings=query_embeddings,
                n_results=1
            )
            print(f"   ✅ Query returned {len(results['documents'][0])} results")
            
            # Test collection info
            print("7. Testing collection info...")
            info = await client.get_collection_info(test_collection_name)
            print(f"   ✅ Collection info: {info['count']} documents")
            
            # Clean up test collection
            print("8. Cleaning up test data...")
            await client.delete_collection(test_collection_name)
            print("   ✅ Test collection cleaned up successfully!")
            
        except Exception as e:
            print(f"   ❌ Collection operations failed: {str(e)}")
            return False
        
        print("-" * 50)
        print("🎉 All ChromaDB tests passed successfully!")
        print("Your ChromaDB configuration is working correctly.")
        return True
        
    except Exception as e:
        print(f"❌ ChromaDB connection test failed: {str(e)}")
        print("\nTroubleshooting tips:")
        print("1. Check if ChromaDB server is running (for remote connections)")
        print("2. Verify your connection settings in .env file")
        print("3. Check network connectivity and firewall settings")
        print("4. Verify API key and authentication settings")
        print("5. Check file permissions (for local persistent storage)")
        return False

async def display_configuration_help():
    """Display configuration help"""
    print("\n📋 ChromaDB Configuration Help")
    print("=" * 50)
    print("\nFor LOCAL persistent storage:")
    print("  CHROMADB_PATH=./chromadb_data")
    print("\nFor REMOTE ChromaDB server:")
    print("  CHROMADB_HOST=your-server.com")
    print("  CHROMADB_PORT=8000")
    print("  CHROMADB_SSL=true")
    print("  CHROMADB_API_KEY=your-api-key")
    print("  CHROMADB_TENANT=default")
    print("  CHROMADB_DATABASE=default")
    print("\nFor more details, see: docs/chromadb-configuration.md")

def main():
    """Main function"""
    print("ChromaDB Connection Test")
    print("=" * 50)
    
    # Check if help is requested
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        asyncio.run(display_configuration_help())
        return
    
    # Run the connection test
    success = asyncio.run(test_chromadb_connection())
    
    if not success:
        asyncio.run(display_configuration_help())
        sys.exit(1)
    
    print("\n✨ ChromaDB is ready for use with DocIQ™!")

if __name__ == "__main__":
    main()