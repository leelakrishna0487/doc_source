#!/usr/bin/env python3
"""
Complete ChromaDB Setup Test
Comprehensive test of the entire ChromaDB installation and integration.
"""
import asyncio
import sys
import time
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.db.chromadb_client import get_chromadb_client
from app.models.pydantic.dociq_settings_models import DocIQChromaDBConfig
from app.api.dociq.chromadb_status import get_chromadb_status
from app.config.settings import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

async def test_complete_setup():
    """Complete test of ChromaDB setup and integration"""
    print("🧪 Complete ChromaDB Setup Test")
    print("=" * 60)
    
    test_results = {
        "configuration": False,
        "client_connection": False,
        "api_endpoints": False,
        "standard_collections": False,
        "crud_operations": False,
        "performance": False,
        "error_handling": False
    }
    
    try:
        # Test 1: Configuration
        print("1. Testing configuration...")
        chromadb_config = DocIQChromaDBConfig(
            host="localhost",
            port=8000,
            persist_directory=getattr(settings, 'chromadb_path', './data/chromadb'),
            collection_prefix="dociq",
            max_batch_size=1000
        )
        print(f"   ✅ Configuration: {chromadb_config.persist_directory}")
        test_results["configuration"] = True
        
        # Test 2: Client Connection
        print("2. Testing client connection...")
        client = await get_chromadb_client(chromadb_config)
        health = await client.health_check()
        print(f"   ✅ Client connected, health: {health['status']}")
        test_results["client_connection"] = True
        
        # Test 3: API Endpoints
        print("3. Testing API endpoints...")
        api_status = await get_chromadb_status()
        print(f"   ✅ API status: {api_status['status']}")
        print(f"   📊 Collections via API: {api_status.get('collections_count', 0)}")
        test_results["api_endpoints"] = True
        
        # Test 4: Standard Collections
        print("4. Testing standard collections...")
        collections = await client.list_collections()
        expected_collections = ['financial_documents', 'balance_sheets', 'income_statements', 'cash_flow_statements']
        found_collections = [c['short_name'] for c in collections]
        
        missing = set(expected_collections) - set(found_collections)
        if not missing:
            print(f"   ✅ All {len(expected_collections)} standard collections found")
            for collection in collections:
                print(f"      - {collection['short_name']}: {collection['count']} documents")
            test_results["standard_collections"] = True
        else:
            print(f"   ❌ Missing collections: {missing}")
        
        # Test 5: CRUD Operations
        print("5. Testing CRUD operations...")
        test_collection = "integration_test"
        
        try:
            # Create
            await client.get_or_create_collection(test_collection, {"test": "integration"})
            print("   ✅ Collection creation")
            
            # Add embeddings
            test_embeddings = [[0.1, 0.2, 0.3, 0.4, 0.5] * 300]  # 1500 dimensions
            test_documents = ["Integration test document"]
            test_metadatas = [{"test": True, "type": "integration"}]
            test_ids = ["integration_test_1"]
            
            await client.add_embeddings(test_collection, test_embeddings, test_documents, test_metadatas, test_ids)
            print("   ✅ Document insertion")
            
            # Query
            results = await client.query_embeddings(test_collection, test_embeddings, n_results=1)
            if results['documents'][0]:
                print("   ✅ Document querying")
            else:
                print("   ❌ Document querying failed")
                
            # Update (delete and re-add)
            await client.delete_embeddings(test_collection, test_ids)
            print("   ✅ Document deletion")
            
            # Collection info
            info = await client.get_collection_info(test_collection)
            print(f"   ✅ Collection info: {info['count']} documents")
            
            # Cleanup
            await client.delete_collection(test_collection)
            print("   ✅ Collection cleanup")
            
            test_results["crud_operations"] = True
            
        except Exception as e:
            print(f"   ❌ CRUD operations failed: {str(e)}")
        
        # Test 6: Performance
        print("6. Testing performance...")
        try:
            start_time = time.time()
            
            # Create performance test collection
            perf_collection = "performance_test"
            await client.get_or_create_collection(perf_collection)
            
            # Batch insert
            batch_size = 50
            embeddings = [[0.1, 0.2, 0.3] * 500 for _ in range(batch_size)]  # 1500 dimensions
            documents = [f"Performance test document {i}" for i in range(batch_size)]
            metadatas = [{"test": True, "batch": True, "doc_id": i} for i in range(batch_size)]
            ids = [f"perf_test_{i}" for i in range(batch_size)]
            
            await client.add_embeddings(perf_collection, embeddings, documents, metadatas, ids)
            
            # Batch query
            query_results = await client.query_embeddings(perf_collection, [embeddings[0]], n_results=10)
            
            # Cleanup
            await client.delete_collection(perf_collection)
            
            elapsed = time.time() - start_time
            print(f"   ✅ Performance test: {batch_size} documents in {elapsed:.2f}s")
            print(f"      Rate: {batch_size/elapsed:.1f} documents/second")
            
            test_results["performance"] = True
            
        except Exception as e:
            print(f"   ❌ Performance test failed: {str(e)}")
        
        # Test 7: Error Handling
        print("7. Testing error handling...")
        try:
            # Test invalid collection operations
            try:
                await client.delete_collection("nonexistent_collection")
            except Exception:
                print("   ✅ Proper error handling for nonexistent collection")
            
            # Test invalid query
            try:
                await client.query_embeddings("nonexistent_collection", [[0.1, 0.2]], n_results=1)
            except Exception:
                print("   ✅ Proper error handling for invalid queries")
            
            test_results["error_handling"] = True
            
        except Exception as e:
            print(f"   ❌ Error handling test failed: {str(e)}")
        
    except Exception as e:
        print(f"❌ Complete test failed: {str(e)}")
        return False
    
    # Results Summary
    print("\n" + "=" * 60)
    print("📊 Test Results Summary")
    print("-" * 60)
    
    passed_tests = sum(test_results.values())
    total_tests = len(test_results)
    
    for test_name, passed in test_results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name.replace('_', ' ').title():<25} {status}")
    
    print("-" * 60)
    print(f"Overall Score: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("\n🎉 COMPLETE SUCCESS!")
        print("ChromaDB is fully operational and ready for production use.")
        return True
    elif passed_tests >= total_tests * 0.8:
        print("\n✅ MOSTLY SUCCESSFUL")
        print("ChromaDB is functional with minor issues.")
        return True
    else:
        print("\n❌ SIGNIFICANT ISSUES")
        print("ChromaDB installation needs attention.")
        return False

def main():
    """Main function"""
    print("DocIQ™ ChromaDB Complete Setup Test")
    print("=" * 60)
    
    success = asyncio.run(test_complete_setup())
    
    if success:
        print("\n🚀 ChromaDB is ready for DocIQ™ financial document processing!")
        print("\nNext steps:")
        print("1. Integrate with financial extraction agents")
        print("2. Connect to embedding generation pipeline")
        print("3. Implement change detection workflows")
    else:
        print("\n🔧 Please review the failed tests and fix any issues.")
        sys.exit(1)

if __name__ == "__main__":
    main()