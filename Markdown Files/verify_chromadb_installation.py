#!/usr/bin/env python3
"""
ChromaDB Installation Verification Script
Quick verification that ChromaDB is properly installed and configured.
"""
import asyncio
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.db.chromadb_client import get_chromadb_client
from app.models.pydantic.dociq_settings_models import DocIQChromaDBConfig
from app.config.settings import settings

async def verify_installation():
    """Verify ChromaDB installation and configuration"""
    print("🔍 ChromaDB Installation Verification")
    print("=" * 50)
    
    checks_passed = 0
    total_checks = 6
    
    try:
        # Check 1: Configuration
        print("1. Checking configuration...")
        chromadb_config = DocIQChromaDBConfig(
            host="localhost",
            port=8000,
            persist_directory=getattr(settings, 'chromadb_path', './data/chromadb'),
            collection_prefix="dociq",
            max_batch_size=1000
        )
        print(f"   ✅ Configuration loaded: {chromadb_config.persist_directory}")
        checks_passed += 1
        
        # Check 2: Client connection
        print("2. Testing client connection...")
        client = await get_chromadb_client(chromadb_config)
        print("   ✅ Client connected successfully")
        checks_passed += 1
        
        # Check 3: Health check
        print("3. Performing health check...")
        health = await client.health_check()
        if health['status'] == 'healthy':
            print(f"   ✅ Health check passed ({health.get('collections_count', 0)} collections)")
            checks_passed += 1
        else:
            print(f"   ❌ Health check failed: {health.get('error', 'Unknown error')}")
        
        # Check 4: Collections exist
        print("4. Checking standard collections...")
        collections = await client.list_collections()
        expected_collections = ['financial_documents', 'balance_sheets', 'income_statements', 'cash_flow_statements']
        found_collections = [c['short_name'] for c in collections]
        
        missing_collections = set(expected_collections) - set(found_collections)
        if not missing_collections:
            print(f"   ✅ All {len(expected_collections)} standard collections found")
            checks_passed += 1
        else:
            print(f"   ❌ Missing collections: {missing_collections}")
        
        # Check 5: Basic operations
        print("5. Testing basic operations...")
        try:
            # Test collection creation
            test_collection = await client.get_or_create_collection("verification_test")
            
            # Test embedding operations
            await client.add_embeddings(
                "verification_test",
                [[0.1, 0.2, 0.3]],
                ["test document"],
                [{"test": True}],
                ["test_id"]
            )
            
            # Test query
            results = await client.query_embeddings(
                "verification_test",
                [[0.1, 0.2, 0.3]],
                n_results=1
            )
            
            # Cleanup
            await client.delete_collection("verification_test")
            
            print("   ✅ Basic operations working")
            checks_passed += 1
        except Exception as e:
            print(f"   ❌ Basic operations failed: {str(e)}")
        
        # Check 6: Performance test
        print("6. Running performance test...")
        try:
            import time
            start_time = time.time()
            
            # Create a small batch of embeddings
            embeddings = [[0.1, 0.2, 0.3] * 100 for _ in range(10)]  # 10 embeddings of 300 dimensions
            documents = [f"Performance test document {i}" for i in range(10)]
            metadatas = [{"test": True, "doc_id": i} for i in range(10)]
            ids = [f"perf_test_{i}" for i in range(10)]
            
            await client.add_embeddings("financial_documents", embeddings, documents, metadatas, ids)
            
            # Query them back
            query_results = await client.query_embeddings(
                "financial_documents",
                [embeddings[0]],
                n_results=5
            )
            
            # Cleanup
            await client.delete_embeddings("financial_documents", ids)
            
            elapsed = time.time() - start_time
            print(f"   ✅ Performance test passed ({elapsed:.2f}s for 10 documents)")
            checks_passed += 1
        except Exception as e:
            print(f"   ❌ Performance test failed: {str(e)}")
        
    except Exception as e:
        print(f"❌ Verification failed: {str(e)}")
        return False
    
    print("\n" + "=" * 50)
    print(f"📊 Verification Results: {checks_passed}/{total_checks} checks passed")
    
    if checks_passed == total_checks:
        print("🎉 ChromaDB installation is fully functional!")
        print("\n✅ Ready for production use")
        return True
    elif checks_passed >= 4:
        print("⚠️  ChromaDB installation is mostly functional")
        print("   Some advanced features may not work properly")
        return True
    else:
        print("❌ ChromaDB installation has significant issues")
        print("   Please review the failed checks above")
        return False

def main():
    """Main function"""
    success = asyncio.run(verify_installation())
    
    if not success:
        print("\n🔧 Troubleshooting suggestions:")
        print("1. Run: python test_chromadb_connection.py")
        print("2. Run: python setup_chromadb_collections.py")
        print("3. Check the .env file for correct CHROMADB_PATH")
        print("4. Ensure the data/chromadb directory has write permissions")
        sys.exit(1)
    
    print("\n🚀 ChromaDB is ready for DocIQ™!")

if __name__ == "__main__":
    main()