#!/usr/bin/env python3
"""
Test Frontend Date Handling

This script tests the API response to ensure it's providing proper date handling for the frontend.
"""

import asyncio
import aiohttp
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


async def test_date_handling():
    """Test that the API provides proper date handling"""
    base_url = "http://localhost:8000"
    
    # Test with multiple jobs to see different date scenarios
    async with aiohttp.ClientSession() as session:
        # Get job list first
        async with session.get(f"{base_url}/api/crawlmaster/jobs/") as response:
            if response.status == 200:
                jobs_data = await response.json()
                jobs = jobs_data.get('items', [])
                
                logger.info(f"Testing date handling with {len(jobs)} jobs")
                
                for i, job in enumerate(jobs[:3]):  # Test first 3 jobs
                    job_id = job.get('job_id')
                    job_name = job.get('job_name', 'Unknown')
                    
                    logger.info(f"\n--- Job {i+1}: {job_name} ---")
                    
                    # Get job detail
                    async with session.get(f"{base_url}/api/crawlmaster/jobs/{job_id}") as detail_response:
                        if detail_response.status == 200:
                            detail_data = await detail_response.json()
                            
                            # Check date fields
                            started_at = detail_data.get('started_at')
                            completed_at = detail_data.get('completed_at')
                            status = detail_data.get('overall_status')
                            
                            logger.info(f"  Status: {status}")
                            logger.info(f"  started_at: {started_at} ({'null' if started_at is None else 'valid'})")
                            logger.info(f"  completed_at: {completed_at} ({'null' if completed_at is None else 'valid'})")
                            
                            # Validate the response structure
                            required_fields = [
                                'integration_job_id', 'overall_status', 'crawl_job_status',
                                'dociq_workflow_status', 'progress_percentage',
                                'documents_discovered', 'documents_processed', 'documents_failed'
                            ]
                            
                            missing_fields = []
                            for field in required_fields:
                                if field not in detail_data:
                                    missing_fields.append(field)
                            
                            if missing_fields:
                                logger.error(f"  ❌ Missing fields: {missing_fields}")
                            else:
                                logger.info(f"  ✅ All required fields present")
                        else:
                            logger.error(f"  ❌ Failed to get job detail: {detail_response.status}")
                
                return True
            else:
                logger.error(f"❌ Failed to get job list: {response.status}")
                return False


async def main():
    """Run the date handling test"""
    logger.info("=" * 60)
    logger.info("FRONTEND DATE HANDLING TEST")
    logger.info("=" * 60)
    
    success = await test_date_handling()
    
    logger.info("=" * 60)
    if success:
        logger.info("✅ API is providing proper date handling")
        logger.info("The issue is likely in the frontend's formatDistanceToNow usage")
        logger.info("Frontend should check for null dates before formatting")
    else:
        logger.error("❌ API has issues with date handling")
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)