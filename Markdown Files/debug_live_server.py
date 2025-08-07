#!/usr/bin/env python3
"""
Debug Live Server Script

This script will make actual HTTP requests to the running server
to see what's causing the 422 errors in the real environment.
"""

import asyncio
import aiohttp
import json
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_api_endpoint():
    """Test the actual API endpoint with HTTP requests"""
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        try:
            # Test 1: Health check
            logger.info("Testing health endpoint...")
            async with session.get(f"{base_url}/health") as response:
                logger.info(f"Health check: {response.status}")
                if response.status == 200:
                    health_data = await response.json()
                    logger.info(f"Health data: {json.dumps(health_data, indent=2, default=str)}")
                else:
                    error_text = await response.text()
                    logger.error(f"Health check failed: {error_text}")
            
            # Test 2: Jobs endpoint (the problematic one)
            logger.info("\nTesting jobs endpoint...")
            async with session.get(f"{base_url}/api/crawlmaster/jobs/") as response:
                logger.info(f"Jobs endpoint status: {response.status}")
                
                if response.status == 200:
                    jobs_data = await response.json()
                    logger.info(f"Jobs data: {json.dumps(jobs_data, indent=2, default=str)}")
                else:
                    # Get the error details
                    try:
                        error_data = await response.json()
                        logger.error(f"Jobs endpoint error (JSON): {json.dumps(error_data, indent=2, default=str)}")
                    except:
                        error_text = await response.text()
                        logger.error(f"Jobs endpoint error (text): {error_text}")
                    
                    # Get response headers
                    logger.error(f"Response headers: {dict(response.headers)}")
            
            # Test 3: Try with query parameters
            logger.info("\nTesting jobs endpoint with query parameters...")
            async with session.get(f"{base_url}/api/crawlmaster/jobs/?page=1&limit=10") as response:
                logger.info(f"Jobs endpoint with params status: {response.status}")
                
                if response.status != 200:
                    try:
                        error_data = await response.json()
                        logger.error(f"Jobs endpoint with params error: {json.dumps(error_data, indent=2, default=str)}")
                    except:
                        error_text = await response.text()
                        logger.error(f"Jobs endpoint with params error: {error_text}")
            
            # Test 4: Try the redirect endpoint (without trailing slash)
            logger.info("\nTesting jobs endpoint without trailing slash...")
            async with session.get(f"{base_url}/api/crawlmaster/jobs", allow_redirects=False) as response:
                logger.info(f"Jobs endpoint (no slash) status: {response.status}")
                logger.info(f"Response headers: {dict(response.headers)}")
                
                if response.status == 307:
                    logger.info(f"Redirect location: {response.headers.get('location')}")
                    
                    # Follow the redirect manually
                    redirect_url = response.headers.get('location')
                    if redirect_url:
                        logger.info(f"Following redirect to: {redirect_url}")
                        async with session.get(redirect_url) as redirect_response:
                            logger.info(f"Redirect response status: {redirect_response.status}")
                            if redirect_response.status != 200:
                                try:
                                    error_data = await redirect_response.json()
                                    logger.error(f"Redirect error: {json.dumps(error_data, indent=2, default=str)}")
                                except:
                                    error_text = await redirect_response.text()
                                    logger.error(f"Redirect error: {error_text}")
            
        except Exception as e:
            logger.error(f"Request failed: {e}")


async def main():
    """Run the debug tests"""
    logger.info("=" * 60)
    logger.info("DEBUG LIVE SERVER SCRIPT")
    logger.info("=" * 60)
    logger.info("This script will test the actual running server to debug 422 errors")
    logger.info("Make sure your server is running on http://localhost:8000")
    logger.info("=" * 60)
    
    await test_api_endpoint()


if __name__ == "__main__":
    asyncio.run(main())