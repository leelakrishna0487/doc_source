#!/usr/bin/env python3
"""
Check Job Types Script

This script checks what job_type values are actually in the database
to understand why the API endpoint isn't finding any jobs.
"""

import asyncio
import sys
import os
import logging

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.services.database import db_service

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def check_job_types():
    """Check what job_type values exist in the database"""
    try:
        await db_service.connect()
        
        # Get all unique job_type values
        job_types = await db_service.jobs_collection.distinct("job_type")
        logger.info(f"Unique job_type values in database: {job_types}")
        
        # Count jobs by type
        for job_type in job_types:
            count = await db_service.jobs_collection.count_documents({"job_type": job_type})
            logger.info(f"  {job_type}: {count} jobs")
        
        # Also check if there are jobs without job_type
        no_type_count = await db_service.jobs_collection.count_documents({"job_type": {"$exists": False}})
        if no_type_count > 0:
            logger.info(f"  (no job_type): {no_type_count} jobs")
        
        # Check null job_type
        null_type_count = await db_service.jobs_collection.count_documents({"job_type": None})
        if null_type_count > 0:
            logger.info(f"  (null job_type): {null_type_count} jobs")
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to check job types: {e}")
        return False
    
    finally:
        await db_service.disconnect()


if __name__ == "__main__":
    asyncio.run(check_job_types())