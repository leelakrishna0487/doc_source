#!/usr/bin/env python3
"""
Debug script to see the actual job response structure
"""

import asyncio
import aiohttp
import json

BASE_URL = "http://localhost:8000"

async def debug_job_response():
    """Debug the actual job response structure"""
    
    async with aiohttp.ClientSession() as session:
        print("🔍 Debugging Job Response Structure")
        print("=" * 50)
        
        # Create a job
        job_config = {
            "job_name": "Debug Response Job",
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
                print(f"Job created: {job_id}")
            else:
                print(f"Failed to create job: {response.status}")
                return
        
        # Get job details and print full response
        async with session.get(f"{BASE_URL}/api/crawlmaster/jobs/{job_id}") as response:
            response_text = await response.text()
            print(f"\\nRaw response:")
            print(response_text)
            
            try:
                job_details = json.loads(response_text)
                print(f"\\nParsed response structure:")
                print(json.dumps(job_details, indent=2))
            except json.JSONDecodeError as e:
                print(f"Failed to parse JSON: {e}")

if __name__ == "__main__":
    asyncio.run(debug_job_response())