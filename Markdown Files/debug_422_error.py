#!/usr/bin/env python3
"""
Debug 422 Error Script

This script will help us understand what's causing the 422 Unprocessable Entity error
by testing the API endpoint directly and examining the response.
"""

import asyncio
import sys
import os
import logging
import json
from datetime import datetime, timezone

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.services.database import db_service
from app.models.pydantic.job_models import JobStatus, JobPriority, JobType

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def debug_job_listing_endpoint():
    """Debug the job listing endpoint to understand the 422 error"""
    logger.info("Debugging job listing endpoint...")
    
    try:
        # Connect to database
        await db_service.connect()
        
        # Simulate the exact logic from the API endpoint
        logger.info("Step 1: Getting database service...")
        db_service_instance = db_service
        
        logger.info("Step 2: Building query filter...")
        query_filter = {"job_type": JobType.CRAWL_JOB.value}
        logger.info(f"Query filter: {query_filter}")
        
        logger.info("Step 3: Getting total count...")
        total_count = await db_service_instance.jobs_collection.count_documents(query_filter)
        logger.info(f"Total count: {total_count}")
        
        logger.info("Step 4: Setting up pagination...")
        page = 1
        limit = 20
        skip = (page - 1) * limit
        logger.info(f"Pagination: page={page}, limit={limit}, skip={skip}")
        
        logger.info("Step 5: Executing query...")
        cursor = db_service_instance.jobs_collection.find(query_filter).skip(skip).limit(limit).sort("created_at", -1)
        jobs = await cursor.to_list(length=limit)
        logger.info(f"Found {len(jobs)} jobs")
        
        logger.info("Step 6: Converting to JobSummary models...")
        job_summaries = []
        
        for i, job in enumerate(jobs):
            logger.info(f"Processing job {i+1}/{len(jobs)}: {job.get('job_id', 'unknown')}")
            
            try:
                # Log the job structure
                logger.info(f"Job structure: {json.dumps({k: str(v) for k, v in job.items()}, indent=2, default=str)}")
                
                # Try to create JobSummary data (same as API endpoint)
                job_summary_data = {
                    "job_id": job["job_id"],
                    "job_name": job["job_name"],
                    "job_type": job.get("job_type", JobType.CRAWL_JOB.value),
                    "status": job["status"],  # Don't convert to enum yet
                    "priority": job.get("priority", JobPriority.NORMAL.value),
                    "created_at": job["created_at"],
                    "updated_at": job["updated_at"],
                    "progress_percentage": job.get("progress_percentage", 0.0),
                    "documents_processed": job.get("documents_processed", 0),
                    "documents_total": job.get("documents_discovered", 0),
                    "error_message": job.get("error_message")
                }
                
                logger.info(f"Job summary data: {json.dumps(job_summary_data, indent=2, default=str)}")
                
                # Now try to convert status to enum
                try:
                    status_enum = JobStatus(job["status"])
                    logger.info(f"Status conversion successful: {status_enum}")
                    job_summary_data["status"] = status_enum
                except Exception as status_error:
                    logger.error(f"Status conversion failed for job {job['job_id']}: {status_error}")
                    logger.error(f"Status value: '{job['status']}' (type: {type(job['status'])})")
                    raise
                
                # Try to convert priority to enum
                try:
                    priority_enum = JobPriority(job.get("priority", JobPriority.NORMAL.value))
                    logger.info(f"Priority conversion successful: {priority_enum}")
                    job_summary_data["priority"] = priority_enum
                except Exception as priority_error:
                    logger.error(f"Priority conversion failed for job {job['job_id']}: {priority_error}")
                    logger.error(f"Priority value: '{job.get('priority')}' (type: {type(job.get('priority'))})")
                    raise
                
                job_summaries.append(job_summary_data)
                logger.info(f"✓ Successfully processed job {job['job_id']}")
                
            except Exception as e:
                logger.error(f"✗ Failed to process job {job.get('job_id', 'unknown')}: {e}")
                logger.error(f"Error type: {type(e).__name__}")
                
                # Log the problematic job data
                logger.error("Problematic job data:")
                for key, value in job.items():
                    logger.error(f"  {key}: {value} (type: {type(value).__name__})")
                
                return False
        
        logger.info(f"Step 7: Successfully converted {len(job_summaries)} jobs to summaries")
        
        # Try to create a PaginatedResponse (simulate the API response)
        logger.info("Step 8: Creating paginated response...")
        
        # Import the PaginatedResponse model
        from app.models.pydantic.api_models import PaginatedResponse, JobSummary
        
        # Try to create JobSummary objects
        job_summary_objects = []
        for job_data in job_summaries:
            try:
                job_summary = JobSummary(**job_data)
                job_summary_objects.append(job_summary)
                logger.info(f"✓ Created JobSummary for {job_data['job_id']}")
            except Exception as e:
                logger.error(f"✗ Failed to create JobSummary for {job_data['job_id']}: {e}")
                logger.error(f"Job data: {json.dumps(job_data, indent=2, default=str)}")
                return False
        
        # Try to create PaginatedResponse
        try:
            paginated_response = PaginatedResponse.create(
                items=job_summary_objects,
                total_count=total_count,
                page=page,
                limit=limit
            )
            logger.info("✓ Successfully created PaginatedResponse")
            logger.info(f"Response summary: {len(paginated_response.items)} items, total: {paginated_response.total_count}")
            
        except Exception as e:
            logger.error(f"✗ Failed to create PaginatedResponse: {e}")
            return False
        
        logger.info("🎉 All steps completed successfully - no 422 error should occur")
        return True
        
    except Exception as e:
        logger.error(f"Debug failed with exception: {e}")
        logger.error(f"Exception type: {type(e).__name__}")
        return False


