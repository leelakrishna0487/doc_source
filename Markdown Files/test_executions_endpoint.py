#!/usr/bin/env python3
"""
Test Executions Endpoint

This script tests the executions endpoint that was returning 404.
"""

import asyncio
import aiohttp
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


async def test_executions_endpoint():
    """Test the executions endpoint"""
    base_url = "http://localhost:8000"
    
    # Use a known job ID
    job_id = "f2d28267-913a-48de-ad45-58899fcb5990"
    
    async with aiohttp.ClientSession() as session:
        logger.info(f"Testing executions endpoint for job: {job_id}")
        
        async with session.get(f"{base_url}/api/crawlmaster/jobs/{job_id}/executions") as response:
            logger.info(f"Response status: {response.status}")
            
            if response.status == 200:
                executions_data = await response.json()
                logger.info(f"✅ Executions endpoint working!")
                logger.info(f"Total executions: {executions_data.get('total_count', 0)}")
                executions = executions_data.get('items', [])
                logger.info(f"Executions found: {len(executions)}")
                
                if executions:
                    for i, execution in enumerate(executions[:3]):  # Show first 3
                        logger.info(f"  Execution {i+1}: {execution.get('execution_id', 'unknown')} - {execution.get('status', 'unknown')}")
                else:
                    logger.info("  No executions found (job hasn't been run yet)")
                
                return True
            elif response.status == 404:
                logger.warning("⚠️ Executions endpoint still not found")
                return False
            else:
                try:
                    error_data = await response.json()
                    logger.error(f"❌ Executions endpoint error: {json.dumps(error_data, indent=2)}")
                except:
                    error_text = await response.text()
                    logger.error(f"❌ Executions endpoint error: {error_text}")
                return False


async def test_job_run_endpoint():
    """Test the job run endpoint to see if we can start an execution"""
    base_url = "http://localhost:8000"
    
    # First create a simple job to test with
    job_payload = {
        "job_name": "Execution Test Job",
        "urls": ["https://example.com"],
        "job_type": "single_page",
        "description": "Job for testing execution"
    }
    
    async with aiohttp.ClientSession() as session:
        # Create a job
        logger.info("Creating test job for execution...")
        async with session.post(
            f"{base_url}/api/crawlmaster/jobs/",
            json=job_payload,
            headers={"Content-Type": "application/json"}
        ) as response:
            if response.status == 200:
                job_data = await response.json()
                job_id = job_data.get('job_id')
                logger.info(f"✅ Job created: {job_id}")
                
                # Now try to run it
                logger.info(f"Testing run endpoint for job: {job_id}")
                async with session.post(f"{base_url}/api/crawlmaster/jobs/{job_id}/run") as run_response:
                    logger.info(f"Run endpoint status: {run_response.status}")
                    
                    if run_response.status == 200:
                        run_data = await run_response.json()
                        logger.info(f"✅ Job run started!")
                        logger.info(f"Execution ID: {run_data.get('execution_id', 'unknown')}")
                        return job_id
                    else:
                        error_text = await run_response.text()
                        logger.warning(f"⚠️ Run endpoint error: {error_text}")
                        return job_id  # Return job_id anyway for executions test
            else:
                logger.error(f"❌ Failed to create test job: {response.status}")
                return None


async def main():
    """Run the executions endpoint tests"""
    logger.info("=" * 60)
    logger.info("EXECUTIONS ENDPOINT TEST")
    logger.info("=" * 60)
    
    # Test executions endpoint with existing job
    existing_job_success = await test_executions_endpoint()
    
    # Test job run and then executions
    new_job_id = await test_job_run_endpoint()
    
    new_job_success = False
    if new_job_id:
        logger.info(f"Testing executions for new job: {new_job_id}")
        # Wait a moment for potential execution to start
        await asyncio.sleep(2)
        
        # Test executions for the new job
        base_url = "http://localhost:8000"
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{base_url}/api/crawlmaster/jobs/{new_job_id}/executions") as response:
                if response.status == 200:
                    executions_data = await response.json()
                    logger.info(f"✅ New job executions endpoint working!")
                    logger.info(f"Executions: {executions_data.get('total_count', 0)}")
                    new_job_success = True
                else:
                    logger.warning(f"⚠️ New job executions failed: {response.status}")
    
    logger.info("=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    
    if existing_job_success:
        logger.info("✅ Existing job executions: WORKING")
    else:
        logger.warning("⚠️ Existing job executions: FAILED")
    
    if new_job_success:
        logger.info("✅ New job executions: WORKING")
    else:
        logger.warning("⚠️ New job executions: FAILED")
    
    if existing_job_success or new_job_success:
        logger.info("🎉 Executions endpoint is working!")
        return 0
    else:
        logger.error("❌ Executions endpoint needs attention")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)