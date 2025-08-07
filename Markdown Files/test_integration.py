#!/usr/bin/env python3
"""
Integration test script to verify backend API and database connectivity
"""
import os
import sys
import requests
import json
from datetime import datetime

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def test_api_endpoints():
    """Test API endpoints"""
    base_url = "http://localhost:8000"
    tests = [
        {
            "name": "Health Check",
            "method": "GET",
            "url": f"{base_url}/health",
            "expected_status": 200
        },
        {
            "name": "Get Jobs",
            "method": "GET", 
            "url": f"{base_url}/api/crawlmaster/jobs",
            "expected_status": 200
        },
        {
            "name": "Create Job",
            "method": "POST",
            "url": f"{base_url}/api/crawlmaster/jobs",
            "data": {
                "job_name": "Test Integration Job",
                "description": "Integration test job",
                "urls": ["https://example.com"],
                "job_type": "single_page",
                "priority": "normal"
            },
            "expected_status": 201
        }
    ]

    results = []
    for test in tests:
        try:
            print(f"🧪 Testing: {test['name']}")
            if test["method"] == "GET":
                response = requests.get(test["url"], timeout=10)
            elif test["method"] == "POST":
                response = requests.post(
                    test["url"], 
                    json=test.get("data"),
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )

            success = response.status_code == test["expected_status"]
            if success:
                print(f"✅ {test['name']}: PASSED (Status: {response.status_code})")
                if response.headers.get('content-type', '').startswith('application/json'):
                    try:
                        data = response.json()
                        print(f"   Response: {json.dumps(data, indent=2)[:200]}...")
                    except:
                        print(f"   Response: {response.text[:200]}...")
            else:
                print(f"❌ {test['name']}: FAILED (Expected: {test['expected_status']}, Got: {response.status_code})")
                print(f"   Response: {response.text[:200]}...")

            results.append({
                "test": test["name"],
                "success": success,
                "status_code": response.status_code,
                "expected_status": test["expected_status"]
            })

        except requests.exceptions.ConnectionError:
            print(f"❌ {test['name']}: CONNECTION FAILED - Is the backend server running?")
            results.append({
                "test": test["name"],
                "success": False,
                "error": "Connection failed"
            })
        except Exception as e:
            print(f"❌ {test['name']}: ERROR - {e}")
            results.append({
                "test": test["name"],
                "success": False,
                "error": str(e)
            })

    return results

def test_dociq_endpoints():
    """Test DocIQ specific endpoints"""
    base_url = "http://localhost:8000"
    dociq_tests = [
        {
            "name": "DocIQ Settings",
            "method": "GET",
            "url": f"{base_url}/api/dociq/settings",
            "expected_status": 200
        },
        {
            "name": "ChromaDB Status",
            "method": "GET",
            "url": f"{base_url}/api/dociq/chromadb/status",
            "expected_status": 200
        }
    ]

    print("\n🔬 Testing DocIQ Endpoints:")
    results = []
    for test in dociq_tests:
        try:
            print(f"🧪 Testing: {test['name']}")
            response = requests.get(test["url"], timeout=10)
            success = response.status_code == test["expected_status"]
            if success:
                print(f"✅ {test['name']}: PASSED (Status: {response.status_code})")
            else:
                print(f"❌ {test['name']}: FAILED (Expected: {test['expected_status']}, Got: {response.status_code})")
                print(f"   Response: {response.text[:200]}...")

            results.append({
                "test": test["name"],
                "success": success,
                "status_code": response.status_code
            })

        except Exception as e:
            print(f"❌ {test['name']}: ERROR - {e}")
            results.append({
                "test": test["name"],
                "success": False,
                "error": str(e)
            })

    return results

def main():
    """Run integration tests"""
    print("🚀 Starting Integration Tests")
    print("=" * 50)

    # Test database connection first
    print("📊 Testing Database Connection:")
    try:
        import asyncio
        from test_mongodb_connection import test_mongodb_connection
        if not asyncio.run(test_mongodb_connection()):
            print("❌ Database connection failed. Please check MongoDB setup.")
            return False
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

    print("\n🌐 Testing API Endpoints:")
    api_results = test_api_endpoints()

    print("\n🔬 Testing DocIQ Integration:")
    dociq_results = test_dociq_endpoints()

    # Summary
    print("\n📋 Test Summary:")
    print("=" * 50)
    all_results = api_results + dociq_results
    passed = sum(1 for r in all_results if r.get("success", False))
    total = len(all_results)

    print(f"✅ Passed: {passed}/{total}")
    print(f"❌ Failed: {total - passed}/{total}")

    if passed == total:
        print("\n🎉 All tests passed! Integration is working correctly.")
        return True
    else:
        print("\n⚠️  Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    success = main()
    sys.exit(0 if success else 1)