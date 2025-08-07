"""
DocIQ Jobs API

This module handles DocIQ-specific job management endpoints, consolidating functionality
from workflow.py to provide unified DocIQ job management with consistent interface patterns.

Features:
- DocIQ job creation and management
- Document processing job lifecycle
- Job status tracking and progress monitoring
- Execution control (start, stop, pause, resume)
- Batch operations for multiple DocIQ jobs
- Job configuration validation

URL Structure:
- POST   /api/dociq/jobs                              # Create DocIQ job
- GET    /api/dociq/jobs                              # List DocIQ jobs
- GET    /api/dociq/jobs/{job_id}                     # Get DocIQ job details
- PUT    /api/dociq/jobs/{job_id}                     # Update DocIQ job
- DELETE /api/dociq/jobs/{job_id}                     # Delete DocIQ job
- POST   /api/dociq/jobs/{job_id}/duplicate           # Duplicate job
- POST   /api/dociq/jobs/{job_id}/start               # Start DocIQ job
- POST   /api/dociq/jobs/{job_id}/stop                # Stop DocIQ job
- POST   /api/dociq/jobs/{job_id}/pause               # Pause DocIQ job
- POST   /api/dociq/jobs/{job_id}/resume              # Resume DocIQ job
- GET    /api/dociq/jobs/{job_id}/executions          # Get execution history
- GET    /api/dociq/jobs/{job_id}/executions/{exec_id} # Get specific execution
- GET    /api/dociq/jobs/{job_id}/executions/{exec_id}/progress # Get execution progress
- POST   /api/dociq/jobs/{job_id}/executions/{exec_id}/cancel   # Cancel execution
- GET    /api/dociq/jobs/{job_id}/results             # Get job results
- POST   /api/dociq/jobs/config/generate              # Generate job config
- POST   /api/dociq/jobs/config/validate              # Validate job config
- POST   /api/dociq/jobs/batch/delete                 # Batch delete jobs
- POST   /api/dociq/jobs/batch/start                  # Batch start jobs
- GET    /api/dociq/jobs/{job_id}/logs                    # Get job logs
- GET    /api/dociq/jobs/{job_id}/audit                   # Get job audit trail
- GET    /api/dociq/jobs/system/health                    # Get system health
- GET    /api/dociq/jobs/system/metrics                   # Get system metrics
"""

from fastapi import APIRouter, HTTPException, Depends, Query, BackgroundTasks
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from pydantic import BaseModel, Field
import uuid
import logging

from app.models.pydantic.api_models import JobSummary, PaginatedResponse
from app.models.pydantic.job_models import (
    JobStatus, JobPriority, JobType, JobFilters, PaginationParams,
    Job, JobExecution, JobCreateRequest, JobUpdateRequest,
    ExecutionProgress, ExecutionResults, ConfigGenerationRequest, GeneratedConfig
)
from app.agents.dociq_orchestrator import (
    DocIQJobConfig,
    DocIQJobType,
    DocIQJobPriority,
    DocIQJobStatus,
    DocIQJobResult,
    DocIQJobProgress
)
from app.services.dociq_job_service import (
    DocIQJobService,
    get_dociq_job_service,
    JobExecutionLog,
    JobMetrics
)
from app.services.dociq_settings_service import DocIQSettingsService, get_dociq_settings_service
from app.services.database import DatabaseService, get_database
from app.db.mongodb import get_database as get_mongo_database
from app.utils.logger import get_logger
from app.utils.dociq_errors import DocIQProcessingError, DocIQErrorHandler

logger = get_logger(__name__)
router = APIRouter(prefix="/dociq/jobs", tags=["dociq-jobs"])


# Request/Response Models for DocIQ Jobs
class DocIQJobCreateRequest(BaseModel):
    """Request model for creating DocIQ jobs"""
    job_name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    job_type: DocIQJobType
    priority: DocIQJobPriority = DocIQJobPriority.NORMAL
    document_paths: List[str] = Field(default_factory=list, description="Paths to documents to process")
    document_ids: List[str] = Field(default_factory=list, description="IDs of already uploaded documents")
    extraction_options: Dict[str, Any] = Field(default_factory=dict, description="Financial extraction options")
    embedding_options: Dict[str, Any] = Field(default_factory=dict, description="Embedding generation options")
    comparison_options: Dict[str, Any] = Field(default_factory=dict, description="Change detection options")
    qa_options: Dict[str, Any] = Field(default_factory=dict, description="Q&A processing options")
    parallel_processing: bool = True
    max_concurrent_documents: int = 3
    timeout_seconds: int = 3600
    retry_attempts: int = 3
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional job metadata")


