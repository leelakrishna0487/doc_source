#!/usr/bin/env python3
"""
Test Job Detail Issue

This script tests the specific job detail endpoint that's failing with 422 errors.
"""

import asyncio
import aiohttp
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


async def test_job_detail_endpoint():
    """Test the job detail endpoint that's failing"""
    base_url = "http://localhost:8000"
    
    # First, create a job to test with
    job_payload = {
        "job_name": "Detail Test Job",
        "urls": ["https://example.com"],
        "job_type": "single_page",
        "description": "Job for testing detail endpoint"
    }
    
    async with aiohttp.ClientSession() as session:
        # Create a job first
        logger.info("Creating test job...")
        async with session.post(
            f"{base_url}/api/crawlmaster/jobs/",
            json=job_payload,
            headers={"Content-Type": "application/json"}
        ) as response:
            if response.status == 200:
                job_data = await response.json()
                job_id = job_data.get('job_id')
                logger.info(f"✅ Job created: {job_id}")
            else:
                logger.error(f"❌ Failed to create job: {response.status}")
                return False
        
        # Now test the detail endpoint
        logger.info(f"Testing job detail endpoint for job: {job_id}")
        async with session.get(f"{base_url}/api/crawlmaster/jobs/{job_id}") as response:
            logger.info(f"Response status: {response.status}")
            
            if response.status == 200:
                detail_data = await response.json()
                logger.info(f"✅ Job detail retrieved successfully!")
                logger.info(f"Job status: {detail_data.get('overall_status', 'unknown')}")
                return True
            else:
                try:
                    error_data = await response.json()
                    logger.error(f"❌ Job detail failed: {json.dumps(error_data, indent=2)}")
                except:
                    error_text = await response.text()
                    logger.error(f"❌ Job detail failed: {error_text}")
                return False


async def test_executions_endpoint():
    """Test the executions endpoint that's returning 404"""
    base_url = "http://localhost:8000"
    job_id = "f2d28267-913a-48de-ad45-58899fcb5990"  # From the log
    
    async with aiohttp.ClientSession() as session:
        logger.info(f"Testing executions endpoint for job: {job_id}")
        async with session.get(f"{base_url}/api/crawlmaster/jobs/{job_id}/executions") as response:
            logger.info(f"Executions endpoint status: {response.status}")
            
            if response.status == 404:
                logger.warning("⚠️ Executions endpoint not found - this endpoint may not be implemented")
                return False
            elif response.status == 200:
                logger.info("✅ Executions endpoint working")
                return True
            else:
                error_text = await response.text()
                logger.error(f"❌ Executions endpoint error: {error_text}")
                return False


async def main():
    """Run the job detail tests"""
    logger.info("=" * 60)
    logger.info("JOB DETAIL ENDPOINT TEST")
    logger.info("=" * 60)
    
    # Test job detail endpoint
    detail_success = await test_job_detail_endpoint()
    
    # Test executions endpoint
    executions_success = await test_executions_endpoint()
    
    logger.info("=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    
    if detail_success:
        logger.info("✅ Job detail endpoint: WORKING")
    else:
        logger.error("❌ Job detail endpoint: FAILING")
    
    if executions_success:
        logger.info("✅ Executions endpoint: WORKING")
    else:
        logger.warning("⚠️ Executions endpoint: NOT IMPLEMENTED")
    
    return 0 if detail_success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)