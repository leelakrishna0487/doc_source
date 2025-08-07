#!/usr/bin/env python3
"""
Script to fix corrupted metadata.total_runs fields in MongoDB.

This script fixes records where metadata.total_runs contains {'$inc': 1} 
instead of an integer value, which causes Pydantic validation errors.
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import PyMongoError

# Configuration from environment variables
MONGODB_URL = os.getenv('MONGODB_URL', 'mongodb://localhost:27017')
DATABASE_NAME = os.getenv('DATABASE_NAME', 'document_sourcing')

async def fix_corrupted_metadata():
    """Fix corrupted metadata.total_runs fields in the jobs collection."""
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    jobs_collection = db.jobs
    
    try:
        print("🔍 Searching for corrupted records...")
        
        # Find all records where metadata.total_runs is a dict (corrupted)
        corrupted_cursor = jobs_collection.find({
            "metadata.total_runs": {"$type": "object"}
        })
        
        corrupted_records = await corrupted_cursor.to_list(length=None)
        
        if not corrupted_records:
            print("✅ No corrupted records found!")
            return
        
        print(f"🚨 Found {len(corrupted_records)} corrupted records")
        
        # Fix each corrupted record
        fixed_count = 0
        for record in corrupted_records:
            job_id = record.get('job_id', 'unknown')
            current_value = record.get('metadata', {}).get('total_runs', 0)
            
            print(f"🔧 Fixing job {job_id}: {current_value} -> 0")
            
            # Update the record to set total_runs to 0 (or 1 if it was incremented)
            # Since {'$inc': 1} was meant to increment, we'll set it to 1
            result = await jobs_collection.update_one(
                {"job_id": job_id},
                {"$set": {"metadata.total_runs": 1}}
            )
            
            if result.modified_count > 0:
                fixed_count += 1
                print(f"✅ Fixed job {job_id}")
            else:
                print(f"❌ Failed to fix job {job_id}")
        
        print(f"\n🎉 Successfully fixed {fixed_count}/{len(corrupted_records)} records")
        
        # Verify the fix
        print("\n🔍 Verifying fix...")
        remaining_corrupted = await jobs_collection.count_documents({
            "metadata.total_runs": {"$type": "object"}
        })
        
        if remaining_corrupted == 0:
            print("✅ All corrupted records have been fixed!")
        else:
            print(f"⚠️  {remaining_corrupted} corrupted records still remain")
            
    except PyMongoError as e:
        print(f"❌ MongoDB error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    finally:
        client.close()
        print("🔌 Disconnected from MongoDB")
    
    return True

async def main():
    """Main function to run the cleanup script."""
    print("🧹 Starting MongoDB metadata cleanup...")
    print(f"📊 Database: {DATABASE_NAME}")
    print(f"🔗 MongoDB URL: {MONGODB_URL}")
    print("-" * 50)
    
    success = await fix_corrupted_metadata()
    
    if success:
        print("\n✅ Cleanup completed successfully!")
        print("🚀 You can now restart the FastAPI server.")
    else:
        print("\n❌ Cleanup failed!")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
