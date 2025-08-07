#!/usr/bin/env python3
"""
Final BSON Fix Test

This script tests the core BSON serialization fix that was causing job creation failures.
"""

import asyncio
import aiohttp
import json
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


async def test_bson_fix():
    """Test the BSON serialization fix"""
    base_url = "http://localhost:8000"
    
    test_cases = [
        {
            "name": "Simple Job",
            "payload": {
                "job_name": f"BSON Test Simple {datetime.now().strftime('%H%M%S')}",
                "urls": ["https://example.com"],
                "job_type": "single_page",
                "description": "Simple job to test BSON fix"
            }
        },
        {
            "name": "Complex Job with Schedule",
            "payload": {
                "job_name": f"BSON Test Complex {datetime.now().strftime('%H%M%S')}",
                "urls": ["https://example.com"],
                "job_type": "deep_crawl",
                "description": "Complex job with schedule to test BSON fix",
                "schedule": {
                    "enabled": True,
                    "frequency": "daily",
                    "start_time": "09:00",
                    "timezone": "UTC"
                },
                "notifications": {
                    "enabled": True,
                    "notify_on_failure": True
                }
            }
        },
        {
            "name": "Job with DocIQ Integration",
            "payload": {
                "job_name": f"BSON Test DocIQ {datetime.now().strftime('%H%M%S')}",
                "urls": ["https://example.com"],
                "job_type": "single_page",
                "description": "Job with DocIQ integration to test BSON fix",
                "dociq_integration": {
                    "enabled": True,
                    "extract_financial_data": True,
                    "auto_categorize": True
                }
            }
        }
    ]
    
    async with aiohttp.ClientSession() as session:
        results = []
        
        for test_case in test_cases:
            try:
                logger.info(f"Testing: {test_case['name']}")
                
                async with session.post(
                    f"{base_url}/api/crawlmaster/jobs/",
                    json=test_case['payload'],
                    headers={"Content-Type": "application/json"}
                ) as response:
                    
                    if response.status == 200:
                        data = await response.json()
                        job_id = data.get('job_id', 'unknown')
                        dociq_enabled = data.get('dociq_integration_enabled', False)
                        
                        logger.info(f"✅ {test_case['name']}: SUCCESS")
                        logger.info(f"   Job ID: {job_id[:8]}...")
                        logger.info(f"   DocIQ: {dociq_enabled}")
                        
                        results.append({
                            'test': test_case['name'],
                            'success': True,
                            'job_id': job_id,
                            'dociq_enabled': dociq_enabled
                        })
                    else:
                        error_text = await response.text()
                        logger.error(f"❌ {test_case['name']}: FAILED (Status: {response.status})")
                        logger.error(f"   Error: {error_text}")
                        
                        results.append({
                            'test': test_case['name'],
                            'success': False,
                            'error': error_text
                        })
                        
            except Exception as e:
                logger.error(f"❌ {test_case['name']}: EXCEPTION - {e}")
                results.append({
                    'test': test_case['name'],
                    'success': False,
                    'error': str(e)
                })
        
        return results


async def main():
    """Run the BSON fix test"""
    logger.info("=" * 60)
    logger.info("FINAL BSON SERIALIZATION FIX TEST")
    logger.info("=" * 60)
    
    results = await test_bson_fix()
    
    # Summary
    logger.info("=" * 60)
    logger.info("TEST RESULTS SUMMARY")
    logger.info("=" * 60)
    
    successful_tests = [r for r in results if r['success']]
    failed_tests = [r for r in results if not r['success']]
    
    for result in successful_tests:
        logger.info(f"✅ {result['test']}: PASSED")
    
    for result in failed_tests:
        logger.error(f"❌ {result['test']}: FAILED")
    
    logger.info("=" * 60)
    logger.info(f"FINAL RESULT: {len(successful_tests)}/{len(results)} tests passed")
    
    if len(successful_tests) == len(results):
        logger.info("🎉 ALL BSON SERIALIZATION TESTS PASSED!")
        logger.info("✅ The config.model_dump(mode='json') fix is working correctly")
        logger.info("✅ MongoDB can now store all job configurations without BSON errors")
        logger.info("✅ Complex configurations with schedules and DocIQ integration work")
        return 0
    else:
        logger.error(f"❌ {len(failed_tests)} tests failed")
        logger.error("❌ BSON serialization fix may need additional work")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)