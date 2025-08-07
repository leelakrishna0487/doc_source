#!/usr/bin/env python3
"""
Test script to verify API fixes for crawlmaster jobs endpoints.
This script tests the specific issues that were causing 500 errors:
1. Database connection and initialization
2. get_database() dependency function
3. Job creation (POST /api/crawlmaster/jobs)
4. Job listing (GET /api/crawlmaster/jobs/)
"""

import asyncio
import sys
import os
import logging
from datetime import datetime, timezone

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.services.database import db_service, get_database
from app.models.pydantic.integration_models import CrawlJobConfig
from app.models.pydantic.job_models import JobPriority, JobType, JobStatus

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_database_connection():
    """Test database connection"""
    logger.info("Testing database connection...")
    
    try:
        # Test connection
        await db_service.connect()
        logger.info("✓ Database connection successful")
        
        # Test health check
        health = await db_service.health_check()
        logger.info(f"✓ Database health check: {health['status']}")
        
        if health["status"] == "healthy":
            logger.info(f"  - Response time: {health.get('response_time_ms', 0):.1f}ms")
            logger.info(f"  - Database: {health.get('database', 'unknown')}")
            logger.info(f"  - Jobs count: {health.get('collections', {}).get('jobs', 0)}")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ Database connection failed: {e}")
        return False


async def test_get_database_dependency():
    """Test the get_database dependency function"""
    logger.info("Testing get_database dependency...")
    
    try:
        db = await get_database()
        logger.info("✓ get_database() returned successfully")
        
        # Test if collections are available
        if db.jobs_collection is not None:
            logger.info("✓ jobs_collection is available")
        else:
            logger.error("✗ jobs_collection is not available")
            return False
        
        # Test a simple query
        count = await db.jobs_collection.count_documents({})
        logger.info(f"✓ Jobs collection query successful, found {count} jobs")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ get_database dependency failed: {e}")
        return False


async def test_job_creation():
    """Test job creation functionality - simulates the exact API endpoint logic"""
    logger.info("Testing job creation (simulating POST /api/crawlmaster/jobs)...")
    
    try:
        # Create a test job configuration (same as API endpoint)
        config = CrawlJobConfig(
            job_name=f"Test Job {datetime.now().strftime('%Y%m%d_%H%M%S')}",
            urls=["https://example.com"],
            priority=JobPriority.NORMAL,
            description="Test job created by API fix verification script"
        )
        
        # Get database service (same as API endpoint)
        db_service = await get_database()
        
        # Generate job ID (same as API endpoint)
        import uuid
        job_id = str(uuid.uuid4())
        
        # Check if DocIQ integration is enabled (same as API endpoint)
        dociq_integration_enabled = bool(
            config.dociq_integration and 
            config.dociq_integration.enabled
        )
        
        # Create job document (exact same logic as API endpoint)
        job_doc = {
            "job_id": job_id,
            "job_name": config.job_name,
            "job_type": JobType.CRAWL_JOB.value,
            "status": JobStatus.PENDING.value,
            "priority": JobPriority.NORMAL.value,
            "config": config.model_dump(),
            "dociq_integration_enabled": dociq_integration_enabled,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "documents_discovered": 0,
            "documents_processed": 0,
            "documents_failed": 0,
            "progress_percentage": 0.0
        }
        
        # This is the exact line that was failing with 'NoneType' object has no attribute 'insert_one'
        result = await db_service.jobs_collection.insert_one(job_doc)
        logger.info(f"✓ Job created successfully with MongoDB ID: {result.inserted_id}")
        logger.info(f"✓ Job ID: {job_id}")
        
        # Verify job was created
        created_job = await db_service.jobs_collection.find_one({"job_id": job_id})
        if created_job:
            logger.info(f"✓ Job verification successful: {created_job['job_name']}")
            logger.info(f"✓ Job status: {created_job['status']}")
            logger.info(f"✓ Job type: {created_job['job_type']}")
        else:
            logger.error("✗ Job verification failed - job not found in database")
            return False
        
        # Clean up test job
        delete_result = await db_service.jobs_collection.delete_one({"job_id": job_id})
        if delete_result.deleted_count > 0:
            logger.info("✓ Test job cleaned up successfully")
        else:
            logger.warning("⚠ Test job cleanup may have failed")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ Job creation test failed: {e}")
        logger.error(f"Error type: {type(e).__name__}")
        return False


