"""
Integration Jobs API

This module handles integration job management endpoints including:
- Integration job creation and management
- Cross-system job coordination
- Comprehensive status reporting for integrated jobs

URL Structure:
- POST   /api/integration/jobs                      # Create integration job
- GET    /api/integration/jobs                      # List integration jobs
- GET    /api/integration/jobs/{job_id}             # Get integration job
- PUT    /api/integration/jobs/{job_id}             # Update integration job
- DELETE /api/integration/jobs/{job_id}             # Delete integration job
- POST   /api/integration/jobs/{job_id}/execute     # Execute integration job
- POST   /api/integration/jobs/{job_id}/stop        # Stop integration job
- POST   /api/integration/jobs/{job_id}/pause       # Pause integration job
- POST   /api/integration/jobs/{job_id}/resume      # Resume integration job
- GET    /api/integration/jobs/{job_id}/status      # Get comprehensive status
- GET    /api/integration/jobs/{job_id}/logs        # Get integration job logs
- GET    /api/integration/jobs/{job_id}/results     # Get integration job results
"""

from fastapi import APIRouter, HTTPException, Depends, Query, BackgroundTasks
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
import logging
from pydantic import BaseModel, Field

from app.models.pydantic.integration_models import (
    IntegrationJobConfig,
    IntegrationJobStatus,
    IntegrationJobResponse,
    CrawlJobConfig,
    DocIQWorkflowConfig,
    DocumentSource,
    ExtractionConfig,
    DocIQWorkflowType,
    DocumentSourceType
)
from app.models.pydantic.job_models import (
    JobStatus,
    JobPriority,
    JobType
)
from app.models.pydantic.api_models import (
    JobSummary,
    PaginatedResponse,
    APIError
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/integration/jobs", tags=["integration-jobs"])


# Request/Response Models for Integration Jobs
class IntegrationJobCreateRequest(BaseModel):
    """Request model for creating integration jobs"""
    job_name: str = Field(description="Name of the integration job")
    crawl_config: Dict[str, Any] = Field(
        description="Crawling configuration"
    )
    dociq_config: Dict[str, Any] = Field(
        description="DocIQ workflow configuration"
    )
    priority: JobPriority = Field(
        default=JobPriority.NORMAL,
        description="Job priority"
    )
    auto_trigger_dociq: bool = Field(
        default=True,
        description="Automatically trigger DocIQ processing when crawling completes"
    )
    wait_for_crawl_completion: bool = Field(
        default=True,
        description="Wait for crawl job to complete before starting DocIQ processing"
    )
    continue_on_crawl_errors: bool = Field(
        default=True,
        description="Continue with DocIQ processing even if some crawl operations fail"
    )
    continue_on_dociq_errors: bool = Field(
        default=True,
        description="Continue processing other documents if some DocIQ extractions fail"
    )
    auto_execute: bool = Field(
        default=False,
        description="Automatically execute job after creation"
    )
    tags: List[str] = Field(
        default_factory=list,
        description="Tags for job categorization"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional job metadata"
    )


class IntegrationJobUpdateRequest(BaseModel):
    """Request model for updating integration jobs"""
    job_name: Optional[str] = Field(None, description="Updated job name")
    priority: Optional[JobPriority] = Field(None, description="Updated priority")
    auto_trigger_dociq: Optional[bool] = Field(None, description="Updated auto-trigger setting")
    wait_for_crawl_completion: Optional[bool] = Field(None, description="Updated wait setting")
    continue_on_crawl_errors: Optional[bool] = Field(None, description="Updated error handling")
    continue_on_dociq_errors: Optional[bool] = Field(None, description="Updated error handling")
    tags: Optional[List[str]] = Field(None, description="Updated tags")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Updated metadata")


class IntegrationJobExecuteRequest(BaseModel):
    """Request model for executing integration jobs"""
    force_restart: bool = Field(
        default=False,
        description="Force restart if job is already running"
    )
    crawl_only: bool = Field(
        default=False,
        description="Execute only the crawling phase"
    )
    dociq_only: bool = Field(
        default=False,
        description="Execute only the DocIQ processing phase"
    )
    override_config: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Override configuration for this execution"
    )


