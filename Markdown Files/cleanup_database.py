#!/usr/bin/env python3
"""
Database Cleanup Script

This script cleans up old job records that may have incompatible data structures
and ensures the database is ready for the updated API endpoints.
"""

import asyncio
import sys
import os
import logging
from datetime import datetime, timezone

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.services.database import db_service
from app.models.pydantic.job_models import JobType, JobStatus, JobPriority

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def cleanup_jobs_collection():
    """Clean up the jobs collection to ensure compatibility"""
    logger.info("Cleaning up jobs collection...")
    
    try:
        # Connect to database
        await db_service.connect()
        
        # Get all jobs
        all_jobs = await db_service.jobs_collection.find({}).to_list(length=None)
        logger.info(f"Found {len(all_jobs)} jobs in database")
        
        cleaned_count = 0
        updated_count = 0
        deleted_count = 0
        
        for job in all_jobs:
            job_id = job.get("job_id", "unknown")
            
            try:
                # Check if job has required fields and valid structure
                issues = []
                
                # Check required fields
                required_fields = ["job_id", "job_name", "status", "created_at", "updated_at"]
                for field in required_fields:
                    if field not in job:
                        issues.append(f"Missing required field: {field}")
                
                # Check if status is valid
                if "status" in job:
                    try:
                        JobStatus(job["status"])
                    except ValueError:
                        issues.append(f"Invalid status: {job['status']}")
                
                # Check if job_type is valid
                if "job_type" in job:
                    try:
                        JobType(job["job_type"])
                    except ValueError:
                        issues.append(f"Invalid job_type: {job['job_type']}")
                
                # Check if priority is valid (if present)
                if "priority" in job:
                    try:
                        JobPriority(job["priority"])
                    except ValueError:
                        issues.append(f"Invalid priority: {job['priority']}")
                
                if issues:
                    logger.warning(f"Job {job_id} has issues: {', '.join(issues)}")
                    
                    # Try to fix the job or delete if unfixable
                    if len(issues) > 3 or "Missing required field: job_id" in issues:
                        # Too many issues or missing critical field - delete
                        await db_service.jobs_collection.delete_one({"_id": job["_id"]})
                        logger.info(f"Deleted unfixable job: {job_id}")
                        deleted_count += 1
                    else:
                        # Try to fix the job
                        update_doc = {}
                        
                        # Fix missing fields
                        if "job_name" not in job:
                            update_doc["job_name"] = f"Legacy Job {job_id[:8]}"
                        
                        if "status" not in job or job["status"] not in [s.value for s in JobStatus]:
                            update_doc["status"] = JobStatus.PENDING.value
                        
                        if "job_type" not in job or job["job_type"] not in [t.value for t in JobType]:
                            update_doc["job_type"] = JobType.CRAWL_JOB.value
                        
                        if "priority" not in job or job["priority"] not in [p.value for p in JobPriority]:
                            update_doc["priority"] = JobPriority.NORMAL.value
                        
                        if "created_at" not in job:
                            update_doc["created_at"] = datetime.now(timezone.utc)
                        
                        if "updated_at" not in job:
                            update_doc["updated_at"] = datetime.now(timezone.utc)
                        
                        # Add missing progress fields
                        if "documents_discovered" not in job:
                            update_doc["documents_discovered"] = 0
                        
                        if "documents_processed" not in job:
                            update_doc["documents_processed"] = 0
                        
                        if "documents_failed" not in job:
                            update_doc["documents_failed"] = 0
                        
                        if "progress_percentage" not in job:
                            update_doc["progress_percentage"] = 0.0
                        
                        if "dociq_integration_enabled" not in job:
                            update_doc["dociq_integration_enabled"] = False
                        
                        if update_doc:
                            await db_service.jobs_collection.update_one(
                                {"_id": job["_id"]},
                                {"$set": update_doc}
                            )
                            logger.info(f"Updated job {job_id} with fixes: {list(update_doc.keys())}")
                            updated_count += 1
                else:
                    cleaned_count += 1
                    
            except Exception as e:
                logger.error(f"Error processing job {job_id}: {e}")
                # Delete problematic jobs
                await db_service.jobs_collection.delete_one({"_id": job["_id"]})
                logger.info(f"Deleted problematic job: {job_id}")
                deleted_count += 1
        
        logger.info("=" * 50)
        logger.info("CLEANUP SUMMARY")
        logger.info("=" * 50)
        logger.info(f"Total jobs processed: {len(all_jobs)}")
        logger.info(f"Jobs already clean: {cleaned_count}")
        logger.info(f"Jobs updated/fixed: {updated_count}")
        logger.info(f"Jobs deleted: {deleted_count}")
        logger.info("=" * 50)
        
        return True
        
    except Exception as e:
        logger.error(f"Database cleanup failed: {e}")
        return False


