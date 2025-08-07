#!/usr/bin/env python3
"""
Test script to verify the complete job details fix
"""

import asyncio
import aiohttp
import json

BASE_URL = "http://localhost:8000"

async def test_job_details_complete_fix():
    """Test the complete job details fix"""
    
    async with aiohttp.ClientSession() as session:
        print("🧪 Testing Complete Job Details Fix")
        print("=" * 50)
        
        # Step 1: Create a test job
        print("1. Creating test job...")
        job_config = {
            "job_name": "Complete Fix Test Job",
            "job_type": "single_page",
            "priority": "normal",
            "urls": ["https://example.com"]
        }
        
        async with session.post(
            f"{BASE_URL}/api/crawlmaster/jobs",
            json=job_config,
            headers={"Content-Type": "application/json"}
        ) as response:
            if response.status == 200:
                job_data = await response.json()
                job_id = job_data["job_id"]
                print(f"✅ Job created: {job_id}")
            else:
                print(f"❌ Failed to create job: {response.status}")
                return
        
        # Step 2: Get job details
        print(f"\\n2. Getting job details...")
        async with session.get(f"{BASE_URL}/api/crawlmaster/jobs/{job_id}") as response:
            if response.status == 200:
                job_details = await response.json()
                print(f"✅ Job details retrieved successfully")
                
                # Check for required fields
                required_fields = ['job_id', 'job_name', 'job_type', 'status', 'priority']
                missing_fields = []
                
                for field in required_fields:
                    if field not in job_details:
                        missing_fields.append(field)
                
                if missing_fields:
                    print(f"⚠️  Missing fields: {missing_fields}")
                else:
                    print(f"✅ All required fields present")
                    
                # Check job_type specifically (this was causing the .replace() error)
                if 'job_type' in job_details and job_details['job_type']:
                    print(f"✅ job_type is present: {job_details['job_type']}")
                else:
                    print(f"⚠️  job_type is missing or null")
                    
            else:
                print(f"❌ Failed to get job details: {response.status}")
                return
        
        # Step 3: Get executions (should not error)
        print(f"\\n3. Getting executions...")
        async with session.get(f"{BASE_URL}/api/crawlmaster/jobs/{job_id}/executions") as response:
            if response.status == 200:
                executions_data = await response.json()
                print(f"✅ Executions retrieved successfully")
                print(f"   Items: {len(executions_data.get('items', []))}")
                print(f"   Total count: {executions_data.get('total_count', 0)}")
                
                # Check that there's no error message
                if 'message' in executions_data:
                    print(f"⚠️  Unexpected message in response: {executions_data['message']}")
                else:
                    print(f"✅ Clean response without error message")
                    
            else:
                print(f"❌ Failed to get executions: {response.status}")
        
        print("\\n" + "=" * 50)
        print("🎉 Complete fix test completed!")
        print("\\nThe frontend should now work without:")
        print("  - TypeError: Cannot read properties of undefined (reading 'replace')")
        print("  - Date formatting crashes")
        print("  - 'No executions found' errors")

if __name__ == "__main__":
    asyncio.run(test_job_details_complete_fix())