class IntegrationJobLogsResponse(BaseModel):
    """Response model for integration job logs"""
    job_id: str
    logs: List[Dict[str, Any]]
    total_count: int
    page: int
    page_size: int


class IntegrationJobResultsResponse(BaseModel):
    """Response model for integration job results"""
    job_id: str
    status: JobStatus
    crawl_results: Dict[str, Any]
    dociq_results: Dict[str, Any]
    integration_summary: Dict[str, Any]
    error_summary: Optional[Dict[str, Any]] = None


# In-memory storage for demo purposes (replace with database in production)
integration_jobs_storage: Dict[str, Dict[str, Any]] = {}
integration_job_status_storage: Dict[str, IntegrationJobStatus] = {}
integration_job_logs_storage: Dict[str, List[Dict[str, Any]]] = {}


@router.post("/", response_model=IntegrationJobResponse)
async def create_integration_job(
    request: IntegrationJobCreateRequest,
    background_tasks: BackgroundTasks
):
    """
    Create a new integration job that coordinates between crawlmaster and DocIQ systems
    
    Creates a job that manages the complete workflow from crawling to document processing,
    ensuring proper coordination and status reporting across both systems.
    """
    try:
        # Generate unique job ID
        job_id = str(uuid.uuid4())
        
        # Create crawl configuration
        crawl_config = CrawlJobConfig(
            job_name=f"{request.job_name}_crawl",
            **request.crawl_config
        )
        
        # Create DocIQ workflow configuration
        dociq_config = DocIQWorkflowConfig(
            workflow_name=f"{request.job_name}_dociq",
            **request.dociq_config
        )
        
        # Create integration job configuration
        integration_config = IntegrationJobConfig(
            job_id=job_id,
            job_name=request.job_name,
            crawl_config=crawl_config,
            dociq_config=dociq_config,
            auto_trigger_dociq=request.auto_trigger_dociq,
            wait_for_crawl_completion=request.wait_for_crawl_completion,
            continue_on_crawl_errors=request.continue_on_crawl_errors,
            continue_on_dociq_errors=request.continue_on_dociq_errors,
            created_at=datetime.utcnow()
        )
        
        # Store integration job
        integration_jobs_storage[job_id] = {
            "id": job_id,
            "config": integration_config,
            "created_at": datetime.utcnow(),
            "status": JobStatus.PENDING,
            "priority": request.priority,
            "tags": request.tags,
            "metadata": request.metadata
        }
        
        # Initialize status
        integration_job_status_storage[job_id] = IntegrationJobStatus(
            integration_job_id=job_id,
            overall_status=JobStatus.PENDING.value,
            crawl_job_status=JobStatus.PENDING.value,
            dociq_workflow_status=JobStatus.PENDING.value,
            progress_percentage=0.0,
            documents_discovered=0,
            documents_processed=0,
            documents_failed=0
        )
        
        # Initialize logs
        integration_job_logs_storage[job_id] = [
            {
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": f"Integration job '{request.job_name}' created successfully",
                "component": "integration_manager",
                "phase": "initialization"
            }
        ]
        
        logger.info(f"Created integration job: {job_id}")
        
        # Auto-execute if requested
        if request.auto_execute:
            background_tasks.add_task(_execute_integration_job_background, job_id)
        
        return IntegrationJobResponse(
            integration_job_id=job_id,
            crawl_job_id=f"{job_id}_crawl",
            dociq_workflow_id=f"{job_id}_dociq",
            status=JobStatus.PENDING.value,
            created_at=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Failed to create integration job: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create integration job: {str(e)}"
        )