async def cleanup_executions_collection():
    """Clean up the job_executions collection"""
    logger.info("Cleaning up job_executions collection...")
    
    try:
        # Get all executions
        all_executions = await db_service.executions_collection.find({}).to_list(length=None)
        logger.info(f"Found {len(all_executions)} executions in database")
        
        deleted_count = 0
        
        for execution in all_executions:
            execution_id = execution.get("execution_id", "unknown")
            job_id = execution.get("job_id")
            
            # Check if the associated job still exists
            if job_id:
                job_exists = await db_service.jobs_collection.find_one({"job_id": job_id})
                if not job_exists:
                    # Delete orphaned execution
                    await db_service.executions_collection.delete_one({"_id": execution["_id"]})
                    logger.info(f"Deleted orphaned execution {execution_id} for non-existent job {job_id}")
                    deleted_count += 1
            else:
                # Delete execution without job_id
                await db_service.executions_collection.delete_one({"_id": execution["_id"]})
                logger.info(f"Deleted execution {execution_id} without job_id")
                deleted_count += 1
        
        logger.info(f"Cleaned up {deleted_count} orphaned executions")
        return True
        
    except Exception as e:
        logger.error(f"Executions cleanup failed: {e}")
        return False


async def verify_database_structure():
    """Verify that the database structure is correct after cleanup"""
    logger.info("Verifying database structure...")
    
    try:
        # Test a few sample jobs to ensure they can be processed
        sample_jobs = await db_service.jobs_collection.find({}).limit(5).to_list(length=5)
        
        for job in sample_jobs:
            try:
                # Try to create JobSummary-like structure (same as API endpoint)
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
                logger.info(f"✓ Job {job['job_id']} structure is valid")
                
            except Exception as e:
                logger.error(f"✗ Job {job.get('job_id', 'unknown')} still has issues: {e}")
                return False
        
        logger.info("✓ Database structure verification passed")
        return True
        
    except Exception as e:
        logger.error(f"Database verification failed: {e}")
        return False


async def main():
    """Run the complete database cleanup"""
    logger.info("=" * 60)
    logger.info("DATABASE CLEANUP SCRIPT")
    logger.info("=" * 60)
    logger.info("This script will clean up old job records that may be causing")
    logger.info("422 Unprocessable Entity errors in the API endpoints.")
    logger.info("=" * 60)
    
    try:
        # Step 1: Clean up jobs collection
        logger.info("\n--- Step 1: Cleaning Jobs Collection ---")
        jobs_success = await cleanup_jobs_collection()
        
        if not jobs_success:
            logger.error("Jobs cleanup failed - aborting")
            return 1
        
        # Step 2: Clean up executions collection
        logger.info("\n--- Step 2: Cleaning Executions Collection ---")
        executions_success = await cleanup_executions_collection()
        
        if not executions_success:
            logger.warning("Executions cleanup failed - continuing")
        
        # Step 3: Verify database structure
        logger.info("\n--- Step 3: Verifying Database Structure ---")
        verification_success = await verify_database_structure()
        
        if not verification_success:
            logger.error("Database verification failed")
            return 1
        
        # Success summary
        logger.info("\n" + "=" * 60)
        logger.info("DATABASE CLEANUP COMPLETED SUCCESSFULLY")
        logger.info("=" * 60)
        logger.info("The database has been cleaned up and should now work")
        logger.info("properly with the updated API endpoints.")
        logger.info("")
        logger.info("You can now:")
        logger.info("1. Start your backend server")
        logger.info("2. Test the API endpoints:")
        logger.info("   - GET /api/crawlmaster/jobs/")
        logger.info("   - POST /api/crawlmaster/jobs")
        logger.info("3. The 422 errors should be resolved")
        logger.info("=" * 60)
        
        return 0
        
    except Exception as e:
        logger.error(f"Database cleanup failed with exception: {e}")
        return 1
    
    finally:
        # Cleanup
        try:
            await db_service.disconnect()
            logger.info("Database connection closed")
        except Exception as e:
            logger.error(f"Error closing database connection: {e}")


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)