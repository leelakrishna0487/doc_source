"""
Crawlmaster Execution API

This module handles job execution and monitoring endpoints, consolidating functionality
from crawl.py, enhanced_crawl.py, and jobs.py to provide unified execution control.

Features:
- Complete job execution lifecycle (start, stop, pause, resume, cancel)
- Real-time execution status and progress monitoring
- Execution logs and results retrieval
- Health checks and service monitoring
- Test and debugging endpoints

URL Structure:
- POST   /api/crawlmaster/jobs/{job_id}/run                          # Run/Execute job
- POST   /api/crawlmaster/jobs/{job_id}/stop                         # Stop execution
- POST   /api/crawlmaster/jobs/{job_id}/pause                        # Pause execution
- POST   /api/crawlmaster/jobs/{job_id}/resume                       # Resume execution
- POST   /api/crawlmaster/jobs/{job_id}/cancel                       # Cancel execution
- GET    /api/crawlmaster/jobs/{job_id}/status                       # Get execution status
- GET    /api/crawlmaster/jobs/{job_id}/progress                     # Get execution progress
- GET    /api/crawlmaster/jobs/{job_id}/logs                         # Get execution logs
- GET    /api/crawlmaster/jobs/{job_id}/results                      # Get execution results
- GET    /api/crawlmaster/jobs/{job_id}/executions                   # Get execution history
- GET    /api/crawlmaster/jobs/{job_id}/executions/{exec_id}         # Get specific execution
- GET    /api/crawlmaster/jobs/{job_id}/executions/{exec_id}/progress # Get execution progress
- POST   /api/crawlmaster/jobs/{job_id}/executions/{exec_id}/cancel  # Cancel execution
- POST   /api/crawlmaster/jobs/batch/run                             # Batch run jobs
- GET    /api/crawlmaster/health                                     # Service health check
- GET    /api/crawlmaster/metrics                                    # Service metrics
- POST   /api/crawlmaster/test/document-detection                    # Test document detection
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Query
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from app.models.pydantic.api_models import JobSummary, SystemHealthMetrics, PaginatedResponse, APIResponse
from app.models.pydantic.job_models import (
    JobStatus, JobPriority, JobType, JobExecution, ExecutionProgress, ExecutionResults
)
from app.models.pydantic.integration_models import (
    CrawlJobConfig, IntegrationJobStatus
)
from app.services.crawling_service import EnhancedCrawlingService
from app.services.database import get_database
from app.utils.logger import get_logger
logger = get_logger(__name__)

import inspect
logger.info(f"[DIAG-IMPORT] execute_crawl_job signature: {inspect.signature(EnhancedCrawlingService.execute_crawl_job)}")
logger.info(f"[DIAG-IMPORT] execute_crawl_job repr: {EnhancedCrawlingService.execute_crawl_job}")
import inspect
logger.info(f"[DIAG-IMPORT] execute_crawl_job signature: {inspect.signature(EnhancedCrawlingService.execute_crawl_job)}")
logger.info(f"[DIAG-IMPORT] execute_crawl_job repr: {EnhancedCrawlingService.execute_crawl_job}")

router = APIRouter(prefix="/crawlmaster", tags=["crawlmaster-execution"])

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
    logger.info(f"[DIAG-RUNTIME] Returning crawling_service instance of type: {type(_crawling_service)}")
    return _crawling_service


@router.post("/jobs/{job_id}/run", response_model=JobExecution)
async def run_crawling_job(
    job_id: str,
    background_tasks: BackgroundTasks,
    crawling_service: EnhancedCrawlingService = Depends(get_crawling_service)
):
    logger.info(f"[DIAG-RUNTIME] Adding background task with crawling_service type: {type(crawling_service)}")
    """
    Run/execute a crawling job.
    
    Consolidates execution logic from jobs.py with enhanced error handling
    and status tracking from crawl.py and enhanced_crawl.py.
    
    Args:
        job_id: Job identifier
        background_tasks: FastAPI background tasks
        crawling_service: Enhanced crawling service
        
    Returns:
        JobExecution: Execution tracking information
    """
    try:
        db = await get_database()
        
        # Check if job exists
        job = await db.jobs_collection.find_one({"job_id": job_id})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Check if job is already running
        if job["status"] == JobStatus.RUNNING.value:
            raise HTTPException(status_code=400, detail="Job is already running")
        
        # Check if job can be executed
        if job["status"] in [JobStatus.COMPLETED.value, JobStatus.CANCELLED.value]:
            # Reset job status for re-execution
            await db.jobs_collection.update_one(
                {"job_id": job_id},
                {
                    "$set": {
                        "status": JobStatus.PENDING.value,
                        "updated_at": datetime.utcnow(),
                        "progress_percentage": 0.0,
                        "documents_processed": 0,
                        "documents_failed": 0,
                        "error_message": None
                    }
                }
            )
        
        # Always pass both job_type and crawl_type to CrawlJobConfig
        config_dict = job["config"].copy()
        config_dict["job_type"] = job.get("crawl_type") or job.get("job_type")
        config_dict["crawl_type"] = job.get("crawl_type")

        # Defensive: ensure crawl_type is present
        if not config_dict["crawl_type"]:
            raise HTTPException(status_code=422, detail="crawl_type is required to run crawl jobs")

        # Validate config before mutating DB
        config = CrawlJobConfig(**config_dict)

        # Create execution record
        execution_id = f"exec_{job_id}_{int(datetime.utcnow().timestamp())}"
        execution = JobExecution(
            execution_id=execution_id,
            job_id=job_id,
            started_at=datetime.utcnow(),
            status=JobStatus.PENDING,
            progress=ExecutionProgress()
        )

        # Store execution record
        await db.executions_collection.insert_one(execution.dict())

        # Update job status to running
        await db.jobs_collection.update_one(
            {"job_id": job_id},
            {
                "$set": {
                    "status": JobStatus.RUNNING.value,
                    "updated_at": datetime.utcnow(),
                    "current_execution_id": execution_id
                }
            }
        )

        # Start execution in background
        background_tasks.add_task(
            _execute_crawl_job_with_tracking,
            crawling_service,
            config,
            job_id,
            execution_id
        )
        
        logger.info(f"Started execution {execution_id} for job {job_id}")
        
        return execution
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to execute job {job_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start job execution: {str(e)}"
        )


@router.post("/jobs/{job_id}/stop")
async def stop_crawling_job(
    job_id: str,
    crawling_service: EnhancedCrawlingService = Depends(get_crawling_service)
):
    """
    Stop execution of a crawling job.
    
    Consolidates stop logic from jobs.py with enhanced status tracking.
    
    Args:
        job_id: Job identifier
        crawling_service: Enhanced crawling service
        
    Returns:
        Dict[str, str]: Stop confirmation
    """
    try:
        db = await get_database()
        
        # Check if job exists
        job = await db.jobs_collection.find_one({"job_id": job_id})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        if job["status"] != JobStatus.RUNNING.value:
            raise HTTPException(status_code=400, detail="Job is not running")
        
        # Update job status
        await db.jobs_collection.update_one(
            {"job_id": job_id},
            {
                "$set": {
                    "status": JobStatus.CANCELLED.value,
                    "updated_at": datetime.utcnow(),
                    "completed_at": datetime.utcnow()
                }
            }
        )
        
        # Update current execution status
        current_execution_id = job.get("current_execution_id")
        if current_execution_id:
            await db.executions_collection.update_one(
                {"execution_id": current_execution_id},
                {
                    "$set": {
                        "status": JobStatus.CANCELLED.value,
                        "completed_at": datetime.utcnow()
                    }
                }
            )
        
        logger.info(f"Stopped crawling job: {job_id}")
        
        return {
            "status": "success",
            "message": "Job stopped successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to stop job {job_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to stop job: {str(e)}"
        )

@router.get("/jobs/{job_id}/status", response_model=IntegrationJobStatus)
async def get_crawling_job_status(
    job_id: str,
    crawling_service: EnhancedCrawlingService = Depends(get_crawling_service)
):
    """
    Get detailed execution status of a crawling job.
    
    Consolidates status retrieval from crawl.py and enhanced_crawl.py
    with comprehensive progress information.
    
    Args:
        job_id: Job identifier
        crawling_service: Enhanced crawling service
        
    Returns:
        IntegrationJobStatus: Detailed job status with progress
    """
    try:
        # Get job status from service
        job_status = await crawling_service.get_job_status(job_id)
        
        if not job_status:
            raise HTTPException(
                status_code=404,
                detail="Job not found"
            )
        
        # Calculate progress percentage
        total_documents = job_status.get('documents_discovered', 0)
        processed_documents = job_status.get('documents_processed', 0)
        failed_documents = job_status.get('documents_failed', 0)
        progress = (processed_documents / total_documents * 100) if total_documents > 0 else 0
        
        # Create comprehensive status response
        status_response = IntegrationJobStatus(
            integration_job_id=job_id,
            overall_status=job_status.get('status', 'unknown'),
            crawl_job_status=job_status.get('status', 'unknown'),
            dociq_workflow_status=job_status.get('dociq_status', 'not_started'),
            progress_percentage=progress,
            documents_discovered=total_documents,
            documents_processed=processed_documents,
            documents_failed=failed_documents,
            started_at=job_status.get('created_at'),
            completed_at=job_status.get('completed_at'),
            error_message=job_status.get('error_message')
        )
        
        return status_response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get job status: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get job status: {str(e)}"
        )


@router.get("/jobs/{job_id}/progress", response_model=ExecutionProgress)
async def get_crawling_job_progress(
    job_id: str,
    crawling_service: EnhancedCrawlingService = Depends(get_crawling_service)
):
    """
    Get real-time execution progress of a crawling job.
    
    Args:
        job_id: Job identifier
        crawling_service: Enhanced crawling service
        
    Returns:
        ExecutionProgress: Real-time progress information
    """
    try:
        db = await get_database()
        
        # Get current execution
        job = await db.jobs_collection.find_one({"job_id": job_id})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        current_execution_id = job.get("current_execution_id")
        if not current_execution_id:
            # Return basic progress from job document
            return ExecutionProgress(
                urls_discovered=job.get("documents_discovered", 0),
                urls_processed=job.get("documents_processed", 0),
                percentage=job.get("progress_percentage", 0.0) * 100
            )
        
        # Get detailed execution progress
        execution = await db.executions_collection.find_one({"execution_id": current_execution_id})
        if not execution:
            raise HTTPException(status_code=404, detail="Execution not found")
        
        return ExecutionProgress(**execution.get("progress", {}))
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get job progress: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get job progress: {str(e)}"
        )


@router.get("/jobs/{job_id}/logs")
async def get_crawling_job_logs(
    job_id: str,
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of log entries"),
    offset: int = Query(0, ge=0, description="Number of log entries to skip"),
    level: Optional[str] = Query(None, description="Filter by log level (DEBUG, INFO, WARNING, ERROR)")
):
    """
    Get execution logs for a crawling job.
    
    Args:
        job_id: Job identifier
        limit: Maximum number of log entries to return
        offset: Number of log entries to skip
        level: Filter by log level
        
    Returns:
        Dict[str, Any]: Job execution logs
    """
    try:
        db = await get_database()
        
        # Check if job exists
        job = await db.jobs_collection.find_one({"job_id": job_id})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Build query filter for logs
        log_filter = {"job_id": job_id}
        if level:
            log_filter["level"] = level.upper()
        
        # Get total count
        total_count = await db.job_logs.count_documents(log_filter)
        
        # Get logs with pagination
        cursor = db.job_logs.find(log_filter).skip(offset).limit(limit).sort("timestamp", -1)
        logs = await cursor.to_list(length=limit)
        
        # Remove MongoDB ObjectIds
        for log in logs:
            log.pop("_id", None)
        
        return {
            "job_id": job_id,
            "logs": logs,
            "total_count": total_count,
            "returned_count": len(logs),
            "offset": offset,
            "limit": limit,
            "has_more": (offset + limit) < total_count,
            "filters_applied": {
                "level": level
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get job logs: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get job logs: {str(e)}"
        )


@router.get("/jobs/{job_id}/results", response_model=ExecutionResults)
async def get_crawling_job_results(
    job_id: str,
    crawling_service: EnhancedCrawlingService = Depends(get_crawling_service)
):
    """
    Get execution results for a completed crawling job.
    
    Args:
        job_id: Job identifier
        crawling_service: Enhanced crawling service
        
    Returns:
        ExecutionResults: Job execution results
    """
    try:
        db = await get_database()
        
        # Get job
        job = await db.jobs_collection.find_one({"job_id": job_id})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Get latest execution
        execution = await db.executions_collection.find_one(
            {"job_id": job_id},
            sort=[("started_at", -1)]
        )
        
        if execution and execution.get("results"):
            return ExecutionResults(**execution["results"])
        
        # Fallback to job-level results
        documents_processed = job.get("documents_processed", 0)
        documents_failed = job.get("documents_failed", 0)
        total_documents = documents_processed + documents_failed
        
        return ExecutionResults(
            documents_extracted=documents_processed,
            processing_time_seconds=0.0,  # Not tracked at job level
            success_rate=(documents_processed / total_documents * 100) if total_documents > 0 else 0.0
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get job results: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get job results: {str(e)}"
        )


@router.get("/jobs/{job_id}/executions", response_model=APIResponse)
async def get_crawling_job_executions(
    job_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page")
):
    """Get crawling job execution history"""
    try:
        db = await get_database()
        
        # Check if job exists
        job = await db.jobs_collection.find_one({"job_id": job_id})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Get executions with pagination
        skip = (page - 1) * limit
        cursor = db.executions_collection.find({"job_id": job_id}).skip(skip).limit(limit).sort("started_at", -1)
        executions = await cursor.to_list(length=limit)

        # Get total count
        total_count = await db.executions_collection.count_documents({"job_id": job_id})

        # Convert to JobExecution models
        execution_list = []
        for exec_doc in executions:
            try:
                execution = JobExecution(
                    execution_id=exec_doc["execution_id"],
                    job_id=exec_doc["job_id"],
                    started_at=exec_doc["started_at"],
                    completed_at=exec_doc.get("completed_at"),
                    status=JobStatus(exec_doc["status"]),
                    progress=ExecutionProgress(**exec_doc.get("progress", {})),
                    results=ExecutionResults(**exec_doc.get("results", {})) if exec_doc.get("results") else None,
                    error_message=exec_doc.get("error_message")
                )
                execution_list.append(execution)
            except Exception as e:
                logger.error(f"Error converting execution {exec_doc.get('execution_id', 'unknown')}: {e}")

        # Always return 200 with empty list if no executions, as long as job exists
        paginated = PaginatedResponse.create(
            items=execution_list,
            total_count=total_count,
            page=page,
            limit=limit
        )
        return APIResponse(success=True, data=paginated.dict())
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get executions for job {job_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve job executions: {str(e)}"
        )


@router.get("/jobs/{job_id}/executions/{execution_id}", response_model=JobExecution)
async def get_crawling_job_execution(
    job_id: str,
    execution_id: str
):
    """Get specific crawling job execution details"""
    try:
        db = await get_database()
        
        # Verify job exists
        job = await db.jobs_collection.find_one({"job_id": job_id})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Get specific execution
        execution_doc = await db.executions_collection.find_one({"execution_id": execution_id, "job_id": job_id})
        if not execution_doc:
            raise HTTPException(status_code=404, detail="Execution not found")
        
        execution = JobExecution(
            execution_id=execution_doc["execution_id"],
            job_id=execution_doc["job_id"],
            started_at=execution_doc["started_at"],
            completed_at=execution_doc.get("completed_at"),
            status=JobStatus(execution_doc["status"]),
            progress=ExecutionProgress(**execution_doc.get("progress", {})),
            results=ExecutionResults(**execution_doc.get("results", {})) if execution_doc.get("results") else None,
            error_message=execution_doc.get("error_message")
        )
        
        return execution
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get execution {execution_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve execution: {str(e)}"
        )


@router.get("/jobs/{job_id}/executions/{execution_id}/progress", response_model=ExecutionProgress)
async def get_crawling_execution_progress(
    job_id: str,
    execution_id: str
):
    """Get real-time crawling execution progress"""
    try:
        db = await get_database()
        
        # Verify job exists
        job = await db.jobs_collection.find_one({"job_id": job_id})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Get execution progress
        execution = await db.executions_collection.find_one({"execution_id": execution_id, "job_id": job_id})
        if not execution:
            raise HTTPException(status_code=404, detail="Execution not found")
        
        return ExecutionProgress(**execution.get("progress", {}))
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get execution progress {execution_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve execution progress: {str(e)}"
        )


@router.post("/jobs/{job_id}/executions/{execution_id}/cancel")
async def cancel_crawling_execution(
    job_id: str,
    execution_id: str
):
    """Cancel a specific crawling execution"""
    try:
        db = await get_database()
        
        # Verify job exists
        job = await db.jobs_collection.find_one({"job_id": job_id})
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Update execution status
        result = await db.executions_collection.update_one(
            {"execution_id": execution_id, "job_id": job_id},
            {
                "$set": {
                    "status": JobStatus.CANCELLED.value,
                    "completed_at": datetime.utcnow()
                }
            }
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Execution not found")
        
        logger.info(f"Cancelled crawling execution: {execution_id}")
        return {"message": "Execution cancelled successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to cancel execution {execution_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to cancel execution: {str(e)}"
        )


@router.post("/jobs/batch/run")
async def batch_run_crawling_jobs(
    job_ids: List[str],
    background_tasks: BackgroundTasks,
    crawling_service: EnhancedCrawlingService = Depends(get_crawling_service)
):
    """
    Run multiple crawling jobs in batch.
    
    Args:
        job_ids: List of job identifiers to run
        background_tasks: FastAPI background tasks
        crawling_service: Enhanced crawling service
        
    Returns:
        Dict[str, List]: Results of batch execution
    """
    try:
        db = await get_database()
        success = []
        failed = []
        
        for job_id in job_ids:
            try:
                # Check if job exists and can be run
                job = await db.jobs_collection.find_one({"job_id": job_id})
                if not job:
                    failed.append({"job_id": job_id, "reason": "Job not found"})
                    continue
                
                if job["status"] == JobStatus.RUNNING.value:
                    failed.append({"job_id": job_id, "reason": "Job already running"})
                    continue
                
                # Create execution record
                execution_id = f"exec_{job_id}_{int(datetime.utcnow().timestamp())}"
                execution = JobExecution(
                    execution_id=execution_id,
                    job_id=job_id,
                    started_at=datetime.utcnow(),
                    status=JobStatus.PENDING,
                    progress=ExecutionProgress()
                )
                
                # Store execution record
                await db.executions_collection.insert_one(execution.dict())
                
                # Update job status to running
                await db.jobs_collection.update_one(
                    {"job_id": job_id},
                    {
                        "$set": {
                            "status": JobStatus.RUNNING.value,
                            "updated_at": datetime.utcnow(),
                            "current_execution_id": execution_id
                        }
                    }
                )
                
                # Start job in background
                config = CrawlJobConfig(**job["config"])
                background_tasks.add_task(
                    _execute_crawl_job_with_tracking,
                    crawling_service,
                    config,
                    job_id,
                    execution_id
                )
                
                success.append(job_id)
                
            except Exception as e:
                failed.append({"job_id": job_id, "reason": str(e)})
        
        logger.info(f"Batch run completed: {len(success)} successful, {len(failed)} failed")
        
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
        logger.error(f"Failed to batch run jobs: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to batch run jobs: {str(e)}"
        )


async def _execute_crawl_job_with_tracking(
    crawling_service: EnhancedCrawlingService,
    config: CrawlJobConfig,
    job_id: str,
    execution_id: str
) -> None:
    """
    Execute crawl job in background with execution tracking.
    
    Args:
        crawling_service: Enhanced crawling service
        config: Crawling job configuration
        job_id: Job identifier
        execution_id: Execution identifier
    """
    try:
        logger.info(f"Starting execution {execution_id} for job {job_id}")
        
        db = await get_database()
        
        # Update execution status to running
        await db.executions_collection.update_one(
            {"execution_id": execution_id},
            {
                "$set": {
                    "status": JobStatus.RUNNING.value,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        # Diagnostic logging before calling execute_crawl_job
        logger.info(f"[DIAG] _execute_crawl_job_with_tracking args: crawling_service={{crawling_service}}, config={{config}}, job_id={{job_id}}, execution_id={{execution_id}}")
        logger.info(f"[DIAG] Type of crawling_service: {{type(crawling_service)}}")
        logger.info(f"[DIAG] execute_crawl_job attribute: {{getattr(crawling_service, 'execute_crawl_job', None)}}")
        logger.info(f"[DIAG] execute_crawl_job callable: {{callable(getattr(crawling_service, 'execute_crawl_job', None))}}")
        
        # Execute the crawl job
        start_time = datetime.utcnow()
        result = await crawling_service.execute_crawl_job(config, job_id)
        end_time = datetime.utcnow()
        processing_time_seconds = (end_time - start_time).total_seconds()
        
        # Update job and execution with results
        if result.status == JobStatus.COMPLETED:
            # Update job
            await db.jobs_collection.update_one(
                {"job_id": job_id},
                {
                    "$set": {
                        "status": JobStatus.COMPLETED.value,
                        "completed_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow(),
                        "documents_discovered": len(result.documents_discovered),
                        "documents_processed": len(result.financial_documents),
                        "progress_percentage": 1.0,
                        "documents": result.documents_discovered,
                        "financial_documents": result.financial_documents
                    }
                }
            )
            
            # Update execution
            execution_results = ExecutionResults(
                documents_extracted=len(result.financial_documents),
                processing_time_seconds=processing_time_seconds,
                success_rate=100.0 if len(result.documents_discovered) > 0 else 0.0
            )
            
            await db.executions_collection.update_one(
                {"execution_id": execution_id},
                {
                    "$set": {
                        "status": JobStatus.COMPLETED.value,
                        "completed_at": datetime.utcnow(),
                        "results": execution_results.dict(),
                        "progress": ExecutionProgress(
                            urls_discovered=len(result.documents_discovered),
                            urls_processed=len(result.financial_documents),
                            percentage=100.0
                        ).dict()
                    }
                }
            )
            
            logger.info(
                f"Execution {execution_id} completed successfully: "
                f"{len(result.documents_discovered)} documents, "
                f"{len(result.financial_documents)} financial documents"
            )
        else:
            # Update job with failure
            await db.jobs_collection.update_one(
                {"job_id": job_id},
                {
                    "$set": {
                        "status": JobStatus.FAILED.value,
                        "completed_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow(),
                        "error_message": result.error_message
                    }
                }
            )
            
            # Update execution with failure
            await db.executions_collection.update_one(
                {"execution_id": execution_id},
                {
                    "$set": {
                        "status": JobStatus.FAILED.value,
                        "completed_at": datetime.utcnow(),
                        "error_message": result.error_message
                    }
                }
            )
            
            logger.error(f"Execution {execution_id} failed: {result.error_message}")
        
    except Exception as e:
        logger.error(f"Background execution {execution_id} failed: {e}")
        
        # Update job and execution status to failed
        try:
            db = await get_database()
            
            await db.jobs_collection.update_one(
                {"job_id": job_id},
                {
                    "$set": {
                        "status": JobStatus.FAILED.value,
                        "completed_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow(),
                        "error_message": str(e)
                    }
                }
            )
            
            await db.executions_collection.update_one(
                {"execution_id": execution_id},
                {
                    "$set": {
                        "status": JobStatus.FAILED.value,
                        "completed_at": datetime.utcnow(),
                        "error_message": str(e)
                    }
                }
            )
        except Exception as db_error:
            logger.error(f"Failed to update status after execution error: {db_error}")


@router.get("/health", response_model=SystemHealthMetrics)
async def get_crawling_service_health(
    crawling_service: EnhancedCrawlingService = Depends(get_crawling_service)
):
    """
    Get health status of the crawling service.
    
    Consolidates health check functionality from crawl.py and enhanced_crawl.py
    with comprehensive system metrics.
    
    Args:
        crawling_service: Enhanced crawling service
        
    Returns:
        SystemHealthMetrics: Comprehensive health status
    """
    try:
        # Get basic health status from service
        health_status = await crawling_service.health_check()
        
        # Get additional system metrics
        db = await get_database()
        
        # Count active jobs
        active_jobs = await db.crawl_jobs.count_documents({
            "status": {"$in": [JobStatus.RUNNING.value, JobStatus.PENDING.value]}
        })
        
        # Count queued jobs
        queued_jobs = await db.crawl_jobs.count_documents({
            "status": JobStatus.PENDING.value
        })
        
        # Count failed jobs (last 24 hours)
        from datetime import timedelta
        yesterday = datetime.utcnow() - timedelta(days=1)
        failed_jobs = await db.crawl_jobs.count_documents({
            "status": JobStatus.FAILED.value,
            "updated_at": {"$gte": yesterday}
        })
        
        # Create comprehensive health metrics
        health_metrics = SystemHealthMetrics(
            overall_status=health_status.get("status", "unknown"),
            timestamp=datetime.utcnow(),
            active_jobs=active_jobs,
            queued_jobs=queued_jobs,
            failed_jobs=failed_jobs,
            system_load=health_status.get("system_load", 0.0),
            memory_usage_percent=health_status.get("memory_usage_percent", 0.0),
            disk_usage_percent=health_status.get("disk_usage_percent", 0.0),
            database_status=health_status.get("database_status", "unknown"),
            service_status=health_status.get("service_status", {})
        )
        
        return health_metrics
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Health check failed: {str(e)}"
        )


@router.get("/metrics")
async def get_crawling_metrics():
    """
    Get crawling service metrics.
    
    Consolidates metrics functionality from enhanced_crawl.py with
    additional performance and usage metrics.
    
    Returns:
        Dict[str, Any]: Service metrics and statistics
    """
    try:
        db = await get_database()
        
        # Get job statistics
        total_jobs = await db.crawl_jobs.count_documents({})
        completed_jobs = await db.crawl_jobs.count_documents({"status": JobStatus.COMPLETED.value})
        failed_jobs = await db.crawl_jobs.count_documents({"status": JobStatus.FAILED.value})
        running_jobs = await db.crawl_jobs.count_documents({"status": JobStatus.RUNNING.value})
        
        # Get document statistics
        pipeline = [
            {"$group": {
                "_id": None,
                "total_documents": {"$sum": "$documents_discovered"},
                "total_processed": {"$sum": "$documents_processed"},
                "total_failed": {"$sum": "$documents_failed"}
            }}
        ]
        
        doc_stats = await db.crawl_jobs.aggregate(pipeline).to_list(1)
        doc_stats = doc_stats[0] if doc_stats else {}
        
        # Calculate success rates
        job_success_rate = (completed_jobs / total_jobs * 100) if total_jobs > 0 else 0
        doc_success_rate = (
            doc_stats.get("total_processed", 0) / 
            (doc_stats.get("total_processed", 0) + doc_stats.get("total_failed", 0)) * 100
        ) if (doc_stats.get("total_processed", 0) + doc_stats.get("total_failed", 0)) > 0 else 0
        
        metrics = {
            "job_statistics": {
                "total_jobs": total_jobs,
                "completed_jobs": completed_jobs,
                "failed_jobs": failed_jobs,
                "running_jobs": running_jobs,
                "job_success_rate": job_success_rate
            },
            "document_statistics": {
                "total_documents_discovered": doc_stats.get("total_documents", 0),
                "total_documents_processed": doc_stats.get("total_processed", 0),
                "total_documents_failed": doc_stats.get("total_failed", 0),
                "document_success_rate": doc_success_rate
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return metrics
        
    except Exception as e:
        logger.error(f"Failed to get metrics: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get metrics: {str(e)}"
        )


@router.post("/test/document-detection")
async def test_document_detection(
    documents: List[Dict[str, Any]],
    crawling_service: EnhancedCrawlingService = Depends(get_crawling_service)
):
    """
    Test document type detection and confidence scoring.
    
    Consolidates test functionality from enhanced_crawl.py for debugging
    and validation of document detection algorithms.
    
    Args:
        documents: List of documents to analyze
        crawling_service: Enhanced crawling service
        
    Returns:
        Dict[str, Any]: Analysis results for each document
    """
    try:
        results = []
        
        for doc in documents:
            try:
                # Detect document type
                doc_type = await crawling_service._detect_financial_document_type(doc)
                
                # Calculate confidence score
                confidence = await crawling_service._calculate_confidence_score(doc)
                
                result = {
                    "document": {
                        "title": doc.get('title', ''),
                        "url": doc.get('source_url', ''),
                        "content_preview": doc.get('html_content', '')[:200] + "..."
                    },
                    "detected_type": doc_type.value if hasattr(doc_type, 'value') else str(doc_type),
                    "confidence_score": confidence,
                    "is_financial": confidence > 0.5,
                    "analysis_timestamp": datetime.utcnow().isoformat()
                }
                
                results.append(result)
                
            except Exception as doc_error:
                logger.error(f"Failed to analyze document: {doc_error}")
                results.append({
                    "document": {
                        "title": doc.get('title', ''),
                        "url": doc.get('source_url', ''),
                        "content_preview": "Error analyzing document"
                    },
                    "error": str(doc_error),
                    "analysis_timestamp": datetime.utcnow().isoformat()
                })
        
        return {
            "results": results,
            "summary": {
                "total_documents": len(documents),
                "successful_analyses": len([r for r in results if "error" not in r]),
                "failed_analyses": len([r for r in results if "error" in r]),
                "financial_documents": len([r for r in results if r.get("is_financial", False)]),
                "analysis_timestamp": datetime.utcnow().isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Document detection test failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Document detection test failed: {str(e)}"
        )

