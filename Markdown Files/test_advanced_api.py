#!/usr/bin/env python3
"""
Advanced API integration test to verify more complex functionality
"""
import os
import sys
import requests
import json
from datetime import datetime

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def test_job_lifecycle():
    """Test complete job lifecycle"""
    base_url = "http://localhost:8000"
    
    print("🔄 Testing Job Lifecycle:")
    
    # 1. Create a job
    print("1. Creating job...")
    create_response = requests.post(
        f"{base_url}/api/crawlmaster/jobs",
        json={
            "job_name": "Lifecycle Test Job",
            "description": "Testing complete job lifecycle",
            "urls": ["https://example.com"],
            "job_type": "single_page",
            "priority": "normal"
        }
    )
    
    if create_response.status_code != 201:
        print(f"❌ Job creation failed: {create_response.status_code}")
        return False
    
    job_data = create_response.json()
    job_id = job_data["job_id"]
    print(f"✅ Job created: {job_id}")
    
    # 2. Get the job
    print("2. Retrieving job...")
    get_response = requests.get(f"{base_url}/api/crawlmaster/jobs/{job_id}")
    if get_response.status_code != 200:
        print(f"❌ Job retrieval failed: {get_response.status_code}")
        return False
    print("✅ Job retrieved successfully")
    
    # 3. Update the job
    print("3. Updating job...")
    update_response = requests.put(
        f"{base_url}/api/crawlmaster/jobs/{job_id}",
        json={
            "description": "Updated description for lifecycle test"
        }
    )
    if update_response.status_code != 200:
        print(f"❌ Job update failed: {update_response.status_code}")
        return False
    print("✅ Job updated successfully")
    
    # 4. Try to run the job
    print("4. Starting job execution...")
    run_response = requests.post(f"{base_url}/api/crawlmaster/jobs/{job_id}/execute")
    if run_response.status_code not in [200, 201]:
        print(f"❌ Job execution failed: {run_response.status_code}")
        print(f"Response: {run_response.text}")
        return False
    print("✅ Job execution started")
    
    # 5. Get job executions
    print("5. Getting job executions...")
    executions_response = requests.get(f"{base_url}/api/crawlmaster/jobs/{job_id}/executions")
    if executions_response.status_code != 200:
        print(f"❌ Get executions failed: {executions_response.status_code}")
        return False
    print("✅ Job executions retrieved")
    
    # 6. Delete the job
    print("6. Deleting job...")
    delete_response = requests.delete(f"{base_url}/api/crawlmaster/jobs/{job_id}")
    if delete_response.status_code != 200:
        print(f"❌ Job deletion failed: {delete_response.status_code}")
        return False
    print("✅ Job deleted successfully")
    
    return True

def test_dociq_document_upload():
    """Test DocIQ document upload functionality"""
    base_url = "http://localhost:8000"
    
    print("\n📄 Testing DocIQ Document Upload:")
    
    # Create a simple test file
    test_content = "This is a test financial document with some sample data."
    
    try:
        # Test document upload endpoint (correct path according to workflow API)
        files = {'file': ('test_document.txt', test_content, 'text/plain')}
        data = {'document_type': 'financial'}
        
        upload_response = requests.post(
            f"{base_url}/api/dociq/workflow/documents/upload",
            files=files,
            data=data
        )
        
        if upload_response.status_code in [200, 201]:
            print("✅ Document upload endpoint is accessible")
            return True
        else:
            print(f"⚠️  Document upload endpoint returned: {upload_response.status_code}")
            print(f"Response: {upload_response.text[:200]}...")
            return False
            
    except Exception as e:
        print(f"⚠️  Document upload test failed: {e}")
        return False

def test_dociq_qa_interface():
    """Test DocIQ Q&A interface"""
    base_url = "http://localhost:8000"
    
    print("\n❓ Testing DocIQ Q&A Interface:")
    
    try:
        # Test Q&A endpoint
        qa_response = requests.post(
            f"{base_url}/api/dociq/qa/ask",
            json={
                "question": "What is the revenue for this quarter?",
                "context": "Test question for API testing"
            }
        )
        
        if qa_response.status_code in [200, 201]:
            print("✅ Q&A endpoint is accessible")
            return True
        else:
            print(f"⚠️  Q&A endpoint returned: {qa_response.status_code}")
            print(f"Response: {qa_response.text[:200]}...")
            return False
            
    except Exception as e:
        print(f"⚠️  Q&A test failed: {e}")
        return False

def test_api_error_handling():
    """Test API error handling"""
    base_url = "http://localhost:8000"
    
    print("\n🚨 Testing API Error Handling:")
    
    tests = [
        {
            "name": "Invalid Job ID",
            "url": f"{base_url}/api/crawlmaster/jobs/invalid-job-id",
            "method": "GET",
            "expected_status": 404
        },
        {
            "name": "Invalid Job Creation",
            "url": f"{base_url}/api/crawlmaster/jobs",
            "method": "POST",
            "data": {"invalid": "data"},
            "expected_status": 422
        },
        {
            "name": "Non-existent Endpoint",
            "url": f"{base_url}/api/nonexistent",
            "method": "GET",
            "expected_status": 404
        }
    ]
    
    passed = 0
    for test in tests:
        try:
            if test["method"] == "GET":
                response = requests.get(test["url"])
            elif test["method"] == "POST":
                response = requests.post(test["url"], json=test.get("data", {}))
            
            if response.status_code == test["expected_status"]:
                print(f"✅ {test['name']}: Correct error handling")
                passed += 1
            else:
                print(f"❌ {test['name']}: Expected {test['expected_status']}, got {response.status_code}")
        except Exception as e:
            print(f"❌ {test['name']}: Exception - {e}")
    
    return passed == len(tests)

def main():
    """Run advanced API tests"""
    print("🚀 Starting Advanced API Tests")
    print("=" * 50)
    
    results = []
    
    # Test job lifecycle
    results.append(("Job Lifecycle", test_job_lifecycle()))
    
    # Test DocIQ document upload
    results.append(("DocIQ Document Upload", test_dociq_document_upload()))
    
    # Test DocIQ Q&A interface
    results.append(("DocIQ Q&A Interface", test_dociq_qa_interface()))
    
    # Test error handling
    results.append(("API Error Handling", test_api_error_handling()))
    
    # Summary
    print("\n📋 Advanced Test Summary:")
    print("=" * 50)
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    print(f"\n✅ Passed: {passed}/{total}")
    print(f"❌ Failed: {total - passed}/{total}")
    
    if passed == total:
        print("\n🎉 All advanced tests passed!")
        return True
    else:
        print(f"\n⚠️  {total - passed} advanced tests failed.")
        return False

if __name__ == "__main__":
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    success = main()
    sys.exit(0 if success else 1)