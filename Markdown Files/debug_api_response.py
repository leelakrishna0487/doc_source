#!/usr/bin/env python3
"""
Debug API Response

This script checks what the API is actually returning for job details to identify the invalid date.
"""

import asyncio
import aiohttp
import json
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


async def debug_job_detail_response():
    """Debug the job detail API response to find invalid dates"""
    base_url = "http://localhost:8000"
    job_id = "c62a5960-1c32-4f0c-a3a1-31fa40111a11"  # From the frontend log
    
    async with aiohttp.ClientSession() as session:
        logger.info(f"Getting job detail for: {job_id}")
        
        async with session.get(f"{base_url}/api/crawlmaster/jobs/{job_id}") as response:
            if response.status == 200:
                data = await response.json()
                logger.info("✅ API Response received")
                logger.info("=" * 60)
                logger.info("FULL API RESPONSE:")
                logger.info(json.dumps(data, indent=2, default=str))
                logger.info("=" * 60)
                
                # Check each date field
                date_fields = [
                    'started_at', 'completed_at', 'created_at', 'updated_at'
                ]
                
                logger.info("DATE FIELD ANALYSIS:")
                for field in date_fields:
                    value = data.get(field)
                    logger.info(f"  {field}: {value} (type: {type(value).__name__})")
                    
                    if value is not None:
                        try:
                            # Try to parse as datetime
                            if isinstance(value, str):
                                parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
                                logger.info(f"    ✅ Valid date: {parsed}")
                            else:
                                logger.info(f"    ⚠️ Not a string: {value}")
                        except Exception as e:
                            logger.error(f"    ❌ Invalid date format: {e}")
                
                return True
            else:
                logger.error(f"❌ API request failed: {response.status}")
                return False


async def main():
    """Run the debug"""
    logger.info("=" * 60)
    logger.info("DEBUG API RESPONSE FOR DATE FORMATTING ISSUE")
    logger.info("=" * 60)
    
    success = await debug_job_detail_response()
    
    if success:
        logger.info("\n🔍 Check the date fields above for any null/invalid values")
        logger.info("The frontend formatDistanceToNow is failing on one of these dates")
    else:
        logger.error("\n❌ Could not get API response to debug")
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)