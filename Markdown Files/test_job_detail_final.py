#!/usr/bin/env python3
"""
Final Job Detail Test

This script tests the job detail endpoint with a known job ID from our previous tests.
"""

import asyncio
import aiohttp
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


async def test_job_detail_with_known_id():
    """Test job detail with a known job ID"""
    base_url = "http://localhost:8000"
    
    # Use the job ID from the terminal log
    job_id = "f2d28267-913a-48de-ad45-58899fcb5990"
    
    async with aiohttp.ClientSession() as session:
        logger.info(f"Testing job detail for known job: {job_id}")
        
        async with session.get(f"{base_url}/api/crawlmaster/jobs/{job_id}") as response:
            logger.info(f"Response status: {response.status}")
            
            if response.status == 200:
                detail_data = await response.json()
                logger.info(f"✅ Job detail retrieved successfully!")
                logger.info(f"Job ID: {detail_data.get('integration_job_id')}")
                logger.info(f"Overall Status: {detail_data.get('overall_status')}")
                logger.info(f"Crawl Status: {detail_data.get('crawl_job_status')}")
                logger.info(f"DocIQ Status: {detail_data.get('dociq_workflow_status')}")
                logger.info(f"Progress: {detail_data.get('progress_percentage')}%")
                logger.info(f"Documents: {detail_data.get('documents_discovered')} discovered, {detail_data.get('documents_processed')} processed")
                return True
            elif response.status == 404:
                logger.warning("⚠️ Job not found - it may have been deleted")
                return False
            else:
                try:
                    error_data = await response.json()
                    logger.error(f"❌ Job detail failed: {json.dumps(error_data, indent=2)}")
                except:
                    error_text = await response.text()
                    logger.error(f"❌ Job detail failed: {error_text}")
                return False


async def test_job_listing_and_detail():
    """Test job listing and then get details for the first job"""
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        # First get the job list
        logger.info("Getting job list...")
        async with session.get(f"{base_url}/api/crawlmaster/jobs/") as response:
            if response.status == 200:
                jobs_data = await response.json()
                jobs = jobs_data.get('items', [])
                
                if jobs:
                    first_job = jobs[0]
                    job_id = first_job.get('job_id')
                    job_name = first_job.get('job_name')
                    
                    logger.info(f"Found {len(jobs)} jobs. Testing detail for: {job_name} ({job_id})")
                    
                    # Now get job detail
                    async with session.get(f"{base_url}/api/crawlmaster/jobs/{job_id}") as detail_response:
                        logger.info(f"Job detail response status: {detail_response.status}")
                        
                        if detail_response.status == 200:
                            detail_data = await detail_response.json()
                            logger.info(f"✅ Job detail working!")
                            logger.info(f"Status: {detail_data.get('overall_status')}")
                            return True
                        else:
                            error_text = await detail_response.text()
                            logger.error(f"❌ Job detail failed: {error_text}")
                            return False
                else:
                    logger.warning("⚠️ No jobs found in the list")
                    return False
            else:
                logger.error(f"❌ Failed to get job list: {response.status}")
                return False


async def main():
    """Run the job detail tests"""
    logger.info("=" * 60)
    logger.info("FINAL JOB DETAIL TEST")
    logger.info("=" * 60)
    
    # Test with known job ID
    known_id_success = await test_job_detail_with_known_id()
    
    # Test with job from listing
    listing_success = await test_job_listing_and_detail()
    
    logger.info("=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    
    if known_id_success:
        logger.info("✅ Known job ID test: PASSED")
    else:
        logger.warning("⚠️ Known job ID test: FAILED (job may not exist)")
    
    if listing_success:
        logger.info("✅ Job listing + detail test: PASSED")
    else:
        logger.error("❌ Job listing + detail test: FAILED")
    
    # Overall success if at least one test passed
    if known_id_success or listing_success:
        logger.info("🎉 Job detail endpoint is working!")
        return 0
    else:
        logger.error("❌ Job detail endpoint has issues")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)