@router.get("/", response_model=PaginatedResponse[JobSummary])
async def list_integration_jobs(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[JobStatus] = Query(None, description="Filter by status"),
    priority: Optional[JobPriority] = Query(None, description="Filter by priority"),
    tags: Optional[str] = Query(None, description="Filter by tags (comma-separated)")
):
    """
    List all integration jobs with filtering and pagination
    """
    try:
        # Filter jobs
        filtered_jobs = []
        for job_id, job_data in integration_jobs_storage.items():
            # Status filter
            if status and job_data["status"] != status:
                continue
                
            # Priority filter
            if priority and job_data["priority"] != priority:
                continue
                
            # Tags filter
            if tags:
                tag_list = [tag.strip().lower() for tag in tags.split(",")]
                job_tags = [tag.lower() for tag in job_data.get("tags", [])]
                if not any(tag in job_tags for tag in tag_list):
                    continue
            
            # Get current status
            current_status = integration_job_status_storage.get(job_id)
            if current_status:
                status_value = current_status.overall_status
            else:
                status_value = job_data["status"].value
            
            filtered_jobs.append(
                JobSummary(
                    job_id=job_id,
                    job_name=job_data["config"].job_name,
                    job_type=JobType.INTEGRATION_JOB.value,
                    status=JobStatus(status_value),
                    priority=job_data["priority"],
                    created_at=job_data["created_at"],
                    updated_at=job_data["created_at"],  # Use created_at as placeholder
                    progress_percentage=current_status.progress_percentage / 100.0 if current_status else 0.0,
                    documents_processed=current_status.documents_processed if current_status else 0,
                    documents_total=current_status.documents_discovered if current_status else 0
                )
            )
        
        # Sort by creation date (newest first)
        filtered_jobs.sort(key=lambda x: x.created_at, reverse=True)
        
        # Pagination
        total_count = len(filtered_jobs)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_jobs = filtered_jobs[start_idx:end_idx]
        
        return PaginatedResponse(
            items=paginated_jobs,
            total_count=total_count,
            page=page,
            page_size=page_size,
            total_pages=(total_count + page_size - 1) // page_size
        )
        
    except Exception as e:
        logger.error(f"Failed to list integration jobs: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list integration jobs: {str(e)}"
        )


@router.get("/{job_id}", response_model=JobSummary)
async def get_integration_job(job_id: str):
    """
    Get details of a specific integration job
    """
    try:
        if job_id not in integration_jobs_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Integration job not found: {job_id}"
            )
        
        job_data = integration_jobs_storage[job_id]
        current_status = integration_job_status_storage.get(job_id)
        
        if current_status:
            status_value = JobStatus(current_status.overall_status)
            progress = current_status.progress_percentage / 100.0
            docs_processed = current_status.documents_processed
            docs_total = current_status.documents_discovered
        else:
            status_value = job_data["status"]
            progress = 0.0
            docs_processed = 0
            docs_total = 0
        
        return JobSummary(
            job_id=job_id,
            job_name=job_data["config"].job_name,
            job_type=JobType.INTEGRATION_JOB.value,
            status=status_value,
            priority=job_data["priority"],
            created_at=job_data["created_at"],
            updated_at=job_data["created_at"],
            progress_percentage=progress,
            documents_processed=docs_processed,
            documents_total=docs_total
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get integration job {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get integration job: {str(e)}"
        )


@router.put("/{job_id}", response_model=JobSummary)
async def update_integration_job(
    job_id: str,
    request: IntegrationJobUpdateRequest
):
    """
    Update an integration job configuration
    """
    try:
        if job_id not in integration_jobs_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Integration job not found: {job_id}"
            )
        
        job_data = integration_jobs_storage[job_id]
        
        # Check if job is running
        current_status = integration_job_status_storage.get(job_id)
        if current_status and current_status.overall_status == JobStatus.RUNNING.value:
            raise HTTPException(
                status_code=409,
                detail="Cannot update job while it is running"
            )
        
        # Update job configuration
        if request.job_name is not None:
            job_data["config"].job_name = request.job_name
        if request.priority is not None:
            job_data["priority"] = request.priority
        if request.auto_trigger_dociq is not None:
            job_data["config"].auto_trigger_dociq = request.auto_trigger_dociq
        if request.wait_for_crawl_completion is not None:
            job_data["config"].wait_for_crawl_completion = request.wait_for_crawl_completion
        if request.continue_on_crawl_errors is not None:
            job_data["config"].continue_on_crawl_errors = request.continue_on_crawl_errors
        if request.continue_on_dociq_errors is not None:
            job_data["config"].continue_on_dociq_errors = request.continue_on_dociq_errors
        if request.tags is not None:
            job_data["tags"] = request.tags
        if request.metadata is not None:
            job_data["metadata"].update(request.metadata)
        
        # Add log entry
        if job_id in integration_job_logs_storage:
            integration_job_logs_storage[job_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": "Integration job configuration updated",
                "component": "integration_manager",
                "phase": "configuration"
            })
        
        logger.info(f"Updated integration job: {job_id}")
        
        return await get_integration_job(job_id)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update integration job {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update integration job: {str(e)}"
        )


