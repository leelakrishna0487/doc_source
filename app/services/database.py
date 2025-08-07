import os
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorCollection
from pymongo.errors import DuplicateKeyError, PyMongoError
from bson import ObjectId
import uuid
from fastapi import HTTPException

from app.models.pydantic.job_models import (
    Job, JobExecution, JobFilters, PaginationParams, PaginatedResponse,
    JobCreateRequest, JobUpdateRequest, JobStatus
)

logger = logging.getLogger(__name__)


class DatabaseService:
    """Database service for MongoDB operations"""
    
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.database: Optional[AsyncIOMotorDatabase] = None
        self.jobs_collection: Optional[AsyncIOMotorCollection] = None
        self.executions_collection: Optional[AsyncIOMotorCollection] = None
        # DocIQ collections
        self.dociq_settings: Optional[AsyncIOMotorCollection] = None
        self.dociq_documents: Optional[AsyncIOMotorCollection] = None
        self.dociq_extractions: Optional[AsyncIOMotorCollection] = None
        
    async def connect(self):
        """Connect to MongoDB"""
        try:
            # Get MongoDB connection string from environment
            mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
            database_name = os.getenv("MONGODB_DATABASE", os.getenv("MONGODB_DATABASE", "Synthex-Windsurf"))
            
            if not mongo_url:
                raise ValueError("MONGODB_URL environment variable is required")
            
            logger.info(f"Connecting to MongoDB at {mongo_url}")
            
            self.client = AsyncIOMotorClient(mongo_url)
            self.database = self.client[database_name]
            
            # Get collections
            self.jobs_collection = self.database["jobs"]
            self.executions_collection = self.database["job_executions"]
            
            # DocIQ collections
            self.dociq_settings = self.database["dociq_settings"]
            self.dociq_documents = self.database["dociq_documents"]
            self.dociq_extractions = self.database["dociq_extractions"]
            
            # Test connection first
            await self.client.admin.command('ping')
            logger.info(f"Successfully connected to MongoDB database: {database_name}")
            
            # Create indexes after successful connection
            await self._create_indexes()
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            # Clean up partial connections
            if self.client:
                self.client.close()
                self.client = None
                self.database = None
                self.jobs_collection = None
                self.executions_collection = None
                self.dociq_settings = None
                self.dociq_documents = None
                self.dociq_extractions = None
            raise
    
    async def disconnect(self):
        """Disconnect from MongoDB"""
        if self.client:
            self.client.close()
            self.client = None
            self.database = None
            self.jobs_collection = None
            self.executions_collection = None
            self.dociq_settings = None
            self.dociq_documents = None
            self.dociq_extractions = None
            logger.info("Disconnected from MongoDB")
    
    def is_connected(self) -> bool:
        """Check if database is connected"""
        return (self.client is not None and 
                self.database is not None and 
                self.jobs_collection is not None)
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform database health check"""
        try:
            if not self.is_connected():
                return {
                    "status": "unhealthy",
                    "error": "Database not connected"
                }
            
            # Test connection with ping
            start_time = datetime.now(timezone.utc)
            await self.client.admin.command('ping')
            response_time = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000
            
            # Get basic stats
            db_stats = await self.database.command('dbStats')
            
            return {
                "status": "healthy",
                "response_time_ms": response_time,
                "database": self.database.name,
                "collections": {
                    "jobs": await self.jobs_collection.count_documents({}),
                    "executions": await self.executions_collection.count_documents({})
                },
                "storage_size_mb": round(db_stats.get("storageSize", 0) / 1024 / 1024, 2),
                "data_size_mb": round(db_stats.get("dataSize", 0) / 1024 / 1024, 2)
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }
    
    async def _create_indexes(self):
        """Create database indexes for better performance"""
        try:
            # Jobs collection indexes
            await self.jobs_collection.create_index("job_id", unique=True)
            await self.jobs_collection.create_index("status")
            await self.jobs_collection.create_index("job_type")
            await self.jobs_collection.create_index("priority")
            await self.jobs_collection.create_index("created_at")
            await self.jobs_collection.create_index("metadata.tags")
            await self.jobs_collection.create_index([("job_name", "text"), ("description", "text")])
            
            # Job executions collection indexes
            await self.executions_collection.create_index("execution_id", unique=True)
            await self.executions_collection.create_index("job_id")
            await self.executions_collection.create_index("status")
            await self.executions_collection.create_index("started_at")
            await self.executions_collection.create_index([("job_id", 1), ("started_at", -1)])
            
            logger.info("Database indexes created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create indexes: {e}")
    
    # Job CRUD operations
    async def create_job(self, job_request: JobCreateRequest) -> Job:
        """Create a new job"""
        try:
            # Generate unique job ID
            job_id = f"job_{uuid.uuid4().hex[:8]}"
            
            # Create job document
            job_data = job_request.dict()
            job_data["job_id"] = job_id
            job_data["status"] = JobStatus.PENDING
            job_data["created_at"] = datetime.now(timezone.utc)
            job_data["updated_at"] = datetime.now(timezone.utc)
            
            # Initialize metadata
            job_data["metadata"] = {
                "created_at": datetime.now(timezone.utc),
                "last_modified": datetime.now(timezone.utc),
                "total_runs": 0,
                "successful_runs": 0,
                "failed_runs": 0,
                "total_urls_crawled": 0,
                "total_documents_extracted": 0,
                "tags": job_request.tags or [],
                "category": job_request.category
            }
            
            # Insert job
            result = await self.jobs_collection.insert_one(job_data)
            job_data["_id"] = str(result.inserted_id)  # Convert ObjectId to string
            
            return Job(**job_data)
            
        except DuplicateKeyError:
            raise ValueError("Job with this ID already exists")
        except Exception as e:
            logger.error(f"Failed to create job: {e}")
            raise
    
    async def get_job(self, job_id: str) -> Optional[Job]:
        """Get job by ID"""
        try:
            job_data = await self.jobs_collection.find_one({"job_id": job_id})
            if job_data:
                job_data["_id"] = str(job_data["_id"])  # Convert ObjectId to string
                return Job(**job_data)
            return None
        except Exception as e:
            logger.error(f"Failed to get job {job_id}: {e}")
            raise
    
    async def get_jobs(
        self, 
        filters: Optional[JobFilters] = None, 
        pagination: Optional[PaginationParams] = None
    ) -> PaginatedResponse:
        """Get jobs with filtering and pagination"""
        try:
            # Build query
            query = {}
            
            if filters:
                if filters.status:
                    query["status"] = filters.status
                if filters.job_type:
                    query["job_type"] = filters.job_type
                if filters.priority:
                    query["priority"] = filters.priority
                if filters.search:
                    query["$text"] = {"$search": filters.search}
                if filters.created_after:
                    query.setdefault("created_at", {})["$gte"] = filters.created_after
                if filters.created_before:
                    query.setdefault("created_at", {})["$lte"] = filters.created_before
                if filters.tags:
                    query["metadata.tags"] = {"$in": filters.tags}
                if filters.category:
                    query["metadata.category"] = filters.category
            
            # Set pagination defaults
            if not pagination:
                pagination = PaginationParams()
            
            # Get total count
            total = await self.jobs_collection.count_documents(query)
            
            # Calculate pagination
            skip = (pagination.page - 1) * pagination.limit
            pages = (total + pagination.limit - 1) // pagination.limit
            
            # Get jobs
            cursor = self.jobs_collection.find(query).skip(skip).limit(pagination.limit)
            cursor = cursor.sort("created_at", -1)  # Most recent first
            
            jobs_data = await cursor.to_list(length=pagination.limit)
            # Convert ObjectId to string for each job
            for job_data in jobs_data:
                job_data["_id"] = str(job_data["_id"])
            jobs = [Job(**job_data) for job_data in jobs_data]
            
            return PaginatedResponse(
                items=jobs,
                total=total,
                page=pagination.page,
                limit=pagination.limit,
                pages=pages,
                has_next=pagination.page < pages,
                has_prev=pagination.page > 1
            )
            
        except Exception as e:
            logger.error(f"Failed to get jobs: {e}")
            raise
    
    async def update_job(self, job_id: str, job_update: JobUpdateRequest) -> Optional[Job]:
        """Update job"""
        try:
            # Build update document
            update_data = {}
            for field, value in job_update.dict(exclude_unset=True).items():
                if value is not None:
                    update_data[field] = value
            
            if update_data:
                update_data["updated_at"] = datetime.now(timezone.utc)
                update_data["metadata.last_modified"] = datetime.now(timezone.utc)
                
                result = await self.jobs_collection.update_one(
                    {"job_id": job_id},
                    {"$set": update_data}
                )
                
                if result.modified_count > 0:
                    return await self.get_job(job_id)
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to update job {job_id}: {e}")
            raise
    
    async def delete_job(self, job_id: str) -> bool:
        """Delete job"""
        try:
            # Also delete associated executions
            await self.executions_collection.delete_many({"job_id": job_id})
            
            result = await self.jobs_collection.delete_one({"job_id": job_id})
            return result.deleted_count > 0
            
        except Exception as e:
            logger.error(f"Failed to delete job {job_id}: {e}")
            raise
    
    async def duplicate_job(self, job_id: str, new_name: Optional[str] = None) -> Optional[Job]:
        """Duplicate an existing job"""
        try:
            # Get original job
            original_job = await self.get_job(job_id)
            if not original_job:
                return None
            
            # Create new job request from original
            job_data = original_job.dict(exclude={"id", "job_id", "created_at", "updated_at", "status", "metadata"})
            
            # Update name
            if new_name:
                job_data["job_name"] = new_name
            else:
                job_data["job_name"] = f"{original_job.job_name} (Copy)"
            
            job_request = JobCreateRequest(**job_data)
            return await self.create_job(job_request)
            
        except Exception as e:
            logger.error(f"Failed to duplicate job {job_id}: {e}")
            raise
    
    # Job execution operations
    async def create_execution(self, job_id: str) -> JobExecution:
        """Create a new job execution and return JobExecution with execution_id"""
        """Create a new job execution"""
        try:
            execution_id = f"exec_{uuid.uuid4().hex[:8]}"
            
            execution_data = {
                "execution_id": execution_id,
                "job_id": job_id,
                "started_at": datetime.now(timezone.utc),
                "status": JobStatus.RUNNING,
                "progress": {
                    "urls_discovered": 0,
                    "urls_processed": 0,
                    "urls_remaining": 0,
                    "files_downloaded": 0,
                    "errors": 0,
                    "percentage": 0.0
                },
                "logs": []
            }
            
            result = await self.executions_collection.insert_one(execution_data)
            execution_data["_id"] = str(result.inserted_id)  # Convert ObjectId to string
            
            # Update job status and metadata
            await self.jobs_collection.update_one(
                {"job_id": job_id},
                {
                    "$set": {
                        "status": JobStatus.RUNNING,
                        "metadata.last_run": datetime.now(timezone.utc)
                    },
                    "$inc": {
                        "metadata.total_runs": 1
                    }
                }
            )
            
            return JobExecution(**execution_data)
            
        except Exception as e:
            logger.error(f"Failed to create execution for job {job_id}: {e}")
            raise
    
    async def get_execution(self, job_id: str, execution_id: str) -> Optional[JobExecution]:
        """Get job execution by ID"""
        try:
            execution_data = await self.executions_collection.find_one({
                "job_id": job_id,
                "execution_id": execution_id
            })
            if execution_data:
                execution_data["_id"] = str(execution_data["_id"])  # Convert ObjectId to string
                return JobExecution(**execution_data)
            return None
        except Exception as e:
            logger.error(f"Failed to get execution {execution_id}: {e}")
            raise
    
    async def get_job_executions(
        self, 
        job_id: str, 
        pagination: Optional[PaginationParams] = None
    ) -> PaginatedResponse:
        """Get job executions with pagination"""
        try:
            if not pagination:
                pagination = PaginationParams()
            
            query = {"job_id": job_id}
            
            # Get total count
            total = await self.executions_collection.count_documents(query)
            
            # Calculate pagination
            skip = (pagination.page - 1) * pagination.limit
            pages = (total + pagination.limit - 1) // pagination.limit
            
            # Get executions
            cursor = self.executions_collection.find(query).skip(skip).limit(pagination.limit)
            cursor = cursor.sort("started_at", -1)  # Most recent first
            
            executions_data = await cursor.to_list(length=pagination.limit)
            # Convert ObjectId to string for each execution
            for execution_data in executions_data:
                execution_data["_id"] = str(execution_data["_id"])
            executions = [JobExecution(**exec_data) for exec_data in executions_data]
            
            return PaginatedResponse(
                items=executions,
                total=total,
                page=pagination.page,
                limit=pagination.limit,
                pages=pages,
                has_next=pagination.page < pages,
                has_prev=pagination.page > 1
            )
            
        except Exception as e:
            logger.error(f"Failed to get executions for job {job_id}: {e}")
            raise
    
    async def update_execution_result(
        self,
        execution_id: str,
        result_id: str,
        status: JobStatus,
        error_message: Optional[str] = None
    ) -> bool:
        """Update execution with result_id and status"""
        try:
            update_data = {"status": status, "result_id": result_id}
            if status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
                update_data["completed_at"] = datetime.now(timezone.utc)
            if error_message:
                update_data["error_message"] = error_message
            result = await self.executions_collection.update_one(
                {"execution_id": execution_id},
                {"$set": update_data}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Failed to update execution result {execution_id}: {e}")
            raise

    async def update_execution_status(
        self, 
        execution_id: str, 
        status: JobStatus, 
        error_message: Optional[str] = None
    ) -> bool:
        """Update execution status"""
        try:
            update_data = {"status": status}
            
            if status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
                update_data["completed_at"] = datetime.now(timezone.utc)
            
            if error_message:
                update_data["error_message"] = error_message
            
            result = await self.executions_collection.update_one(
                {"execution_id": execution_id},
                {"$set": update_data}
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Failed to update execution status {execution_id}: {e}")
            raise
    
    async def update_execution_progress(
        self, 
        execution_id: str, 
        progress_data: Dict[str, Any]
    ) -> bool:
        """Update execution progress"""
        try:
            result = await self.executions_collection.update_one(
                {"execution_id": execution_id},
                {"$set": {"progress": progress_data}}
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Failed to update execution progress {execution_id}: {e}")
            raise
    
    async def add_execution_log(self, execution_id: str, log_message: str) -> bool:
        """Add log message to execution"""
        try:
            timestamp = datetime.now(timezone.utc).isoformat()
            log_entry = f"[{timestamp}] {log_message}"
            
            result = await self.executions_collection.update_one(
                {"execution_id": execution_id},
                {"$push": {"logs": log_entry}}
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Failed to add log to execution {execution_id}: {e}")
            raise
    
    # Analytics operations
    async def get_job_stats(self) -> Dict[str, Any]:
        """Get job statistics"""
        try:
            pipeline = [
                {
                    "$group": {
                        "_id": None,
                        "total_jobs": {"$sum": 1},
                        "active_jobs": {
                            "$sum": {
                                "$cond": [
                                    {"$in": ["$status", [JobStatus.RUNNING, JobStatus.SCHEDULED]]},
                                    1,
                                    0
                                ]
                            }
                        }
                    }
                }
            ]
            
            result = await self.jobs_collection.aggregate(pipeline).to_list(1)
            if result:
                return result[0]
            
            return {"total_jobs": 0, "active_jobs": 0}
            
        except Exception as e:
            logger.error(f"Failed to get job stats: {e}")
            raise


# Global database service instance
db_service = DatabaseService()


async def get_database() -> DatabaseService:
    """Dependency to get database service"""
    # Ensure the database service is connected
    if not db_service.is_connected():
        try:
            await db_service.connect()
        except Exception as e:
            logger.error(f"Failed to connect to database in get_database(): {e}")
            raise HTTPException(
                status_code=503,
                detail="Database service unavailable. Please try again later."
            )
    return db_service
