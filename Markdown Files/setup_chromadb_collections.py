#!/usr/bin/env python3
"""
ChromaDB Collections Setup Script
This script sets up the standard financial document collections for DocIQ™.
"""
import asyncio
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.db.chromadb_client import get_chromadb_client
from app.models.pydantic.dociq_settings_models import DocIQChromaDBConfig
from app.config.settings import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

async def setup_chromadb_collections():
    """Set up standard ChromaDB collections for DocIQ™"""
    print("🚀 Setting up ChromaDB Collections for DocIQ™...")
    print("=" * 60)
    
    # Create ChromaDB configuration
    chromadb_config = DocIQChromaDBConfig(
        host="localhost",
        port=8000,
        persist_directory=getattr(settings, 'chromadb_path', './data/chromadb'),
        collection_prefix="dociq",
        max_batch_size=1000
    )
    
    print(f"📍 ChromaDB Location: {chromadb_config.persist_directory}")
    print(f"🏷️  Collection Prefix: {chromadb_config.collection_prefix}")
    print("-" * 60)
    
    try:
        # Get ChromaDB client
        print("1. Connecting to ChromaDB...")
        client = await get_chromadb_client(chromadb_config)
        print("   ✅ Connected successfully!")
        
        # Check health
        health = await client.health_check()
        print(f"   📊 Health Status: {health['status']}")
        
        # Create standard financial document collections
        print("\n2. Creating standard financial document collections...")
        results = await client.create_financial_document_collections()
        
        print("   Collection Creation Results:")
        for collection_name, success in results.items():
            status = "✅" if success else "❌"
            print(f"   {status} {collection_name}")
        
        # List all collections
        print("\n3. Listing all collections...")
        collections = await client.list_collections()
        
        if collections:
            print(f"   📚 Found {len(collections)} collections:")
            for collection in collections:
                print(f"   📖 {collection['short_name']}")
                print(f"      - Full name: {collection['name']}")
                print(f"      - Documents: {collection['count']}")
                print(f"      - Type: {collection.get('collection_type', 'unknown')}")
                if collection.get('created_at'):
                    print(f"      - Created: {collection['created_at']}")
                print()
        else:
            print("   📭 No collections found")
        
        # Test a sample operation
        print("4. Testing sample operations...")
        
        # Add a sample document to the main financial documents collection
        sample_embeddings = [[0.1, 0.2, 0.3, 0.4, 0.5] * 300]  # 1500 dimensions
        sample_documents = ["Sample financial document for testing DocIQ™ system."]
        sample_metadatas = [{
            "document_type": "financial_statement",
            "company": "Test Company",
            "filing_type": "10-K",
            "filing_date": "2024-01-01",
            "test_document": True
        }]
        sample_ids = ["sample_doc_1"]
        
        await client.add_embeddings(
            collection_name="financial_documents",
            embeddings=sample_embeddings,
            documents=sample_documents,
            metadatas=sample_metadatas,
            ids=sample_ids
        )
        print("   ✅ Added sample document to financial_documents collection")
        
        # Query the sample document
        query_results = await client.query_embeddings(
            collection_name="financial_documents",
            query_embeddings=sample_embeddings,
            n_results=1
        )
        print(f"   ✅ Query test successful - found {len(query_results['documents'][0])} results")
        
        # Get collection statistics
        stats = await client.get_collection_statistics("financial_documents")
        print(f"   📊 Collection statistics:")
        print(f"      - Total documents: {stats['total_documents']}")
        print(f"      - Document types: {stats['document_types']}")
        
        # Clean up test document
        await client.delete_embeddings("financial_documents", sample_ids)
        print("   🧹 Cleaned up test document")
        
        print("\n" + "=" * 60)
        print("🎉 ChromaDB setup completed successfully!")
        print("\n📋 Summary:")
        print(f"   • ChromaDB is running at: {chromadb_config.persist_directory}")
        print(f"   • Created {len([r for r in results.values() if r])} collections")
        print(f"   • All basic operations tested successfully")
        print("\n🚀 DocIQ™ is ready to process financial documents!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Setup failed: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Ensure ChromaDB dependencies are installed")
        print("2. Check file permissions for the data directory")
        print("3. Verify the .env configuration")
        return False

def main():
    """Main function"""
    print("DocIQ™ ChromaDB Setup")
    print("=" * 60)
    
    success = asyncio.run(setup_chromadb_collections())
    
    if not success:
        sys.exit(1)
    
    print("\n✨ Setup complete! You can now use DocIQ™ for financial document processing.")

if __name__ == "__main__":
    main()