@router.delete("/{job_id}", response_model=Dict[str, Any])
async def delete_integration_job(job_id: str):
    """
    Delete an integration job
    """
    try:
        if job_id not in integration_jobs_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Integration job not found: {job_id}"
            )
        
        # Check if job is running
        current_status = integration_job_status_storage.get(job_id)
        if current_status and current_status.overall_status == JobStatus.RUNNING.value:
            raise HTTPException(
                status_code=409,
                detail="Cannot delete job while it is running. Stop the job first."
            )
        
        # Remove job from storage
        del integration_jobs_storage[job_id]
        if job_id in integration_job_status_storage:
            del integration_job_status_storage[job_id]
        if job_id in integration_job_logs_storage:
            del integration_job_logs_storage[job_id]
        
        logger.info(f"Deleted integration job: {job_id}")
        
        return {
            "job_id": job_id,
            "status": "deleted",
            "message": "Integration job has been deleted successfully",
            "deleted_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete integration job {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete integration job: {str(e)}"
        )


@router.post("/{job_id}/execute", response_model=Dict[str, Any])
async def execute_integration_job(
    job_id: str,
    request: IntegrationJobExecuteRequest,
    background_tasks: BackgroundTasks
):
    """
    Execute an integration job
    
    Starts the execution process, coordinating between crawlmaster and DocIQ systems
    according to the job configuration.
    """
    try:
        if job_id not in integration_jobs_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Integration job not found: {job_id}"
            )
        
        current_status = integration_job_status_storage.get(job_id)
        
        # Check if job is already running
        if current_status and current_status.overall_status == JobStatus.RUNNING.value:
            if not request.force_restart:
                raise HTTPException(
                    status_code=409,
                    detail="Job is already running. Use force_restart=true to restart."
                )
            else:
                # Stop current execution
                await _stop_integration_job_execution(job_id)
        
        # Update status to running
        if job_id in integration_job_status_storage:
            integration_job_status_storage[job_id].overall_status = JobStatus.RUNNING.value
            integration_job_status_storage[job_id].started_at = datetime.utcnow()
            integration_job_status_storage[job_id].progress_percentage = 0.0
        
        # Add execution log
        if job_id not in integration_job_logs_storage:
            integration_job_logs_storage[job_id] = []
        
        integration_job_logs_storage[job_id].append({
            "timestamp": datetime.utcnow().isoformat(),
            "level": "INFO",
            "message": f"Integration job execution started (crawl_only={request.crawl_only}, dociq_only={request.dociq_only})",
            "component": "integration_executor",
            "phase": "execution"
        })
        
        # Start background execution
        background_tasks.add_task(
            _execute_integration_job_background,
            job_id,
            request.crawl_only,
            request.dociq_only,
            request.override_config
        )
        
        logger.info(f"Started execution of integration job: {job_id}")
        
        return {
            "job_id": job_id,
            "status": "execution_started",
            "message": "Integration job execution has been started in the background",
            "started_at": datetime.utcnow().isoformat(),
            "execution_mode": {
                "crawl_only": request.crawl_only,
                "dociq_only": request.dociq_only,
                "full_integration": not (request.crawl_only or request.dociq_only)
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to execute integration job {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to execute integration job: {str(e)}"
        )


@router.post("/{job_id}/stop", response_model=Dict[str, Any])
async def stop_integration_job(job_id: str):
    """
    Stop execution of an integration job
    """
    try:
        if job_id not in integration_jobs_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Integration job not found: {job_id}"
            )
        
        await _stop_integration_job_execution(job_id)
        
        return {
            "job_id": job_id,
            "status": "stopped",
            "message": "Integration job execution has been stopped",
            "stopped_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to stop integration job {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to stop integration job: {str(e)}"
        )


@router.post("/{job_id}/pause", response_model=Dict[str, Any])
async def pause_integration_job(job_id: str):
    """
    Pause execution of an integration job
    """
    try:
        if job_id not in integration_jobs_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Integration job not found: {job_id}"
            )
        
        if job_id in integration_job_status_storage:
            integration_job_status_storage[job_id].overall_status = JobStatus.PAUSED.value
        
        # Add log entry
        if job_id in integration_job_logs_storage:
            integration_job_logs_storage[job_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": "Integration job execution paused",
                "component": "integration_executor",
                "phase": "execution"
            })
        
        return {
            "job_id": job_id,
            "status": "paused",
            "message": "Integration job execution has been paused",
            "paused_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to pause integration job {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to pause integration job: {str(e)}"
        )


