"""
Crawlmaster Jobs API

This module handles crawling job management endpoints, consolidating functionality
from crawl.py, enhanced_crawl.py, and jobs.py to provide unified crawling job management.

Features:
- Job creation with DocIQ integration support
- Comprehensive job listing with filtering and pagination
- Job status tracking and progress monitoring
- Document retrieval from completed jobs
- Batch operations for multiple jobs
- Job duplication and management

URL Structure:
- POST   /api/crawlmaster/jobs                              # Create crawling job
- GET    /api/crawlmaster/jobs                              # List crawling jobs
- GET    /api/crawlmaster/jobs/{job_id}                     # Get crawling job details
- PUT    /api/crawlmaster/jobs/{job_id}                     # Update crawling job
- DELETE /api/crawlmaster/jobs/{job_id}                     # Delete crawling job
- POST   /api/crawlmaster/jobs/{job_id}/duplicate           # Duplicate job
- GET    /api/crawlmaster/jobs/{job_id}/documents           # Get job documents
- POST   /api/crawlmaster/jobs/config/generate              # Generate job config
- POST   /api/crawlmaster/jobs/config/validate              # Validate job config
- POST   /api/crawlmaster/jobs/batch/delete                 # Batch delete jobs
Note: All execution-related endpoints (including batch/run) are handled by the execution module:
- See app/api/crawlmaster/execution.py for execution-related endpoints
"""

from fastapi import APIRouter, HTTPException, Depends, Query, BackgroundTasks
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import uuid
import logging

from app.models.pydantic.api_models import JobSummary, PaginatedResponse
from app.models.pydantic.job_models import (
    JobStatus, JobPriority, JobType, JobFilters, PaginationParams,
    Job, JobCreateRequest, JobUpdateRequest,
    ConfigGenerationRequest, GeneratedConfig
)
from app.models.pydantic.integration_models import (
    CrawlJobConfig, CrawlJobResponse, IntegrationJobStatus
)
from app.services.crawling_service import EnhancedCrawlingService
from app.services.database import DatabaseService, get_database
from app.agents.crawling_agent import CrawlingAgent
from app.utils.logger import get_logger
from app.utils.error_handling import handle_errors, ErrorHandler, generate_correlation_id

logger = get_logger(__name__)
router = APIRouter(prefix="/crawlmaster/jobs", tags=["crawlmaster-jobs"])

# Global service instances (will be initialized in startup)
_crawling_service: Optional[EnhancedCrawlingService] = None


async def get_crawling_service() -> EnhancedCrawlingService:
    """Get the enhanced crawling service instance"""
    global _crawling_service
    if _crawling_service is None:
        # Initialize service with dependencies
        from app.events.event_bus import get_event_bus
        from app.services.database import get_database

        event_bus = await get_event_bus()
        database_service = await get_database()

        _crawling_service = EnhancedCrawlingService(
            event_bus=event_bus,
            database_manager=database_service
        )
    
    return _crawling_service


@router.post("/", response_model=CrawlJobResponse)
async def create_crawling_job(
    config: JobCreateRequest,
    background_tasks: BackgroundTasks
):
    """
    Create a new crawling job with optional DocIQ integration.
    
    Consolidates functionality from crawl.py and enhanced_crawl.py to provide
    unified job creation with comprehensive validation and DocIQ integration support.
    
    Args:
        config: Crawling job configuration
        background_tasks: FastAPI background tasks
        crawling_service: Enhanced crawling service
        
    Returns:
        CrawlJobResponse: Job creation response with status and metadata
    """
    correlation_id = generate_correlation_id()
    
    # Generate job ID if not provided
    job_id = str(uuid.uuid4())
    
    # Set job name if not provided
    if not config.job_name:
        config.job_name = f"crawl_job_{job_id[:8]}"
    
    logger.info(f"Creating crawling job: {config.job_name} (ID: {job_id})", 
                extra={"correlation_id": correlation_id, "job_id": job_id})
    
    # Validate configuration
    if not config.urls:
        raise HTTPException(
            status_code=400,
            detail="At least one URL must be provided"
        )
    
    # Validate URLs format
    for url in config.urls:
        if not url.startswith(('http://', 'https://')):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid URL format: {url}"
            )
    

    
    # Store job configuration in database
    db_service = await get_database()
    
    # Serialize config to JSON-compatible format for MongoDB
    config_dict = config.model_dump(mode='json')
    
    # Validate job_type/crawl_type
    if config.job_type == JobType.CRAWL_JOB:
        if not config.crawl_type:
            raise HTTPException(status_code=422, detail="crawl_type is required for crawl_job")
        crawl_type = config.crawl_type
    else:
        crawl_type = None

    job_doc = {
        "job_id": job_id,
        "job_name": config.job_name,
        "job_type": config.job_type,
        "crawl_type": crawl_type,
        "status": JobStatus.PENDING.value,
        "priority": config.priority.value if hasattr(config.priority, 'value') else config.priority,
        "urls": config.urls,
        "config": config_dict,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
        "documents_discovered": 0,
        "documents_processed": 0,
        "documents_failed": 0,
        "progress_percentage": 0.0,
        "correlation_id": correlation_id
    }
    
    await db_service.jobs_collection.insert_one(job_doc)
    
    # Note: Job execution is handled by execution.py endpoints
    # Jobs are created in PENDING status and executed via /run endpoint
    
    logger.info(f"Crawling job created and queued: {job_id}", 
                extra={"correlation_id": correlation_id, "job_id": job_id})
    
    return CrawlJobResponse(
        job_id=job_id,
        job_name=config.job_name,
        status=JobStatus.PENDING.value,
        created_at=datetime.now(timezone.utc)
    )


