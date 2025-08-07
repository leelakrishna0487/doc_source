#!/usr/bin/env python3
"""
Test script to verify the 422 error fix for job creation
"""

import asyncio
import aiohttp
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

async def test_job_creation_fix():
    """Test the job creation with correct schema"""
    
    async with aiohttp.ClientSession() as session:
        print("🧪 Testing 422 Fix - Job Creation")
        print("=" * 50)
        
        # Test 1: Single Page job
        print("1. Testing single_page job...")
        single_page_job = {
            "job_name": "Test Single Page Job",
            "job_type": "single_page",
            "priority": "normal",
            "urls": ["https://example.com"],
            "crawl_config": {
                "max_pages": 1,
                "respect_robots_txt": True,
                "delay_between_requests": 1.0,
                "timeout": 30
            }
        }
        
        async with session.post(
            f"{BASE_URL}/api/crawlmaster/jobs",
            json=single_page_job,
            headers={"Content-Type": "application/json"}
        ) as response:
            print(f"Status: {response.status}")
            response_text = await response.text()
            if response.status == 201:
                print("✅ Single page job created successfully!")
                data = json.loads(response_text)
                print(f"Job ID: {data.get('data', {}).get('job_id', 'unknown')}")
            else:
                print(f"❌ Failed: {response_text}")
        
        print("\n" + "-" * 30)
        
        # Test 2: Deep Crawl job
        print("2. Testing deep_crawl job...")
        deep_crawl_job = {
            "job_name": "Test Deep Crawl Job",
            "job_type": "deep_crawl",
            "priority": "normal",
            "urls": ["https://example.com"],
            "crawl_config": {
                "max_pages": 10,
                "respect_robots_txt": True,
                "delay_between_requests": 1.0,
                "timeout": 30
            }
        }
        
        async with session.post(
            f"{BASE_URL}/api/crawlmaster/jobs",
            json=deep_crawl_job,
            headers={"Content-Type": "application/json"}
        ) as response:
            print(f"Status: {response.status}")
            response_text = await response.text()
            if response.status == 201:
                print("✅ Deep crawl job created successfully!")
                data = json.loads(response_text)
                print(f"Job ID: {data.get('data', {}).get('job_id', 'unknown')}")
            else:
                print(f"❌ Failed: {response_text}")
        
        print("\n" + "-" * 30)
        
        # Test 3: Adaptive job
        print("3. Testing adaptive job...")
        adaptive_job = {
            "job_name": "Test Adaptive Job",
            "job_type": "adaptive",
            "priority": "normal",
            "urls": ["https://example.com"],
            "crawl_config": {
                "max_pages": 5,
                "respect_robots_txt": True,
                "delay_between_requests": 1.0,
                "timeout": 30
            }
        }
        
        async with session.post(
            f"{BASE_URL}/api/crawlmaster/jobs",
            json=adaptive_job,
            headers={"Content-Type": "application/json"}
        ) as response:
            print(f"Status: {response.status}")
            response_text = await response.text()
            if response.status == 201:
                print("✅ Adaptive job created successfully!")
                data = json.loads(response_text)
                print(f"Job ID: {data.get('data', {}).get('job_id', 'unknown')}")
            else:
                print(f"❌ Failed: {response_text}")
        
        print("\n" + "=" * 50)
        print("🎉 Test completed!")

if __name__ == "__main__":
    asyncio.run(test_job_creation_fix())