@router.post("/{job_id}/resume", response_model=Dict[str, Any])
async def resume_integration_job(
    job_id: str,
    background_tasks: BackgroundTasks
):
    """
    Resume execution of a paused integration job
    """
    try:
        if job_id not in integration_jobs_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Integration job not found: {job_id}"
            )
        
        current_status = integration_job_status_storage.get(job_id)
        if not current_status or current_status.overall_status != JobStatus.PAUSED.value:
            raise HTTPException(
                status_code=400,
                detail="Job is not in paused state"
            )
        
        # Update status to running
        integration_job_status_storage[job_id].overall_status = JobStatus.RUNNING.value
        
        # Add log entry
        if job_id in integration_job_logs_storage:
            integration_job_logs_storage[job_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": "Integration job execution resumed",
                "component": "integration_executor",
                "phase": "execution"
            })
        
        # Resume background execution
        background_tasks.add_task(_execute_integration_job_background, job_id)
        
        return {
            "job_id": job_id,
            "status": "resumed",
            "message": "Integration job execution has been resumed",
            "resumed_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to resume integration job {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to resume integration job: {str(e)}"
        )


@router.get("/{job_id}/status", response_model=IntegrationJobStatus)
async def get_integration_job_status(job_id: str):
    """
    Get comprehensive status of an integration job
    
    Returns detailed status including progress from both crawling and DocIQ processing,
    with comprehensive status reporting for integrated jobs.
    """
    try:
        if job_id not in integration_jobs_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Integration job not found: {job_id}"
            )
        
        if job_id not in integration_job_status_storage:
            # Initialize status if not exists
            integration_job_status_storage[job_id] = IntegrationJobStatus(
                integration_job_id=job_id,
                overall_status=JobStatus.PENDING.value,
                crawl_job_status=JobStatus.PENDING.value,
                dociq_workflow_status=JobStatus.PENDING.value,
                progress_percentage=0.0,
                documents_discovered=0,
                documents_processed=0,
                documents_failed=0
            )
        
        return integration_job_status_storage[job_id]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get integration job status {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get integration job status: {str(e)}"
        )


