#!/usr/bin/env python3
"""
ChromaDB Setup Script for DocIQ™

This script helps set up and configure ChromaDB for the DocIQ™ system.
It creates the necessary directories, initializes collections, and tests the connection.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.models.pydantic.dociq_settings_models import DocIQChromaDBConfig
from app.db.chromadb_client import DocIQChromaDBClient, get_chromadb_client
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def setup_chromadb():
    """Set up ChromaDB for DocIQ™"""
    
    print("🚀 Setting up ChromaDB for DocIQ™...")
    print("=" * 50)
    
    # 1. Create ChromaDB configuration
    print("\n1. Creating ChromaDB configuration...")
    
    # Default configuration for local development
    config = DocIQChromaDBConfig(
        host="localhost",
        port=8000,
        persist_directory="./data/chromadb",
        collection_prefix="dociq",
        max_batch_size=1000
    )
    
    print(f"   Host: {config.host}")
    print(f"   Port: {config.port}")
    print(f"   Persist Directory: {config.persist_directory}")
    print(f"   Collection Prefix: {config.collection_prefix}")
    
    # 2. Create data directory
    print("\n2. Creating data directory...")
    data_dir = Path(config.persist_directory)
    data_dir.mkdir(parents=True, exist_ok=True)
    print(f"   Created directory: {data_dir.absolute()}")
    
    # 3. Initialize ChromaDB client
    print("\n3. Initializing ChromaDB client...")
    try:
        client = DocIQChromaDBClient(config)
        print("   ✅ ChromaDB client initialized successfully")
    except Exception as e:
        print(f"   ❌ Failed to initialize ChromaDB client: {e}")
        return False
    
    # 4. Test connection
    print("\n4. Testing ChromaDB connection...")
    try:
        health = await client.health_check()
        if health["status"] == "healthy":
            print("   ✅ ChromaDB connection is healthy")
            print(f"   Collections count: {health.get('collections_count', 0)}")
        else:
            print(f"   ❌ ChromaDB connection is unhealthy: {health.get('error', 'Unknown error')}")
            return False
    except Exception as e:
        print(f"   ❌ Health check failed: {e}")
        return False
    
    # 5. Create standard collections
    print("\n5. Creating standard financial document collections...")
    try:
        results = await client.create_financial_document_collections()
        for collection_name, success in results.items():
            status = "✅" if success else "❌"
            print(f"   {status} {collection_name}")
        
        if all(results.values()):
            print("   ✅ All collections created successfully")
        else:
            print("   ⚠️  Some collections failed to create")
    except Exception as e:
        print(f"   ❌ Failed to create collections: {e}")
        return False
    
    # 6. List collections
    print("\n6. Listing created collections...")
    try:
        collections = await client.list_collections()
        if collections:
            for col in collections:
                print(f"   📁 {col['short_name']} ({col['count']} documents)")
                print(f"      Type: {col.get('collection_type', 'unknown')}")
                if col.get('created_at'):
                    print(f"      Created: {col['created_at']}")
        else:
            print("   No collections found")
    except Exception as e:
        print(f"   ❌ Failed to list collections: {e}")
    
    # 7. Test basic operations
    print("\n7. Testing basic operations...")
    try:
        # Test adding a sample embedding
        test_collection = "test_collection"
        await client.add_embeddings(
            collection_name=test_collection,
            embeddings=[[0.1, 0.2, 0.3, 0.4, 0.5]],
            documents=["This is a test document for ChromaDB setup"],
            metadatas=[{
                "document_id": "test_doc_1",
                "filing_type": "test",
                "created_at": "2024-01-01"
            }],
            ids=["test_embedding_1"]
        )
        print("   ✅ Successfully added test embedding")
        
        # Test querying
        results = await client.query_embeddings(
            collection_name=test_collection,
            query_embeddings=[[0.1, 0.2, 0.3, 0.4, 0.5]],
            n_results=1
        )
        
        if results and results.get("documents") and len(results["documents"][0]) > 0:
            print("   ✅ Successfully queried embeddings")
            print(f"      Found: {results['documents'][0][0][:50]}...")
        else:
            print("   ⚠️  Query returned no results")
        
        # Clean up test collection
        await client.delete_collection(test_collection)
        print("   ✅ Cleaned up test collection")
        
    except Exception as e:
        print(f"   ❌ Basic operations test failed: {e}")
        return False
    
    # 8. Configuration summary
    print("\n8. Configuration Summary")
    print("=" * 30)
    print(f"ChromaDB Host: {config.host}:{config.port}")
    print(f"Data Directory: {Path(config.persist_directory).absolute()}")
    print(f"Collection Prefix: {config.collection_prefix}")
    print(f"Max Batch Size: {config.max_batch_size}")
    
    # 9. Environment variables
    print("\n9. Environment Variables")
    print("=" * 30)
    print("Add these to your .env file:")
    print(f"CHROMADB_HOST={config.host}")
    print(f"CHROMADB_PORT={config.port}")
    print(f"CHROMADB_PERSIST_DIRECTORY={config.persist_directory}")
    print(f"CHROMADB_COLLECTION_PREFIX={config.collection_prefix}")
    
    # 10. Next steps
    print("\n10. Next Steps")
    print("=" * 15)
    print("1. Update your .env file with the ChromaDB configuration above")
    print("2. Start using DocIQ™ with ChromaDB for document embeddings")
    print("3. Use the DocIQ™ settings page to configure embedding models")
    print("4. Upload financial documents to start building your vector database")
    
    print("\n🎉 ChromaDB setup completed successfully!")
    
    # Close client
    client.close()
    return True


async def test_chromadb_connection():
    """Test ChromaDB connection with current configuration"""
    
    print("🔍 Testing ChromaDB connection...")
    print("=" * 35)
    
    try:
        # Use default configuration
        config = DocIQChromaDBConfig()
        client = DocIQChromaDBClient(config)
        
        # Test health check
        health = await client.health_check()
        print(f"Status: {health['status']}")
        print(f"Collections: {health.get('collections_count', 0)}")
        print(f"Timestamp: {health['timestamp']}")
        
        if health['status'] == 'healthy':
            # List collections
            collections = await client.list_collections()
            if collections:
                print(f"\nFound {len(collections)} collections:")
                for col in collections:
                    print(f"  - {col['short_name']}: {col['count']} documents")
            else:
                print("\nNo collections found")
        
        client.close()
        return health['status'] == 'healthy'
        
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False


async def reset_chromadb():
    """Reset ChromaDB by deleting all collections"""
    
    print("⚠️  Resetting ChromaDB (deleting all collections)...")
    print("=" * 50)
    
    response = input("Are you sure you want to delete all collections? (yes/no): ")
    if response.lower() != 'yes':
        print("Reset cancelled.")
        return
    
    try:
        config = DocIQChromaDBConfig()
        client = DocIQChromaDBClient(config)
        
        # List and delete all collections
        collections = await client.list_collections()
        if collections:
            print(f"Deleting {len(collections)} collections...")
            for col in collections:
                try:
                    await client.delete_collection(col['short_name'])
                    print(f"  ✅ Deleted: {col['short_name']}")
                except Exception as e:
                    print(f"  ❌ Failed to delete {col['short_name']}: {e}")
        else:
            print("No collections to delete")
        
        client.close()
        print("🗑️  ChromaDB reset completed")
        
    except Exception as e:
        print(f"❌ Reset failed: {e}")


def main():
    """Main function to handle command line arguments"""
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "setup":
            asyncio.run(setup_chromadb())
        elif command == "test":
            asyncio.run(test_chromadb_connection())
        elif command == "reset":
            asyncio.run(reset_chromadb())
        else:
            print("Usage: python setup_chromadb.py [setup|test|reset]")
            print("  setup - Set up ChromaDB with default configuration")
            print("  test  - Test ChromaDB connection")
            print("  reset - Reset ChromaDB (delete all collections)")
    else:
        # Default to setup
        asyncio.run(setup_chromadb())


if __name__ == "__main__":
    main()