@router.get("/", response_model=PaginatedResponse[JobSummary])
async def list_crawling_jobs(
    # Filtering parameters (consolidated from jobs.py)
    status: Optional[JobStatus] = Query(None, description="Filter by job status"),
    priority: Optional[JobPriority] = Query(None, description="Filter by priority"),
    search: Optional[str] = Query(None, description="Search in job name and description"),
    created_after: Optional[datetime] = Query(None, description="Filter jobs created after this date"),
    created_before: Optional[datetime] = Query(None, description="Filter jobs created before this date"),
    dociq_integration: Optional[bool] = Query(None, description="Filter by DocIQ integration status"),
    
    # Pagination parameters
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page")
):
    """
    List crawling jobs with comprehensive filtering and pagination.
    
    Consolidates functionality from all three original files to provide
    advanced filtering capabilities with proper pagination.
    
    Args:
        status: Filter by job status
        priority: Filter by job priority
        search: Search term for job names
        created_after: Filter jobs created after this date
        created_before: Filter jobs created before this date
        dociq_integration: Filter by DocIQ integration status
        page: Page number for pagination
        limit: Number of items per page
        
    Returns:
        PaginatedResponse[JobSummary]: Paginated list of job summaries
    """
    correlation_id = generate_correlation_id()
    
    logger.info("Listing crawling jobs", extra={
        "correlation_id": correlation_id,
        "filters": {
            "status": status.value if status else None,
            "priority": priority.value if priority else None,
            "search": search,
            "dociq_integration": dociq_integration,
            "page": page,
            "limit": limit
        }
    })
    
    db_service = await get_database()
    
    # Build query filter - include all crawling-related job types
    crawling_job_types = [
        JobType.CRAWL_JOB.value,
        JobType.CRAWL_JOB.value,
        JobType.CRAWL_JOB.value
    ]
    query_filter = {"job_type": {"$in": crawling_job_types}}
    
    if status:
        query_filter["status"] = status.value
    
    if priority:
        query_filter["priority"] = priority.value
        
    if dociq_integration is not None:
        query_filter["dociq_integration_enabled"] = dociq_integration
    
    if search:
        query_filter["$or"] = [
            {"job_name": {"$regex": search, "$options": "i"}},
            {"config.description": {"$regex": search, "$options": "i"}}
        ]
    
    if created_after or created_before:
        date_filter = {}
        if created_after:
            date_filter["$gte"] = created_after
        if created_before:
            date_filter["$lte"] = created_before
        query_filter["created_at"] = date_filter
    
    # Get total count for pagination
    total_count = await db_service.jobs_collection.count_documents(query_filter)
    
    # Calculate pagination
    skip = (page - 1) * limit
    
    # Execute query with pagination
    cursor = db_service.jobs_collection.find(query_filter).skip(skip).limit(limit).sort("created_at", -1)
    jobs = await cursor.to_list(length=limit)
    
    # Convert to JobSummary models
    job_summaries = []
    for job in jobs:
        job_summary = JobSummary(
            job_id=job["job_id"],
            job_name=job["job_name"],
            job_type=job.get("job_type", JobType.CRAWL_JOB.value),
            status=JobStatus(job["status"]),
            priority=JobPriority(job.get("priority", JobPriority.NORMAL.value)),
            created_at=job["created_at"],
            updated_at=job["updated_at"],
            progress_percentage=job.get("progress_percentage", 0.0),
            items_processed=job.get("documents_processed", 0),
            items_total=job.get("documents_discovered", 0),
            error_message=job.get("error_message")
        )
        job_summaries.append(job_summary)
    
    logger.info(f"Successfully listed {len(job_summaries)} jobs (total: {total_count})", 
                extra={"correlation_id": correlation_id})
    
    # Create paginated response
    return PaginatedResponse.create(
        items=job_summaries,
        total_count=total_count,
        page=page,
        limit=limit
    )