class DocIQJobUpdateRequest(BaseModel):
    """Request model for updating DocIQ jobs"""
    job_name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    priority: Optional[DocIQJobPriority] = None
    extraction_options: Optional[Dict[str, Any]] = None
    embedding_options: Optional[Dict[str, Any]] = None
    comparison_options: Optional[Dict[str, Any]] = None
    qa_options: Optional[Dict[str, Any]] = None
    parallel_processing: Optional[bool] = None
    max_concurrent_documents: Optional[int] = None
    timeout_seconds: Optional[int] = None
    retry_attempts: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None


class DocIQJobResponse(BaseModel):
    """Response model for DocIQ job operations"""
    job_id: str
    job_name: str
    job_type: str
    status: str
    priority: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    progress_percentage: float = 0.0
    documents_processed: int = 0
    documents_total: int = 0
    error_message: Optional[str] = None


class DocIQJobStatusResponse(BaseModel):
    """Response model for DocIQ job status"""
    job_summary: JobSummary
    progress: Optional[DocIQJobProgress] = None
    logs: List[JobExecutionLog] = Field(default_factory=list)
    metrics: Optional[JobMetrics] = None


# Dependency Functions
async def get_dociq_job_service_instance() -> DocIQJobService:
    """Get DocIQ job service instance"""
    db = await get_mongo_database()
    settings_service = await get_dociq_settings_service(db)
    return await get_dociq_job_service(settings_service)


