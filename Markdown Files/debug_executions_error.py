#!/usr/bin/env python3
"""
Debug script to understand the executions error
"""

import asyncio
import aiohttp
import json

BASE_URL = "http://localhost:8000"

async def debug_executions_error():
    """Debug the executions error"""
    
    async with aiohttp.ClientSession() as session:
        print("🔍 Debugging Executions Error")
        print("=" * 50)
        
        # First, create a job
        print("1. Creating a test job...")
        job_config = {
            "job_name": "Debug Executions Job",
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
        
        # Check executions endpoint
        print(f"\\n2. Checking executions for job {job_id}...")
        async with session.get(f"{BASE_URL}/api/crawlmaster/jobs/{job_id}/executions") as response:
            print(f"Status: {response.status}")
            response_text = await response.text()
            print(f"Response: {response_text}")
            
            if response.status == 200:
                try:
                    data = json.loads(response_text)
                    print(f"\\nParsed response:")
                    print(f"  Items: {data.get('items', [])}")
                    print(f"  Total count: {data.get('total_count', 0)}")
                    print(f"  Has more: {data.get('has_more', False)}")
                    
                    if len(data.get('items', [])) == 0:
                        print("\\n✅ Empty executions array is normal for new jobs")
                        print("   This should NOT cause an error in the frontend")
                    else:
                        print(f"\\n✅ Found {len(data['items'])} executions")
                        
                except json.JSONDecodeError as e:
                    print(f"❌ Failed to parse JSON: {e}")
            else:
                print(f"❌ API error: {response.status}")

if __name__ == "__main__":
    asyncio.run(debug_executions_error())