#!/usr/bin/env python3
"""
Test Job Creation Fix Script

This script tests the job creation endpoint to ensure the BSON serialization fix works.
"""

import asyncio
import aiohttp
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_job_creation():
    """Test job creation with a simple payload"""
    base_url = "http://localhost:8000"
    
    # Simple job creation payload
    job_payload = {
        "job_name": "BSON Fix Test Job",
        "urls": ["https://example.com"],
        "job_type": "single_page",
        "description": "Test job to verify BSON serialization fix"
    }
    
    async with aiohttp.ClientSession() as session:
        try:
            logger.info("Testing job creation with BSON fix...")
            logger.info(f"Payload: {json.dumps(job_payload, indent=2)}")
            
            async with session.post(
                f"{base_url}/api/crawlmaster/jobs/",
                json=job_payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                logger.info(f"Response status: {response.status}")
                
                if response.status == 200 or response.status == 201:
                    response_data = await response.json()
                    logger.info(f"✅ Job created successfully!")
                    logger.info(f"Response: {json.dumps(response_data, indent=2, default=str)}")
                    return True
                else:
                    try:
                        error_data = await response.json()
                        logger.error(f"❌ Job creation failed: {json.dumps(error_data, indent=2)}")
                    except:
                        error_text = await response.text()
                        logger.error(f"❌ Job creation failed: {error_text}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Request failed: {e}")
            return False


async def test_job_listing():
    """Test job listing to ensure it still works"""
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        try:
            logger.info("Testing job listing...")
            
            async with session.get(f"{base_url}/api/crawlmaster/jobs/") as response:
                logger.info(f"Response status: {response.status}")
                
                if response.status == 200:
                    response_data = await response.json()
                    logger.info(f"✅ Job listing successful!")
                    logger.info(f"Total jobs: {response_data.get('total_count', 0)}")
                    return True
                else:
                    error_text = await response.text()
                    logger.error(f"❌ Job listing failed: {error_text}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Request failed: {e}")
            return False


async def main():
    """Run the tests"""
    logger.info("=" * 60)
    logger.info("JOB CREATION BSON FIX TEST")
    logger.info("=" * 60)
    
    # Test job listing first
    listing_success = await test_job_listing()
    
    if not listing_success:
        logger.error("❌ Job listing failed - API may be down")
        return 1
    
    # Test job creation
    creation_success = await test_job_creation()
    
    if creation_success:
        logger.info("\n🎉 Job creation BSON fix test PASSED!")
        return 0
    else:
        logger.error("\n❌ Job creation BSON fix test FAILED!")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)