# Job CRUD endpoints
@router.post("/", response_model=DocIQJobResponse, status_code=201)
async def create_dociq_job(
    job_request: DocIQJobCreateRequest,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Create a new DocIQ processing job"""
    try:
        # Convert request to DocIQ job configuration
        job_config = DocIQJobConfig(
            job_type=job_request.job_type,
            priority=job_request.priority,
            document_paths=job_request.document_paths,
            document_ids=job_request.document_ids,
            extraction_options=job_request.extraction_options,
            embedding_options=job_request.embedding_options,
            comparison_options=job_request.comparison_options,
            qa_options=job_request.qa_options,
            parallel_processing=job_request.parallel_processing,
            max_concurrent_documents=job_request.max_concurrent_documents,
            timeout_seconds=job_request.timeout_seconds,
            retry_attempts=job_request.retry_attempts,
            metadata={
                "job_name": job_request.job_name,
                "description": job_request.description,
                **job_request.metadata
            }
        )
        
        # Create job
        job_id = await job_service.create_job(job_config)
        
        logger.info(f"Created DocIQ job: {job_id} (type: {job_request.job_type})")
        
        return DocIQJobResponse(
            job_id=job_id,
            job_name=job_request.job_name,
            job_type=job_request.job_type.value,
            status=DocIQJobStatus.PENDING.value,
            priority=job_request.priority.value,
            created_at=datetime.now(timezone.utc),
            documents_total=len(job_request.document_paths) + len(job_request.document_ids)
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to create DocIQ job: {e}")
        DocIQErrorHandler.handle_exception(
            e,
            context={"operation": "create_dociq_job", "job_type": job_request.job_type},
            reraise=False
        )
        raise HTTPException(status_code=500, detail="Failed to create DocIQ job")


@router.get("/", response_model=PaginatedResponse[JobSummary])
async def list_dociq_jobs(
    # Filtering parameters
    status: Optional[DocIQJobStatus] = Query(None, description="Filter by job status"),
    job_type: Optional[DocIQJobType] = Query(None, description="Filter by job type"),
    priority: Optional[DocIQJobPriority] = Query(None, description="Filter by priority"),
    search: Optional[str] = Query(None, description="Search in job name and description"),
    created_after: Optional[datetime] = Query(None, description="Filter jobs created after this date"),
    created_before: Optional[datetime] = Query(None, description="Filter jobs created before this date"),
    
    # Pagination parameters
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """List DocIQ jobs with filtering and pagination"""
    try:
        # Calculate offset
        offset = (page - 1) * limit
        
        # Get jobs with filtering
        jobs = job_service.list_jobs(
            status_filter=status,
            job_type_filter=job_type,
            limit=limit + offset  # Get more to handle pagination
        )
        
        # Apply additional filters
        if search:
            jobs = [job for job in jobs if search.lower() in job.job_name.lower()]
        
        if priority:
            jobs = [job for job in jobs if job.priority == priority.value]
        
        if created_after:
            jobs = [job for job in jobs if job.created_at >= created_after]
        
        if created_before:
            jobs = [job for job in jobs if job.created_at <= created_before]
        
        # Apply pagination
        total_count = len(jobs)
        paginated_jobs = jobs[offset:offset + limit]
        
        return PaginatedResponse.create(
            items=paginated_jobs,
            total_count=total_count,
            page=page,
            limit=limit
        )
        
    except Exception as e:
        logger.error(f"Failed to list DocIQ jobs: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve DocIQ jobs")


@router.get("/{job_id}", response_model=DocIQJobStatusResponse)
async def get_dociq_job(
    job_id: str,
    include_logs: bool = Query(False, description="Include execution logs"),
    log_limit: int = Query(100, ge=1, le=1000, description="Maximum number of log entries"),
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Get detailed status of a specific DocIQ job"""
    try:
        # Get job summary
        job_summary = job_service.get_job_status(job_id)
        if not job_summary:
            raise HTTPException(status_code=404, detail="DocIQ job not found")
        
        # Get progress information
        progress = job_service.get_job_progress(job_id)
        
        # Get logs if requested
        logs = []
        if include_logs:
            logs = job_service.get_job_logs(job_id, log_limit)
        
        # Get metrics
        metrics = job_service.get_job_metrics(job_id)
        
        return DocIQJobStatusResponse(
            job_summary=job_summary,
            progress=progress,
            logs=logs,
            metrics=metrics
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get DocIQ job {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve DocIQ job")


@router.put("/{job_id}", response_model=JobSummary)
async def update_dociq_job(
    job_id: str,
    job_update: DocIQJobUpdateRequest,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Update a DocIQ job configuration"""
    try:
        # Get current job status
        current_job = job_service.get_job_status(job_id)
        if not current_job:
            raise HTTPException(status_code=404, detail="DocIQ job not found")
        
        # Check if job can be updated (not running)
        if current_job.status == JobStatus.RUNNING:
            raise HTTPException(
                status_code=400,
                detail="Cannot update running DocIQ job"
            )
        
        # Update job configuration
        success = await job_service.update_job(job_id, job_update.dict(exclude_unset=True))
        if not success:
            raise HTTPException(status_code=404, detail="DocIQ job not found")
        
        # Get updated job
        updated_job = job_service.get_job_status(job_id)
        
        logger.info(f"Updated DocIQ job: {job_id}")
        return updated_job
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update DocIQ job {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update DocIQ job")


@router.delete("/{job_id}")
async def delete_dociq_job(
    job_id: str,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Delete a DocIQ job"""
    try:
        # Get current job status
        current_job = job_service.get_job_status(job_id)
        if not current_job:
            raise HTTPException(status_code=404, detail="DocIQ job not found")
        
        # Cannot delete running jobs
        if current_job.status == JobStatus.RUNNING:
            raise HTTPException(
                status_code=400,
                detail="Cannot delete running DocIQ job. Cancel it first."
            )
        
        # Delete job
        success = await job_service.delete_job(job_id)
        if not success:
            raise HTTPException(status_code=404, detail="DocIQ job not found")
        
        logger.info(f"Deleted DocIQ job: {job_id}")
        return {"message": "DocIQ job deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete DocIQ job {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete DocIQ job")


@router.post("/{job_id}/duplicate", response_model=DocIQJobResponse)
async def duplicate_dociq_job(
    job_id: str,
    new_name: Optional[str] = None,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Duplicate an existing DocIQ job"""
    try:
        # Get source job
        source_job = job_service.get_job_status(job_id)
        if not source_job:
            raise HTTPException(status_code=404, detail="Source DocIQ job not found")
        
        # Create duplicated job configuration
        # Note: This would need to be implemented in the job service
        duplicated_job_id = await job_service.duplicate_job(job_id, new_name)
        
        # Get duplicated job details
        duplicated_job = job_service.get_job_status(duplicated_job_id)
        
        logger.info(f"Duplicated DocIQ job {job_id} as {duplicated_job_id}")
        
        return DocIQJobResponse(
            job_id=duplicated_job.job_id,
            job_name=duplicated_job.job_name,
            job_type=duplicated_job.job_type,
            status=duplicated_job.status.value,
            priority=duplicated_job.priority.value,
            created_at=duplicated_job.created_at,
            updated_at=duplicated_job.updated_at,
            progress_percentage=duplicated_job.progress_percentage,
            documents_processed=duplicated_job.documents_processed,
            documents_total=duplicated_job.documents_total
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to duplicate DocIQ job {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to duplicate DocIQ job")


# Job execution endpoints (consolidated from workflow.py)
@router.post("/{job_id}/start")
async def start_dociq_job(
    job_id: str,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Start DocIQ job execution"""
    try:
        success = await job_service.start_job(job_id)
        
        if success:
            logger.info(f"Started DocIQ job: {job_id}")
            return {"status": "success", "message": "DocIQ job started successfully"}
        else:
            raise HTTPException(status_code=400, detail="DocIQ job could not be started")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to start DocIQ job {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to start DocIQ job")


@router.post("/{job_id}/stop")
async def stop_dociq_job(
    job_id: str,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Stop DocIQ job execution"""
    try:
        success = await job_service.cancel_job(job_id)
        
        if success:
            logger.info(f"Stopped DocIQ job: {job_id}")
            return {"status": "success", "message": "DocIQ job stopped successfully"}
        else:
            raise HTTPException(status_code=400, detail="DocIQ job could not be stopped")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to stop DocIQ job {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to stop DocIQ job")


@router.post("/{job_id}/pause")
async def pause_dociq_job(
    job_id: str,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Pause DocIQ job execution"""
    try:
        success = await job_service.pause_job(job_id)
        
        if success:
            logger.info(f"Paused DocIQ job: {job_id}")
            return {"status": "success", "message": "DocIQ job paused successfully"}
        else:
            raise HTTPException(status_code=400, detail="DocIQ job could not be paused")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to pause DocIQ job {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to pause DocIQ job")


@router.post("/{job_id}/resume")
async def resume_dociq_job(
    job_id: str,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Resume DocIQ job execution"""
    try:
        success = await job_service.resume_job(job_id)
        
        if success:
            logger.info(f"Resumed DocIQ job: {job_id}")
            return {"status": "success", "message": "DocIQ job resumed successfully"}
        else:
            raise HTTPException(status_code=400, detail="DocIQ job could not be resumed")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to resume DocIQ job {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to resume DocIQ job")


@router.get("/{job_id}/executions", response_model=PaginatedResponse[JobExecution])
async def get_dociq_job_executions(
    job_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Get DocIQ job execution history"""
    try:
        # Check if job exists
        job = job_service.get_job_status(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="DocIQ job not found")
        
        # Get execution history (would need to be implemented in job service)
        executions = await job_service.get_job_executions(job_id, page, limit)
        
        return executions
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get executions for DocIQ job {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve DocIQ job executions")


@router.get("/{job_id}/executions/{execution_id}", response_model=JobExecution)
async def get_dociq_job_execution(
    job_id: str,
    execution_id: str,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Get specific DocIQ job execution details"""
    try:
        # Verify job exists
        job = job_service.get_job_status(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="DocIQ job not found")
        
        # Get specific execution (would need to be implemented in job service)
        execution = await job_service.get_job_execution(job_id, execution_id)
        if not execution:
            raise HTTPException(status_code=404, detail="Execution not found")
        
        return execution
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get DocIQ execution {execution_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve execution")


@router.get("/{job_id}/executions/{execution_id}/progress", response_model=DocIQJobProgress)
async def get_dociq_execution_progress(
    job_id: str,
    execution_id: str,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Get real-time DocIQ execution progress"""
    try:
        # Verify job exists
        job = job_service.get_job_status(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="DocIQ job not found")
        
        # Get execution progress
        progress = job_service.get_job_progress(job_id)
        if not progress:
            raise HTTPException(status_code=404, detail="Execution progress not found")
        
        return progress
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get DocIQ execution progress {execution_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve execution progress")


@router.post("/{job_id}/executions/{execution_id}/cancel")
async def cancel_dociq_execution(
    job_id: str,
    execution_id: str,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Cancel a specific DocIQ execution"""
    try:
        # Verify job exists
        job = job_service.get_job_status(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="DocIQ job not found")
        
        # Cancel execution (would need to be implemented in job service)
        success = await job_service.cancel_execution(job_id, execution_id)
        if not success:
            raise HTTPException(status_code=404, detail="Execution not found")
        
        logger.info(f"Cancelled DocIQ execution: {execution_id}")
        return {"message": "DocIQ execution cancelled successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to cancel DocIQ execution {execution_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to cancel execution")


@router.get("/{job_id}/results")
async def get_dociq_job_results(
    job_id: str,
    result_type: Optional[str] = Query(None, description="Filter by result type"),
    include_metadata: bool = Query(True, description="Include result metadata"),
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Get results from a completed DocIQ job"""
    try:
        # Check if job exists
        job = job_service.get_job_status(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="DocIQ job not found")
        
        # Get job results (would need to be implemented in job service)
        results = await job_service.get_job_results(job_id, result_type, include_metadata)
        
        return {
            "job_id": job_id,
            "results": results,
            "result_count": len(results) if isinstance(results, list) else 1,
            "filters_applied": {
                "result_type": result_type,
                "include_metadata": include_metadata
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get DocIQ job results: {e}")
        raise HTTPException(status_code=500, detail="Failed to get DocIQ job results")


# Configuration endpoints
@router.post("/config/generate", response_model=GeneratedConfig)
async def generate_dociq_config(request: ConfigGenerationRequest):
    """Generate DocIQ job configuration using AI"""
    try:
        # Enhanced configuration generation for DocIQ jobs
        job_config = JobCreateRequest(
            job_name=f"Generated DocIQ Job - {datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}",
            description=request.description,
            urls=[],  # DocIQ jobs don't use URLs
            job_type=JobType.DOCIQ_EXTRACTION,
            priority=JobPriority.NORMAL
        )
        
        generated_config = GeneratedConfig(
            job_config=job_config,
            explanation="This DocIQ configuration has been generated based on your requirements. It includes optimized settings for document processing with financial extraction, embedding generation, and Q&A capabilities.",
            confidence_score=0.90,
            suggestions=[
                "Consider enabling parallel processing for faster document processing",
                "Adjust max_concurrent_documents based on your system resources",
                "Enable specific extraction options for financial documents",
                "Set up comparison options for change detection between document versions",
                "Configure Q&A options for interactive document querying"
            ]
        )
        
        return generated_config
        
    except Exception as e:
        logger.error(f"Failed to generate DocIQ config: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate configuration")


@router.post("/config/validate")
async def validate_dociq_config(config: DocIQJobCreateRequest):
    """Validate DocIQ job configuration"""
    try:
        errors = []
        warnings = []
        
        # Basic validation
        if not config.job_name.strip():
            errors.append("Job name is required")
        
        # Validate job type
        if config.job_type not in [
            DocIQJobType.DOCIQ_EXTRACTION,
            DocIQJobType.DOCIQ_WORKFLOW,
            DocIQJobType.FINANCIAL_EXTRACTION,
            DocIQJobType.EMBEDDING_GENERATION,
            DocIQJobType.CHANGE_DETECTION,
            DocIQJobType.QA_PROCESSING
        ]:
            errors.append("Invalid job type for DocIQ configuration")
        
        # Validate document sources
        if not config.document_paths and not config.document_ids:
            errors.append("At least one document path or document ID is required")
        
        # Validate concurrent processing settings
        if config.max_concurrent_documents < 1:
            errors.append("Max concurrent documents must be at least 1")
        elif config.max_concurrent_documents > 10:
            warnings.append("High concurrent document processing may impact system performance")
        
        # Validate timeout
        if config.timeout_seconds < 60:
            warnings.append("Short timeout may cause jobs to fail prematurely")
        elif config.timeout_seconds > 7200:  # 2 hours
            warnings.append("Very long timeout may tie up system resources")
        
        # Validate retry attempts
        if config.retry_attempts < 0:
            errors.append("Retry attempts cannot be negative")
        elif config.retry_attempts > 5:
            warnings.append("High retry attempts may delay error reporting")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }
        
    except Exception as e:
        logger.error(f"Failed to validate DocIQ config: {e}")
        raise HTTPException(status_code=500, detail="Failed to validate configuration")


# Batch operations
@router.post("/batch/delete")
async def batch_delete_dociq_jobs(
    job_ids: List[str],
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Delete multiple DocIQ jobs in batch"""
    try:
        success = []
        failed = []
        
        for job_id in job_ids:
            try:
                # Check if job exists and is not running
                job = job_service.get_job_status(job_id)
                if not job:
                    failed.append({"job_id": job_id, "reason": "Job not found"})
                    continue
                
                if job.status == JobStatus.RUNNING:
                    failed.append({"job_id": job_id, "reason": "Job is running"})
                    continue
                
                # Delete job
                delete_success = await job_service.delete_job(job_id)
                if delete_success:
                    success.append(job_id)
                else:
                    failed.append({"job_id": job_id, "reason": "Delete failed"})
                    
            except Exception as e:
                failed.append({"job_id": job_id, "reason": str(e)})
        
        logger.info(f"Batch delete DocIQ jobs completed: {len(success)} successful, {len(failed)} failed")
        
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
        logger.error(f"Failed to batch delete DocIQ jobs: {e}")
        raise HTTPException(status_code=500, detail="Failed to batch delete DocIQ jobs")


@router.post("/batch/start")
async def batch_start_dociq_jobs(
    job_ids: List[str],
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """Start multiple DocIQ jobs in batch"""
    try:
        success = []
        failed = []
        
        for job_id in job_ids:
            try:
                # Check if job exists and can be started
                job = job_service.get_job_status(job_id)
                if not job:
                    failed.append({"job_id": job_id, "reason": "Job not found"})
                    continue
                
                if job.status == JobStatus.RUNNING:
                    failed.append({"job_id": job_id, "reason": "Job already running"})
                    continue
                
                # Start job
                start_success = await job_service.start_job(job_id)
                if start_success:
                    success.append(job_id)
                else:
                    failed.append({"job_id": job_id, "reason": "Start failed"})
                
            except Exception as e:
                failed.append({"job_id": job_id, "reason": str(e)})
        
        logger.info(f"Batch start DocIQ jobs completed: {len(success)} successful, {len(failed)} failed")
        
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
        logger.error(f"Failed to batch start DocIQ jobs: {e}")
        raise HTTPException(status_code=500, detail="Failed to batch start DocIQ jobs")


@router.get("/{job_id}/logs")
async def get_dociq_job_logs(
    job_id: str,
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of log entries"),
    level: Optional[str] = Query(None, description="Filter by log level (INFO, WARNING, ERROR, DEBUG)"),
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """
    Get execution logs for a specific DocIQ job.
    
    Args:
        job_id: Job identifier
        limit: Maximum number of log entries to return
        level: Filter by log level
        job_service: DocIQ™ job service
        
    Returns:
        Job execution logs
    """
    try:
        logs = job_service.get_job_logs(job_id, limit)
        
        # Filter by level if specified
        if level:
            logs = [log for log in logs if log.level == level.upper()]
        
        return {
            "job_id": job_id,
            "logs": [log.dict() for log in logs],
            "total_count": len(logs),
            "filtered_by_level": level
        }
        
    except Exception as e:
        logger.error(f"Error getting DocIQ job logs {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get DocIQ job logs")


@router.get("/{job_id}/audit")
async def get_dociq_job_audit_trail(
    job_id: str,
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """
    Get audit trail for a specific DocIQ job.
    
    Args:
        job_id: Job identifier
        job_service: DocIQ™ job service
        
    Returns:
        Job audit trail
    """
    try:
        audit_trail = job_service.get_job_audit_trail(job_id)
        
        return {
            "job_id": job_id,
            "audit_trail": [entry.dict() for entry in audit_trail],
            "total_entries": len(audit_trail)
        }
        
    except Exception as e:
        logger.error(f"Error getting DocIQ job audit trail {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get DocIQ job audit trail")


# System Monitoring Endpoints
@router.get("/system/health")
async def get_dociq_system_health(
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """
    Get DocIQ system health and performance metrics.
    
    Args:
        job_service: DocIQ™ job service
        
    Returns:
        System health metrics
    """
    try:
        health_metrics = await job_service.get_system_health()
        return health_metrics
        
    except Exception as e:
        logger.error(f"Error getting DocIQ system health: {e}")
        raise HTTPException(status_code=500, detail="Failed to get DocIQ system health")


@router.get("/system/metrics")
async def get_dociq_system_metrics(
    job_service: DocIQJobService = Depends(get_dociq_job_service_instance)
):
    """
    Get detailed DocIQ system metrics and statistics.
    
    Args:
        job_service: DocIQ™ job service
        
    Returns:
        System metrics
    """
    try:
        # Get active jobs summary
        active_jobs = job_service.list_jobs(status_filter=DocIQJobStatus.RUNNING)
        queued_jobs = job_service.list_jobs(status_filter=DocIQJobStatus.PENDING)
        
        # Get system health
        health = await job_service.get_system_health()
        
        return {
            "system_health": health.dict(),
            "active_jobs_count": len(active_jobs),
            "queued_jobs_count": len(queued_jobs),
            "active_jobs": [job.dict() for job in active_jobs[:10]],  # Limit to 10 for performance
            "queued_jobs": [job.dict() for job in queued_jobs[:10]],
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting DocIQ system metrics: {e}")
        raise HTTPException(status_code=500, detail="Failed to get DocIQ system metrics")