async def test_job_listing():
    """Test job listing functionality - simulates GET /api/crawlmaster/jobs/"""
    logger.info("Testing job listing (simulating GET /api/crawlmaster/jobs/)...")
    
    try:
        # Get database service (same as API endpoint)
        db_service = await get_database()
        
        # Build query filter (same as API endpoint) - include all crawling-related job types
        crawling_job_types = [
            JobType.CRAWL_JOB.value,
            JobType.DEEP_CRAWL.value,
            JobType.SINGLE_PAGE.value
        ]
        query_filter = {"job_type": {"$in": crawling_job_types}}
        
        # Test count query (same as API endpoint)
        total_count = await db_service.jobs_collection.count_documents(query_filter)
        logger.info(f"✓ Job count query successful, total crawl jobs: {total_count}")
        
        # Test pagination query (same as API endpoint)
        page = 1
        limit = 20
        skip = (page - 1) * limit
        
        cursor = db_service.jobs_collection.find(query_filter).skip(skip).limit(limit).sort("created_at", -1)
        jobs = await cursor.to_list(length=limit)
        logger.info(f"✓ Job listing query successful, found {len(jobs)} jobs on page {page}")
        
        # Test job summary conversion (same as API endpoint)
        job_summaries = []
        for job in jobs:
            try:
                # This is the exact logic from the API endpoint
                job_summary_data = {
                    "job_id": job["job_id"],
                    "job_name": job["job_name"],
                    "job_type": job.get("job_type", JobType.CRAWL_JOB.value),
                    "status": JobStatus(job["status"]),
                    "priority": JobPriority(job.get("priority", JobPriority.NORMAL.value)),
                    "created_at": job["created_at"],
                    "updated_at": job["updated_at"],
                    "progress_percentage": job.get("progress_percentage", 0.0),
                    "documents_processed": job.get("documents_processed", 0),
                    "documents_total": job.get("documents_discovered", 0),
                    "error_message": job.get("error_message")
                }
                job_summaries.append(job_summary_data)
                
            except Exception as e:
                logger.warning(f"⚠ Failed to convert job {job.get('job_id', 'unknown')} to summary: {e}")
        
        logger.info(f"✓ Successfully converted {len(job_summaries)} jobs to summaries")
        
        # Test specific query filters (same as API endpoint)
        pending_jobs = await db_service.jobs_collection.count_documents({
            "job_type": {"$in": crawling_job_types},
            "status": JobStatus.PENDING.value
        })
        logger.info(f"✓ Filtered query successful, found {pending_jobs} pending crawl jobs")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ Job listing test failed: {e}")
        logger.error(f"Error type: {type(e).__name__}")
        return False


async def main():
    """Run all tests"""
    logger.info("=" * 60)
    logger.info("API FIXES VERIFICATION TEST")
    logger.info("=" * 60)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("get_database Dependency", test_get_database_dependency),
        ("Job Creation", test_job_creation),
        ("Job Listing", test_job_listing),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n--- {test_name} ---")
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"Test {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("TEST RESULTS SUMMARY")
    logger.info("=" * 60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        logger.info(f"{test_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    logger.info(f"\nTotal: {len(results)} tests")
    logger.info(f"Passed: {passed}")
    logger.info(f"Failed: {failed}")
    
    if failed == 0:
        logger.info("\n🎉 All tests passed! API fixes are working correctly.")
        return 0
    else:
        logger.error(f"\n❌ {failed} test(s) failed. Please check the issues above.")
        return 1
    
    # Cleanup
    try:
        await db_service.disconnect()
        logger.info("Database connection closed")
    except Exception as e:
        logger.error(f"Error closing database connection: {e}")


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)