#!/usr/bin/env python3
"""
Debug script to investigate 422 error when creating jobs
"""

import asyncio
import aiohttp
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

async def debug_job_creation():
    """Debug the job creation 422 error"""
    
    async with aiohttp.ClientSession() as session:
        print("🔍 Debugging 422 Job Creation Error")
        print("=" * 50)
        
        # Test 1: Simple minimal job
        print("1. Testing minimal job creation...")
        minimal_job = {
            "job_name": "Test Job",
            "job_type": "crawl_job"
        }
        
        async with session.post(
            f"{BASE_URL}/api/crawlmaster/jobs",
            json=minimal_job,
            headers={"Content-Type": "application/json"}
        ) as response:
            print(f"Status: {response.status}")
            response_text = await response.text()
            print(f"Response: {response_text}")
            
        print("\n" + "-" * 30)
        
        # Test 2: Check what the frontend is actually sending
        print("2. Testing typical frontend payload...")
        frontend_job = {
            "job_name": "Frontend Test Job",
            "job_type": "crawl_job",
            "priority": "normal",
            "config": {
                "urls": ["https://example.com"],
                "max_pages": 10,
                "respect_robots_txt": True,
                "delay_between_requests": 1.0,
                "timeout": 30
            }
        }
        
        async with session.post(
            f"{BASE_URL}/api/crawlmaster/jobs",
            json=frontend_job,
            headers={"Content-Type": "application/json"}
        ) as response:
            print(f"Status: {response.status}")
            response_text = await response.text()
            print(f"Response: {response_text}")
            
            if response.status == 422:
                try:
                    error_data = json.loads(response_text)
                    print("Validation errors:")
                    if 'detail' in error_data:
                        for error in error_data['detail']:
                            print(f"  - Field: {error.get('loc', 'unknown')}")
                            print(f"    Error: {error.get('msg', 'unknown')}")
                            print(f"    Input: {error.get('input', 'unknown')}")
                except:
                    print("Could not parse error details")

if __name__ == "__main__":
    asyncio.run(debug_job_creation())