async def check_job_data_integrity():
    """Check the integrity of job data in the database"""
    logger.info("Checking job data integrity...")
    
    try:
        await db_service.connect()
        
        # Get all jobs and check their data
        all_jobs = await db_service.jobs_collection.find({}).to_list(length=None)
        logger.info(f"Checking {len(all_jobs)} jobs...")
        
        for job in all_jobs:
            job_id = job.get("job_id", "unknown")
            logger.info(f"\nChecking job: {job_id}")
            
            # Check each field
            checks = [
                ("job_id", str, job.get("job_id")),
                ("job_name", str, job.get("job_name")),
                ("job_type", str, job.get("job_type")),
                ("status", str, job.get("status")),
                ("priority", str, job.get("priority")),
                ("created_at", (datetime, str), job.get("created_at")),
                ("updated_at", (datetime, str), job.get("updated_at")),
                ("progress_percentage", (int, float), job.get("progress_percentage", 0.0)),
                ("documents_processed", int, job.get("documents_processed", 0)),
                ("documents_discovered", int, job.get("documents_discovered", 0)),
            ]
            
            for field_name, expected_type, value in checks:
                if value is None and field_name in ["job_id", "job_name", "status"]:
                    logger.error(f"  ✗ {field_name}: Missing required field")
                elif value is not None and not isinstance(value, expected_type):
                    logger.warning(f"  ⚠ {field_name}: {value} (type: {type(value).__name__}, expected: {expected_type})")
                else:
                    logger.info(f"  ✓ {field_name}: OK")
            
            # Check enum values
            if job.get("status"):
                try:
                    JobStatus(job["status"])
                    logger.info(f"  ✓ status enum: OK")
                except ValueError as e:
                    logger.error(f"  ✗ status enum: Invalid value '{job['status']}' - {e}")
            
            if job.get("job_type"):
                try:
                    JobType(job["job_type"])
                    logger.info(f"  ✓ job_type enum: OK")
                except ValueError as e:
                    logger.error(f"  ✗ job_type enum: Invalid value '{job['job_type']}' - {e}")
            
            if job.get("priority"):
                try:
                    JobPriority(job["priority"])
                    logger.info(f"  ✓ priority enum: OK")
                except ValueError as e:
                    logger.error(f"  ✗ priority enum: Invalid value '{job['priority']}' - {e}")
        
        return True
        
    except Exception as e:
        logger.error(f"Data integrity check failed: {e}")
        return False


async def main():
    """Run the debug process"""
    logger.info("=" * 60)
    logger.info("DEBUG 422 ERROR SCRIPT")
    logger.info("=" * 60)
    
    try:
        # Step 1: Check job data integrity
        logger.info("\n--- Step 1: Checking Job Data Integrity ---")
        integrity_ok = await check_job_data_integrity()
        
        if not integrity_ok:
            logger.error("Data integrity issues found - this may be causing 422 errors")
        
        # Step 2: Debug the job listing endpoint
        logger.info("\n--- Step 2: Debugging Job Listing Endpoint ---")
        endpoint_ok = await debug_job_listing_endpoint()
        
        if endpoint_ok:
            logger.info("\n🎉 No issues found - the 422 error may be coming from elsewhere")
            logger.info("Possible causes:")
            logger.info("1. Frontend sending invalid request data")
            logger.info("2. Missing or invalid query parameters")
            logger.info("3. CORS or routing issues")
            logger.info("4. Middleware or dependency injection issues")
        else:
            logger.error("\n❌ Issues found that could cause 422 errors")
        
        return 0 if endpoint_ok else 1
        
    except Exception as e:
        logger.error(f"Debug script failed: {e}")
        return 1
    
    finally:
        try:
            await db_service.disconnect()
        except:
            pass


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)