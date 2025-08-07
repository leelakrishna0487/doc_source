#!/usr/bin/env python3
"""
Final API Fix Verification Script

This script performs comprehensive testing to verify all API fixes are working correctly.
"""

import asyncio
import aiohttp
import json
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_api_health():
    """Test basic API health"""
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{base_url}/health") as response:
                if response.status == 200:
                    logger.info("✅ API Health Check: PASSED")
                    return True
                else:
                    logger.error(f"❌ API Health Check: FAILED (Status: {response.status})")
                    return False
        except Exception as e:
            logger.error(f"❌ API Health Check: FAILED ({e})")
            return False


async def test_job_listing():
    """Test job listing endpoint"""
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{base_url}/api/crawlmaster/jobs/") as response:
                if response.status == 200:
                    data = await response.json()
                    total_jobs = data.get('total_count', 0)
                    logger.info(f"✅ Job Listing: PASSED ({total_jobs} jobs found)")
                    return True
                else:
                    logger.error(f"❌ Job Listing: FAILED (Status: {response.status})")
                    return False
        except Exception as e:
            logger.error(f"❌ Job Listing: FAILED ({e})")
            return False


async def test_simple_job_creation():
    """Test simple job creation"""
    base_url = "http://localhost:8000"
    
    job_payload = {
        "job_name": f"API Fix Verification {datetime.now().strftime('%H%M%S')}",
        "urls": ["https://example.com"],
        "job_type": "single_page",
        "description": "Final verification test"
    }
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(
                f"{base_url}/api/crawlmaster/jobs/",
                json=job_payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    job_id = data.get('job_id')
                    logger.info(f"✅ Simple Job Creation: PASSED (ID: {job_id[:8]}...)")
                    return job_id
                else:
                    error_text = await response.text()
                    logger.error(f"❌ Simple Job Creation: FAILED (Status: {response.status})")
                    logger.error(f"Error: {error_text}")
                    return None
        except Exception as e:
            logger.error(f"❌ Simple Job Creation: FAILED ({e})")
            return None


async def test_complex_job_creation():
    """Test complex job creation with all features"""
    base_url = "http://localhost:8000"
    
    job_payload = {
        "job_name": f"Complex Verification {datetime.now().strftime('%H%M%S')}",
        "urls": ["https://example.com", "https://test.com"],
        "job_type": "deep_crawl",
        "description": "Complex configuration test with all features",
        "priority": "high",
        "crawl_config": {
            "max_depth": 3,
            "max_urls": 500,
            "strategy": "breadth_first",
            "timeout_seconds": 3600
        },
        "schedule": {
            "enabled": True,
            "frequency": "daily",
            "start_time": "10:00",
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
            async with session.post(
                f"{base_url}/api/crawlmaster/jobs/",
                json=job_payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    job_id = data.get('job_id')
                    dociq_enabled = data.get('dociq_integration_enabled', False)
                    logger.info(f"✅ Complex Job Creation: PASSED (ID: {job_id[:8]}..., DocIQ: {dociq_enabled})")
                    return job_id
                else:
                    error_text = await response.text()
                    logger.error(f"❌ Complex Job Creation: FAILED (Status: {response.status})")
                    logger.error(f"Error: {error_text}")
                    return None
        except Exception as e:
            logger.error(f"❌ Complex Job Creation: FAILED ({e})")
            return None


async def test_job_retrieval(job_id):
    """Test job retrieval by ID"""
    if not job_id:
        logger.warning("⚠️ Job Retrieval: SKIPPED (No job ID provided)")
        return False
        
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{base_url}/api/crawlmaster/jobs/{job_id}") as response:
                if response.status == 200:
                    data = await response.json()
                    status = data.get('overall_status', 'unknown')
                    logger.info(f"✅ Job Retrieval: PASSED (Status: {status})")
                    return True
                else:
                    logger.error(f"❌ Job Retrieval: FAILED (Status: {response.status})")
                    return False
        except Exception as e:
            logger.error(f"❌ Job Retrieval: FAILED ({e})")
            return False


async def main():
    """Run comprehensive API verification"""
    logger.info("=" * 70)
    logger.info("FINAL API FIX VERIFICATION")
    logger.info("=" * 70)
    
    results = {
        'health': False,
        'listing': False,
        'simple_creation': None,
        'complex_creation': None,
        'retrieval': False
    }
    
    # Test API health (optional - skip if not available)
    results['health'] = await test_api_health()
    
    # Continue with tests even if health check fails (endpoint might not exist)
    
    # Test job listing
    results['listing'] = await test_job_listing()
    
    # Test simple job creation
    results['simple_creation'] = await test_simple_job_creation()
    
    # Test complex job creation
    results['complex_creation'] = await test_complex_job_creation()
    
    # Test job retrieval (using complex job if available, otherwise simple)
    test_job_id = results['complex_creation'] or results['simple_creation']
    results['retrieval'] = await test_job_retrieval(test_job_id)
    
    # Summary
    logger.info("=" * 70)
    logger.info("VERIFICATION SUMMARY")
    logger.info("=" * 70)
    
    passed_tests = 0
    total_tests = 0
    
    if results['health']:
        logger.info("✅ API Health Check: PASSED")
        passed_tests += 1
    else:
        logger.error("❌ API Health Check: FAILED")
    total_tests += 1
    
    if results['listing']:
        logger.info("✅ Job Listing: PASSED")
        passed_tests += 1
    else:
        logger.error("❌ Job Listing: FAILED")
    total_tests += 1
    
    if results['simple_creation']:
        logger.info("✅ Simple Job Creation: PASSED")
        passed_tests += 1
    else:
        logger.error("❌ Simple Job Creation: FAILED")
    total_tests += 1
    
    if results['complex_creation']:
        logger.info("✅ Complex Job Creation: PASSED")
        passed_tests += 1
    else:
        logger.error("❌ Complex Job Creation: FAILED")
    total_tests += 1
    
    if results['retrieval']:
        logger.info("✅ Job Retrieval: PASSED")
        passed_tests += 1
    else:
        logger.error("❌ Job Retrieval: FAILED")
    total_tests += 1
    
    logger.info("=" * 70)
    logger.info(f"FINAL RESULT: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        logger.info("🎉 ALL TESTS PASSED - API fixes are working correctly!")
        logger.info("✅ BSON serialization fix: SUCCESSFUL")
        logger.info("✅ Job creation: FUNCTIONAL")
        logger.info("✅ Complex configurations: SUPPORTED")
        logger.info("✅ Database integration: WORKING")
        return 0
    else:
        logger.error(f"❌ {total_tests - passed_tests} tests failed - API needs attention")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)