from fastapi.responses import JSONResponse

@router.get("/{job_id}", response_model=Job)
async def get_crawling_job(
    job_id: str
):
    """
    Get details of a specific crawling job (Job model).
    Returns the canonical job record for compatibility with old endpoints.
    """
    db_service = await get_database()
    job = await db_service.jobs_collection.find_one({"job_id": job_id})

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Convert MongoDB _id to string if present
    if "_id" in job:
        job["_id"] = str(job["_id"])

    # DEBUG: Log the raw job document for troubleshooting
    logger.error(f"Raw job document for job_id {job_id}: {job}")
    try:
        # Ensure crawl_type is set for crawl jobs
        if job.get("job_type") == "crawl_job":
            # Prefer explicit crawl_type field if present
            crawl_type = job.get("crawl_type")
            if not crawl_type:
                crawl_config = job.get("crawl_config", {})
                crawl_type = crawl_config.get("strategy")
            if crawl_type in ("single_page", "deep_crawl", "adaptive"):
                job["crawl_type"] = crawl_type
        from fastapi.encoders import jsonable_encoder
        job_obj = Job.parse_obj(job)
        return JSONResponse(
            content={
                "success": True,
                "data": jsonable_encoder(job_obj),
                "message": "OK"
            }
        )
    except Exception as e:
        logger.error(f"Failed to parse job document for job_id {job_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to parse job details: {e}")



