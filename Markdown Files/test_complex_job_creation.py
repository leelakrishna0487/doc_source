#!/usr/bin/env python3
"""
Test Complex Job Creation

This script tests job creation with complex configurations including schedules and notifications.
"""

import asyncio
import aiohttp
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_complex_job_creation():
    """Test job creation with complex configuration including schedules"""
    base_url = "http://localhost:8000"
    
    # Complex job creation payload with schedule and notifications
    job_payload = {
        "job_name": "Complex Configuration Test",
        "urls": ["https://example.com", "https://test.com"],
        "job_type": "deep_crawl",
        "description": "Test job with complex configuration",
        "priority": "high",
        "crawl_config": {
            "max_depth": 2,
            "max_urls": 100,
            "strategy": "breadth_first",
            "timeout_seconds": 1800
        },
        "schedule": {
            "enabled": True,
            "frequency": "daily",
            "start_time": "09:00",
            "timezone": "UTC"
        },
        "notifications": {
            "enabled": True,
            "email_enabled": True,
            "email_recipients": ["test@example.com"],
            "notify_on_success": True,
            "notify_on_failure": True
        },
        "dociq_integration": {
            "enabled": True,
            "extract_financial_data": True,
            "auto_categorize": True
        }
    }
    
    async with aiohttp.ClientSession() as session:
        try:
            logger.info("Testing complex job creation...")
            logger.info(f"Payload keys: {list(job_payload.keys())}")
            
            async with session.post(
                f"{base_url}/api/crawlmaster/jobs/",
                json=job_payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                logger.info(f"Response status: {response.status}")
                
                if response.status == 200 or response.status == 201:
                    response_data = await response.json()
                    logger.info(f"✅ Complex job created successfully!")
                    logger.info(f"Job ID: {response_data.get('job_id')}")
                    logger.info(f"DocIQ Integration: {response_data.get('dociq_integration_enabled')}")
                    return True
                else:
                    try:
                        error_data = await response.json()
                        logger.error(f"❌ Complex job creation failed: {json.dumps(error_data, indent=2)}")
                    except:
                        error_text = await response.text()
                        logger.error(f"❌ Complex job creation failed: {error_text}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Request failed: {e}")
            return False


async def main():
    """Run the complex test"""
    logger.info("=" * 60)
    logger.info("COMPLEX JOB CREATION TEST")
    logger.info("=" * 60)
    
    success = await test_complex_job_creation()
    
    if success:
        logger.info("\n🎉 Complex job creation test PASSED!")
        return 0
    else:
        logger.error("\n❌ Complex job creation test FAILED!")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)