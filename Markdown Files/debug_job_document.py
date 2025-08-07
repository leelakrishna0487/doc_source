#!/usr/bin/env python3
"""
Debug Job Document

This script checks what's actually stored in the MongoDB job document.
"""

import asyncio
import json
import logging
from datetime import datetime
import os
import sys

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.services.database import get_database

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


async def debug_job_document():
    """Debug what's actually in the job document"""
    job_id = "c62a5960-1c32-4f0c-a3a1-31fa40111a11"
    
    try:
        db_service = await get_database()
        job = await db_service.jobs_collection.find_one({"job_id": job_id})
        
        if job:
            logger.info("✅ Job document found")
            logger.info("=" * 60)
            logger.info("FULL JOB DOCUMENT:")
            
            # Convert ObjectId to string for JSON serialization
            if '_id' in job:
                job['_id'] = str(job['_id'])
            
            logger.info(json.dumps(job, indent=2, default=str))
            logger.info("=" * 60)
            
            # Check date fields specifically
            date_fields = [
                'created_at', 'updated_at', 'completed_at', 'started_at',
                'last_run', 'next_run'
            ]
            
            logger.info("DATE FIELDS IN DOCUMENT:")
            for field in date_fields:
                value = job.get(field)
                logger.info(f"  {field}: {value} (type: {type(value).__name__})")
            
            return True
        else:
            logger.error(f"❌ Job not found: {job_id}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        return False


async def main():
    """Run the debug"""
    logger.info("=" * 60)
    logger.info("DEBUG JOB DOCUMENT IN MONGODB")
    logger.info("=" * 60)
    
    success = await debug_job_document()
    
    if success:
        logger.info("\n🔍 Check the date fields above")
        logger.info("These are the actual values stored in MongoDB")
    else:
        logger.error("\n❌ Could not get job document")
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)