@router.get("/{job_id}/logs", response_model=IntegrationJobLogsResponse)
async def get_integration_job_logs(
    job_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=200, description="Items per page"),
    level: Optional[str] = Query(None, description="Filter by log level"),
    component: Optional[str] = Query(None, description="Filter by component"),
    phase: Optional[str] = Query(None, description="Filter by execution phase")
):
    """
    Get execution logs for an integration job
    """
    try:
        if job_id not in integration_jobs_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Integration job not found: {job_id}"
            )
        
        logs = integration_job_logs_storage.get(job_id, [])
        
        # Apply filters
        if level:
            logs = [log for log in logs if log.get("level", "").upper() == level.upper()]
        if component:
            logs = [log for log in logs if log.get("component", "") == component]
        if phase:
            logs = [log for log in logs if log.get("phase", "") == phase]
        
        # Sort by timestamp (newest first)
        logs.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        # Pagination
        total_count = len(logs)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_logs = logs[start_idx:end_idx]
        
        return IntegrationJobLogsResponse(
            job_id=job_id,
            logs=paginated_logs,
            total_count=total_count,
            page=page,
            page_size=page_size
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get integration job logs {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get integration job logs: {str(e)}"
        )


@router.get("/{job_id}/results", response_model=IntegrationJobResultsResponse)
async def get_integration_job_results(job_id: str):
    """
    Get results from an integration job execution
    """
    try:
        if job_id not in integration_jobs_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Integration job not found: {job_id}"
            )
        
        current_status = integration_job_status_storage.get(job_id)
        if not current_status:
            raise HTTPException(
                status_code=400,
                detail="Job status not available"
            )
        
        # Mock results for demonstration
        crawl_results = {
            "urls_processed": 10,
            "documents_discovered": current_status.documents_discovered,
            "crawl_duration_seconds": 120,
            "success_rate": 95.0
        }
        
        dociq_results = {
            "documents_processed": current_status.documents_processed,
            "extractions_completed": current_status.documents_processed,
            "processing_duration_seconds": 300,
            "average_confidence": 0.92
        }
        
        integration_summary = {
            "total_execution_time_seconds": 420,
            "overall_success_rate": (
                current_status.documents_processed / max(current_status.documents_discovered, 1)
            ) * 100,
            "documents_discovered": current_status.documents_discovered,
            "documents_processed": current_status.documents_processed,
            "documents_failed": current_status.documents_failed,
            "started_at": current_status.started_at.isoformat() if current_status.started_at else None,
            "completed_at": current_status.completed_at.isoformat() if current_status.completed_at else None
        }
        
        error_summary = None
        if current_status.documents_failed > 0:
            error_summary = {
                "failed_count": current_status.documents_failed,
                "error_types": ["crawl_timeout", "extraction_failed", "invalid_format"],
                "error_rate": (current_status.documents_failed / max(current_status.documents_discovered, 1)) * 100
            }
        
        return IntegrationJobResultsResponse(
            job_id=job_id,
            status=JobStatus(current_status.overall_status),
            crawl_results=crawl_results,
            dociq_results=dociq_results,
            integration_summary=integration_summary,
            error_summary=error_summary
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get integration job results {job_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get integration job results: {str(e)}"
        )


# Background task functions
async def _execute_integration_job_background(
    job_id: str,
    crawl_only: bool = False,
    dociq_only: bool = False,
    override_config: Optional[Dict[str, Any]] = None
):
    """
    Background task to execute integration job
    """
    try:
        import asyncio
        
        status = integration_job_status_storage[job_id]
        job_config = integration_jobs_storage[job_id]["config"]
        
        # Phase 1: Crawling (if not dociq_only)
        if not dociq_only:
            status.crawl_job_status = JobStatus.RUNNING.value
            status.progress_percentage = 10.0
            
            # Add log
            integration_job_logs_storage[job_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": "Starting crawling phase",
                "component": "crawl_executor",
                "phase": "crawling"
            })
            
            # Simulate crawling execution
            for i in range(5):
                if status.overall_status == JobStatus.PAUSED.value:
                    return  # Exit if paused
                
                status.progress_percentage = 10.0 + (i * 10)
                await asyncio.sleep(1)
            
            # Complete crawling phase
            status.crawl_job_status = JobStatus.COMPLETED.value
            status.documents_discovered = 8
            status.progress_percentage = 50.0
            
            integration_job_logs_storage[job_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": f"Crawling phase completed. Discovered {status.documents_discovered} documents",
                "component": "crawl_executor",
                "phase": "crawling"
            })
        
        # Stop here if crawl_only
        if crawl_only:
            status.overall_status = JobStatus.COMPLETED.value
            status.completed_at = datetime.utcnow()
            return
        
        # Phase 2: DocIQ Processing (if not crawl_only)
        if not crawl_only:
            # Wait for crawl completion if configured
            if job_config.wait_for_crawl_completion and not dociq_only:
                await asyncio.sleep(1)  # Simulate wait
            
            status.dociq_workflow_status = JobStatus.RUNNING.value
            
            # Add log
            integration_job_logs_storage[job_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": "Starting DocIQ processing phase",
                "component": "dociq_executor",
                "phase": "processing"
            })
            
            # Simulate DocIQ processing
            documents_to_process = status.documents_discovered if not dociq_only else 5
            for i in range(documents_to_process):
                if status.overall_status == JobStatus.PAUSED.value:
                    return  # Exit if paused
                
                status.progress_percentage = 50.0 + ((i + 1) / documents_to_process) * 45
                status.documents_processed = i + 1
                await asyncio.sleep(1)
            
            # Complete DocIQ phase
            status.dociq_workflow_status = JobStatus.COMPLETED.value
            status.progress_percentage = 100.0
            
            integration_job_logs_storage[job_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": f"DocIQ processing phase completed. Processed {status.documents_processed} documents",
                "component": "dociq_executor",
                "phase": "processing"
            })
        
        # Complete integration job
        status.overall_status = JobStatus.COMPLETED.value
        status.completed_at = datetime.utcnow()
        
        # Add completion log
        integration_job_logs_storage[job_id].append({
            "timestamp": datetime.utcnow().isoformat(),
            "level": "INFO",
            "message": "Integration job execution completed successfully",
            "component": "integration_executor",
            "phase": "completion"
        })
        
    except Exception as e:
        # Handle execution errors
        if job_id in integration_job_status_storage:
            integration_job_status_storage[job_id].overall_status = JobStatus.FAILED.value
            integration_job_status_storage[job_id].error_message = str(e)
        
        if job_id in integration_job_logs_storage:
            integration_job_logs_storage[job_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "level": "ERROR",
                "message": f"Integration job execution failed: {str(e)}",
                "component": "integration_executor",
                "phase": "error"
            })
        
        logger.error(f"Integration job execution failed for {job_id}: {str(e)}")


async def _stop_integration_job_execution(job_id: str):
    """
    Stop integration job execution
    """
    if job_id in integration_job_status_storage:
        integration_job_status_storage[job_id].overall_status = JobStatus.CANCELLED.value
        integration_job_status_storage[job_id].crawl_job_status = JobStatus.CANCELLED.value
        integration_job_status_storage[job_id].dociq_workflow_status = JobStatus.CANCELLED.value
        integration_job_status_storage[job_id].completed_at = datetime.utcnow()
    
    # Add log entry
    if job_id in integration_job_logs_storage:
        integration_job_logs_storage[job_id].append({
            "timestamp": datetime.utcnow().isoformat(),
            "level": "INFO",
            "message": "Integration job execution stopped",
            "component": "integration_executor",
            "phase": "termination"
        })


# Import required models at the end to avoid circular imports
from pydantic import BaseModel, Field