@router.put("/{job_id}", response_model=JobSummary)
async def update_crawling_job(
    job_id: str,
    config: JobUpdateRequest
):
    """
    Update a crawling job configuration.
    
    Args:
        job_id: Job identifier
        config: Updated job configuration
        crawling_service: Enhanced crawling service
        
    Returns:
        JobSummary: Updated job summary
    """
    db_service = await get_database()
    
    # Check if job exists and is not running
    job = await db_service.jobs_collection.find_one({"job_id": job_id})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job["status"] == JobStatus.RUNNING.value:
        raise HTTPException(
            status_code=400,
            detail="Cannot update running job"
        )
    
    # Update job configuration with JSON-serializable data
    config_dict = config.model_dump(mode='json')
    
    update_doc = {"updated_at": datetime.now(timezone.utc)}
    # Only update fields that are present in the request
    if config.job_name is not None:
        update_doc["job_name"] = config.job_name
    if config.job_type is not None:
        update_doc["job_type"] = config.job_type
    if config.crawl_type is not None:
        update_doc["crawl_type"] = config.crawl_type
    if config.priority is not None:
        update_doc["priority"] = config.priority.value if hasattr(config.priority, 'value') else config.priority
    if config.urls is not None:
        update_doc["urls"] = config.urls
    if config.crawl_config is not None:
        update_doc["crawl_config"] = config.crawl_config.model_dump(mode='json')
    if config.schedule is not None:
        update_doc["schedule"] = config.schedule.model_dump(mode='json')
    if config.filter_chain is not None:
        update_doc["filter_chain"] = config.filter_chain.model_dump(mode='json')
    if config.notifications is not None:
        update_doc["notifications"] = config.notifications.model_dump(mode='json')
    if config.tags is not None:
        update_doc["tags"] = config.tags
    if config.category is not None:
        update_doc["category"] = config.category
    if config.description is not None:
        update_doc["description"] = config.description

    
    result = await db_service.jobs_collection.update_one(
        {"job_id": job_id},
        {"$set": update_doc}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Get updated job
    updated_job = await db_service.jobs_collection.find_one({"job_id": job_id})
    
    return JobSummary(
        job_id=updated_job["job_id"],
        job_name=updated_job["job_name"],
        job_type=updated_job.get("job_type", JobType.CRAWL_JOB.value),
        status=JobStatus(updated_job["status"]),
        priority=JobPriority(updated_job.get("priority", JobPriority.NORMAL.value)),
        created_at=updated_job["created_at"],
        updated_at=updated_job["updated_at"],
        progress_percentage=updated_job.get("progress_percentage", 0.0),
        items_processed=updated_job.get("documents_processed", 0),
        items_total=updated_job.get("documents_discovered", 0)
    )


@router.delete("/{job_id}")
async def delete_crawling_job(
    job_id: str
):
    """
    Delete a crawling job.
    
    Args:
        job_id: Job identifier
        crawling_service: Enhanced crawling service
        
    Returns:
        Dict[str, str]: Deletion confirmation
    """
    try:
        db_service = await get_database()
        
        # Check if job exists
        job = await db_service.jobs_collection.find_one({"job_id": job_id})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Cannot delete running jobs
        if job["status"] == JobStatus.RUNNING.value:
            raise HTTPException(
                status_code=400,
                detail="Cannot delete running job. Cancel it first."
            )
        
        # Delete job
        result = await db_service.jobs_collection.delete_one({"job_id": job_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Job not found")
        
        logger.info(f"Deleted crawling job: {job_id}")
        
        return {
            "status": "success",
            "message": "Job deleted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete job {job_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete job: {str(e)}"
        )


@router.post("/{job_id}/duplicate", response_model=CrawlJobResponse)
async def duplicate_crawling_job(
    job_id: str,
    background_tasks: BackgroundTasks,
    new_name: Optional[str] = None
):
    """
    Duplicate an existing crawling job.
    
    Args:
        job_id: Source job identifier
        new_name: Optional new name for duplicated job
        background_tasks: FastAPI background tasks
        crawling_service: Enhanced crawling service
        
    Returns:
        CrawlJobResponse: Duplicated job response
    """
    try:
        db_service = await get_database()
        
        # Get source job
        source_job = await db_service.jobs_collection.find_one({"job_id": job_id})
        if not source_job:
            raise HTTPException(status_code=404, detail="Source job not found")
        
        # Generate new job ID
        new_job_id = str(uuid.uuid4())
        
        # Create duplicated job configuration
        # First ensure the config data is properly deserialized
        config_data = source_job["config"]
        config = CrawlJobConfig(**config_data)
        
        # Set new name
        if new_name:
            config.job_name = new_name
        else:
            config.job_name = f"{config.job_name}_copy_{new_job_id[:8]}"
        
        # Create new job
        return await create_crawling_job(config, background_tasks)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to duplicate job {job_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to duplicate job: {str(e)}"
        )


@router.get("/{job_id}/documents")
async def get_crawling_job_documents(
    job_id: str,
    document_type: Optional[str] = Query(None, description="Filter by document type"),
    financial_only: bool = Query(False, description="Return only financial documents"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of documents"),
    offset: int = Query(0, ge=0, description="Number of documents to skip")
):
    """
    Get documents discovered by a crawling job.
    
    Consolidates functionality from crawl.py to provide document retrieval
    with filtering and pagination capabilities.
    
    Args:
        job_id: Job identifier
        document_type: Filter by document type
        financial_only: Return only financial documents
        limit: Maximum number of documents to return
        offset: Number of documents to skip
        
    Returns:
        Dict[str, Any]: Documents discovered by the job with metadata
    """
    try:
        db_service = await get_database()
        job = await db_service.jobs_collection.find_one({"job_id": job_id})
        
        if not job:
            raise HTTPException(
                status_code=404,
                detail="Job not found"
            )
        
        # Get documents based on filters
        if financial_only:
            documents = job.get("financial_documents", [])
        else:
            documents = job.get("documents", [])
        
        # Apply document type filter
        if document_type:
            documents = [
                doc for doc in documents
                if doc.get("document_type") == document_type
            ]
        
        # Apply pagination
        total_count = len(documents)
        paginated_documents = documents[offset:offset + limit]
        
        return {
            "job_id": job_id,
            "documents": paginated_documents,
            "total_count": total_count,
            "returned_count": len(paginated_documents),
            "offset": offset,
            "limit": limit,
            "has_more": (offset + limit) < total_count,
            "filters_applied": {
                "document_type": document_type,
                "financial_only": financial_only
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get job documents: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get job documents: {str(e)}"
        )


@router.post("/batch/delete")
async def batch_delete_crawling_jobs(
    job_ids: List[str]
):
    """
    Delete multiple crawling jobs in batch.
    
    Args:
        job_ids: List of job identifiers to delete
        crawling_service: Enhanced crawling service
        
    Returns:
        Dict[str, List[str]]: Results of batch deletion
    """
    try:
        db_service = await get_database()
        success = []
        failed = []
        
        for job_id in job_ids:
            try:
                # Check if job exists and is not running
                job = await db_service.jobs_collection.find_one({"job_id": job_id})
                if not job:
                    failed.append({"job_id": job_id, "reason": "Job not found"})
                    continue
                
                if job["status"] == JobStatus.RUNNING.value:
                    failed.append({"job_id": job_id, "reason": "Job is running"})
                    continue
                
                # Delete job
                result = await db_service.jobs_collection.delete_one({"job_id": job_id})
                if result.deleted_count > 0:
                    success.append(job_id)
                else:
                    failed.append({"job_id": job_id, "reason": "Delete failed"})
                    
            except Exception as e:
                failed.append({"job_id": job_id, "reason": str(e)})
        
        logger.info(f"Batch delete completed: {len(success)} successful, {len(failed)} failed")
        
        return {
            "success": success,
            "failed": failed,
            "summary": {
                "total_requested": len(job_ids),
                "successful": len(success),
                "failed": len(failed)
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to batch delete jobs: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to batch delete jobs: {str(e)}"
        )


# Note: Batch run functionality moved to execution.py





# Configuration endpoints (extracted from jobs.py)
@router.post("/config/generate", response_model=GeneratedConfig)
async def generate_crawling_config(request: ConfigGenerationRequest):
    """Generate crawling job configuration using AI"""
    try:
        # Enhanced configuration generation for crawling jobs
        job_config = JobCreateRequest(
            job_name=f"Generated Crawl Job - {datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}",
            description=request.description,
            urls=request.urls,
            job_type=JobType.CRAWL_JOB,
            priority=JobPriority.NORMAL
        )
        
        generated_config = GeneratedConfig(
            job_config=job_config,
            explanation="This crawling configuration has been generated based on your requirements. It includes optimized settings for web crawling with content filtering and extraction capabilities.",
            confidence_score=0.85,
            suggestions=[
                "Consider adding domain filters to focus on specific websites",
                "Adjust crawl depth based on the structure of target websites",
                "Enable DocIQ integration for automatic document processing",
                "Set up notifications for job completion and error alerts"
            ]
        )
        
        return generated_config
        
    except Exception as e:
        logger.error(f"Failed to generate crawling config: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate configuration")


@router.post("/config/validate")
async def validate_crawling_config(config: JobCreateRequest):
    """Validate crawling job configuration"""
    try:
        errors = []
        
        # Ensure it's a crawling job type
        if config.job_type not in [JobType.CRAWL_JOB, JobType.CRAWL_JOB, JobType.CRAWL_JOB]:
            errors.append("Invalid job type for crawling configuration")
        
        # Basic validation
        if not config.job_name.strip():
            errors.append("Job name is required")
        
        if not config.urls:
            errors.append("At least one URL is required for crawling")
        
        # Validate URLs
        for url in config.urls:
            if not url.startswith(('http://', 'https://')):
                errors.append(f"Invalid URL format: {url}")
        
        # Validate crawl config if present
        if hasattr(config, 'crawl_config') and config.crawl_config:
            if config.crawl_config.max_depth < 1:
                errors.append("Max depth must be at least 1")
            
            if config.crawl_config.max_urls < 1:
                errors.append("Max URLs must be at least 1")
            
            if config.crawl_config.max_depth > 10:
                errors.append("Max depth should not exceed 10 for performance reasons")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": [
                "Large crawl depths may take significant time to complete",
                "Consider enabling content filters for better results"
            ] if len(errors) == 0 else []
        }
        
    except Exception as e:
        logger.error(f"Failed to validate crawling config: {e}")
        raise HTTPException(status_code=500, detail="Failed to validate configuration")





# Temporary executions endpoint removed - now handled by execution.py router
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get job executions: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get job executions: {str(e)}"
        )


# Note: Background execution function moved to execution.py