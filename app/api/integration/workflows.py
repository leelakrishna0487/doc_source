"""
Integration Workflows API

This module handles integrated workflow endpoints that coordinate
between crawlmaster and DocIQ systems including:
- Workflow creation and management
- Workflow execution and monitoring
- End-to-end document processing workflows

URL Structure:
- POST   /api/integration/workflows                 # Create integrated workflow
- GET    /api/integration/workflows                 # List workflows
- GET    /api/integration/workflows/{workflow_id}   # Get workflow details
- POST   /api/integration/workflows/{workflow_id}/execute  # Execute workflow
- GET    /api/integration/workflows/{workflow_id}/status   # Get workflow status
- POST   /api/integration/workflows/{workflow_id}/stop     # Stop workflow execution
- POST   /api/integration/workflows/{workflow_id}/pause    # Pause workflow execution
- POST   /api/integration/workflows/{workflow_id}/resume   # Resume workflow execution
- GET    /api/integration/workflows/{workflow_id}/logs     # Get workflow logs
- GET    /api/integration/workflows/{workflow_id}/results  # Get workflow results
"""

from fastapi import APIRouter, HTTPException, Depends, Query, BackgroundTasks
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
import logging
from pydantic import BaseModel, Field

from app.models.pydantic.integration_models import (
    DocIQWorkflowConfig,
    DocIQWorkflowResponse,
    IntegrationJobConfig,
    IntegrationJobStatus,
    DocumentSource,
    ExtractionConfig,
    DocIQWorkflowType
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

router = APIRouter(prefix="/integration/workflows", tags=["integration-workflows"])


# Workflow Models for API
class WorkflowCreateRequest(BaseModel):
    """Request model for creating integration workflows"""
    workflow_name: str = Field(description="Name of the workflow")
    workflow_type: DocIQWorkflowType = Field(
        default=DocIQWorkflowType.BATCH_EXTRACTION,
        description="Type of workflow"
    )
    document_sources: List[DocumentSource] = Field(
        description="Document sources to process"
    )
    extraction_config: ExtractionConfig = Field(
        description="Extraction configuration"
    )
    priority: JobPriority = Field(
        default=JobPriority.NORMAL,
        description="Workflow priority"
    )
    auto_execute: bool = Field(
        default=False,
        description="Automatically execute workflow after creation"
    )
    tags: List[str] = Field(
        default_factory=list,
        description="Tags for workflow categorization"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional workflow metadata"
    )


class WorkflowExecuteRequest(BaseModel):
    """Request model for executing workflows"""
    force_restart: bool = Field(
        default=False,
        description="Force restart if workflow is already running"
    )
    override_config: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Override configuration for this execution"
    )


class WorkflowStatusResponse(BaseModel):
    """Response model for workflow status"""
    workflow_id: str
    workflow_name: str
    workflow_type: str
    status: JobStatus
    progress_percentage: float = Field(ge=0.0, le=100.0)
    current_step: Optional[str] = None
    steps_completed: int = 0
    total_steps: int = 0
    documents_discovered: int = 0
    documents_processed: int = 0
    documents_failed: int = 0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_completion: Optional[datetime] = None
    error_message: Optional[str] = None
    crawl_job_id: Optional[str] = None
    dociq_job_id: Optional[str] = None


class WorkflowLogsResponse(BaseModel):
    """Response model for workflow logs"""
    workflow_id: str
    logs: List[Dict[str, Any]]
    total_count: int
    page: int
    page_size: int


class WorkflowResultsResponse(BaseModel):
    """Response model for workflow results"""
    workflow_id: str
    status: JobStatus
    results: Dict[str, Any]
    documents_processed: int
    extraction_results: List[Dict[str, Any]]
    error_summary: Optional[Dict[str, Any]] = None


# In-memory storage for demo purposes (replace with database in production)
workflows_storage: Dict[str, Dict[str, Any]] = {}
workflow_status_storage: Dict[str, WorkflowStatusResponse] = {}
workflow_logs_storage: Dict[str, List[Dict[str, Any]]] = {}


@router.post("/", response_model=DocIQWorkflowResponse)
async def create_integration_workflow(
    request: WorkflowCreateRequest,
    background_tasks: BackgroundTasks
):
    """
    Create a new integration workflow
    
    Creates a workflow that coordinates between crawlmaster and DocIQ systems
    for end-to-end document processing.
    """
    try:
        # Generate unique workflow ID
        workflow_id = str(uuid.uuid4())
        
        # Create workflow configuration
        workflow_config = DocIQWorkflowConfig(
            workflow_name=request.workflow_name,
            workflow_type=request.workflow_type,
            document_sources=request.document_sources,
            extraction_config=request.extraction_config,
            tags=request.tags,
            metadata={
                **request.metadata,
                "created_via_api": True,
                "priority": request.priority.value
            }
        )
        
        # Store workflow
        workflows_storage[workflow_id] = {
            "id": workflow_id,
            "config": workflow_config,
            "created_at": datetime.utcnow(),
            "status": JobStatus.PENDING,
            "priority": request.priority
        }
        
        # Initialize status
        workflow_status_storage[workflow_id] = WorkflowStatusResponse(
            workflow_id=workflow_id,
            workflow_name=request.workflow_name,
            workflow_type=request.workflow_type.value,
            status=JobStatus.PENDING,
            progress_percentage=0.0,
            total_steps=len(request.document_sources) * 3,  # Estimate: crawl, extract, process
            documents_discovered=0,
            documents_processed=0,
            documents_failed=0
        )
        
        # Initialize logs
        workflow_logs_storage[workflow_id] = [
            {
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": f"Workflow '{request.workflow_name}' created successfully",
                "component": "workflow_manager"
            }
        ]
        
        logger.info(f"Created integration workflow: {workflow_id}")
        
        # Auto-execute if requested
        if request.auto_execute:
            background_tasks.add_task(_execute_workflow_background, workflow_id)
        
        return DocIQWorkflowResponse(
            workflow_id=workflow_id,
            workflow_name=request.workflow_name,
            workflow_type=request.workflow_type.value,
            status=JobStatus.PENDING.value,
            document_count=len(request.document_sources),
            created_at=datetime.utcnow(),
            estimated_completion_time=None
        )
        
    except Exception as e:
        logger.error(f"Failed to create integration workflow: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create workflow: {str(e)}"
        )


@router.get("/", response_model=PaginatedResponse[DocIQWorkflowResponse])
async def list_integration_workflows(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[JobStatus] = Query(None, description="Filter by status"),
    workflow_type: Optional[DocIQWorkflowType] = Query(None, description="Filter by type"),
    tags: Optional[str] = Query(None, description="Filter by tags (comma-separated)")
):
    """
    List all integration workflows with filtering and pagination
    """
    try:
        # Filter workflows
        filtered_workflows = []
        for workflow_id, workflow_data in workflows_storage.items():
            # Status filter
            if status and workflow_data["status"] != status:
                continue
                
            # Type filter
            if workflow_type and workflow_data["config"].workflow_type != workflow_type:
                continue
                
            # Tags filter
            if tags:
                tag_list = [tag.strip().lower() for tag in tags.split(",")]
                workflow_tags = [tag.lower() for tag in workflow_data["config"].tags]
                if not any(tag in workflow_tags for tag in tag_list):
                    continue
            
            # Get current status
            current_status = workflow_status_storage.get(workflow_id)
            if current_status:
                status_value = current_status.status.value
            else:
                status_value = workflow_data["status"].value
            
            filtered_workflows.append(
                DocIQWorkflowResponse(
                    workflow_id=workflow_id,
                    workflow_name=workflow_data["config"].workflow_name,
                    workflow_type=workflow_data["config"].workflow_type.value,
                    status=status_value,
                    document_count=len(workflow_data["config"].document_sources),
                    created_at=workflow_data["created_at"]
                )
            )
        
        # Sort by creation date (newest first)
        filtered_workflows.sort(key=lambda x: x.created_at, reverse=True)
        
        # Pagination
        total_count = len(filtered_workflows)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_workflows = filtered_workflows[start_idx:end_idx]
        
        return PaginatedResponse(
            items=paginated_workflows,
            total_count=total_count,
            page=page,
            page_size=page_size,
            total_pages=(total_count + page_size - 1) // page_size
        )
        
    except Exception as e:
        logger.error(f"Failed to list integration workflows: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list workflows: {str(e)}"
        )


@router.get("/{workflow_id}", response_model=DocIQWorkflowResponse)
async def get_integration_workflow(workflow_id: str):
    """
    Get details of a specific integration workflow
    """
    try:
        if workflow_id not in workflows_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Workflow not found: {workflow_id}"
            )
        
        workflow_data = workflows_storage[workflow_id]
        current_status = workflow_status_storage.get(workflow_id)
        
        if current_status:
            status_value = current_status.status.value
        else:
            status_value = workflow_data["status"].value
        
        return DocIQWorkflowResponse(
            workflow_id=workflow_id,
            workflow_name=workflow_data["config"].workflow_name,
            workflow_type=workflow_data["config"].workflow_type.value,
            status=status_value,
            document_count=len(workflow_data["config"].document_sources),
            created_at=workflow_data["created_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get integration workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get workflow: {str(e)}"
        )


@router.post("/{workflow_id}/execute", response_model=Dict[str, Any])
async def execute_integration_workflow(
    workflow_id: str,
    request: WorkflowExecuteRequest,
    background_tasks: BackgroundTasks
):
    """
    Execute an integration workflow
    
    Starts the workflow execution process, coordinating between
    crawlmaster and DocIQ systems.
    """
    try:
        if workflow_id not in workflows_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Workflow not found: {workflow_id}"
            )
        
        current_status = workflow_status_storage.get(workflow_id)
        
        # Check if workflow is already running
        if current_status and current_status.status == JobStatus.RUNNING:
            if not request.force_restart:
                raise HTTPException(
                    status_code=409,
                    detail="Workflow is already running. Use force_restart=true to restart."
                )
            else:
                # Stop current execution
                await _stop_workflow_execution(workflow_id)
        
        # Update status to running
        if workflow_id in workflow_status_storage:
            workflow_status_storage[workflow_id].status = JobStatus.RUNNING
            workflow_status_storage[workflow_id].started_at = datetime.utcnow()
            workflow_status_storage[workflow_id].progress_percentage = 0.0
        
        # Add execution log
        if workflow_id not in workflow_logs_storage:
            workflow_logs_storage[workflow_id] = []
        
        workflow_logs_storage[workflow_id].append({
            "timestamp": datetime.utcnow().isoformat(),
            "level": "INFO",
            "message": "Workflow execution started",
            "component": "workflow_executor"
        })
        
        # Start background execution
        background_tasks.add_task(_execute_workflow_background, workflow_id, request.override_config)
        
        logger.info(f"Started execution of integration workflow: {workflow_id}")
        
        return {
            "workflow_id": workflow_id,
            "status": "execution_started",
            "message": "Workflow execution has been started in the background",
            "started_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to execute integration workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to execute workflow: {str(e)}"
        )


@router.get("/{workflow_id}/status", response_model=WorkflowStatusResponse)
async def get_workflow_status(workflow_id: str):
    """
    Get comprehensive status of an integration workflow
    
    Returns detailed status including progress, current step,
    and status from both crawling and DocIQ processing.
    """
    try:
        if workflow_id not in workflows_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Workflow not found: {workflow_id}"
            )
        
        if workflow_id not in workflow_status_storage:
            # Initialize status if not exists
            workflow_data = workflows_storage[workflow_id]
            workflow_status_storage[workflow_id] = WorkflowStatusResponse(
                workflow_id=workflow_id,
                workflow_name=workflow_data["config"].workflow_name,
                workflow_type=workflow_data["config"].workflow_type.value,
                status=workflow_data["status"],
                progress_percentage=0.0,
                total_steps=len(workflow_data["config"].document_sources) * 3
            )
        
        return workflow_status_storage[workflow_id]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get workflow status {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get workflow status: {str(e)}"
        )


@router.post("/{workflow_id}/stop", response_model=Dict[str, Any])
async def stop_workflow_execution(workflow_id: str):
    """
    Stop execution of an integration workflow
    """
    try:
        if workflow_id not in workflows_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Workflow not found: {workflow_id}"
            )
        
        await _stop_workflow_execution(workflow_id)
        
        return {
            "workflow_id": workflow_id,
            "status": "stopped",
            "message": "Workflow execution has been stopped",
            "stopped_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to stop workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to stop workflow: {str(e)}"
        )


@router.post("/{workflow_id}/pause", response_model=Dict[str, Any])
async def pause_workflow_execution(workflow_id: str):
    """
    Pause execution of an integration workflow
    """
    try:
        if workflow_id not in workflows_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Workflow not found: {workflow_id}"
            )
        
        if workflow_id in workflow_status_storage:
            workflow_status_storage[workflow_id].status = JobStatus.PAUSED
        
        # Add log entry
        if workflow_id in workflow_logs_storage:
            workflow_logs_storage[workflow_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": "Workflow execution paused",
                "component": "workflow_executor"
            })
        
        return {
            "workflow_id": workflow_id,
            "status": "paused",
            "message": "Workflow execution has been paused",
            "paused_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to pause workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to pause workflow: {str(e)}"
        )


@router.post("/{workflow_id}/resume", response_model=Dict[str, Any])
async def resume_workflow_execution(
    workflow_id: str,
    background_tasks: BackgroundTasks
):
    """
    Resume execution of a paused integration workflow
    """
    try:
        if workflow_id not in workflows_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Workflow not found: {workflow_id}"
            )
        
        current_status = workflow_status_storage.get(workflow_id)
        if not current_status or current_status.status != JobStatus.PAUSED:
            raise HTTPException(
                status_code=400,
                detail="Workflow is not in paused state"
            )
        
        # Update status to running
        workflow_status_storage[workflow_id].status = JobStatus.RUNNING
        
        # Add log entry
        if workflow_id in workflow_logs_storage:
            workflow_logs_storage[workflow_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "level": "INFO",
                "message": "Workflow execution resumed",
                "component": "workflow_executor"
            })
        
        # Resume background execution
        background_tasks.add_task(_execute_workflow_background, workflow_id)
        
        return {
            "workflow_id": workflow_id,
            "status": "resumed",
            "message": "Workflow execution has been resumed",
            "resumed_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to resume workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to resume workflow: {str(e)}"
        )


@router.get("/{workflow_id}/logs", response_model=WorkflowLogsResponse)
async def get_workflow_logs(
    workflow_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=200, description="Items per page"),
    level: Optional[str] = Query(None, description="Filter by log level")
):
    """
    Get execution logs for an integration workflow
    """
    try:
        if workflow_id not in workflows_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Workflow not found: {workflow_id}"
            )
        
        logs = workflow_logs_storage.get(workflow_id, [])
        
        # Filter by level if specified
        if level:
            logs = [log for log in logs if log.get("level", "").upper() == level.upper()]
        
        # Sort by timestamp (newest first)
        logs.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        # Pagination
        total_count = len(logs)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_logs = logs[start_idx:end_idx]
        
        return WorkflowLogsResponse(
            workflow_id=workflow_id,
            logs=paginated_logs,
            total_count=total_count,
            page=page,
            page_size=page_size
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get workflow logs {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get workflow logs: {str(e)}"
        )


@router.get("/{workflow_id}/results", response_model=WorkflowResultsResponse)
async def get_workflow_results(workflow_id: str):
    """
    Get results from an integration workflow execution
    """
    try:
        if workflow_id not in workflows_storage:
            raise HTTPException(
                status_code=404,
                detail=f"Workflow not found: {workflow_id}"
            )
        
        current_status = workflow_status_storage.get(workflow_id)
        if not current_status:
            raise HTTPException(
                status_code=400,
                detail="Workflow status not available"
            )
        
        # Mock results for demonstration
        results = {
            "workflow_id": workflow_id,
            "execution_summary": {
                "total_documents": current_status.documents_discovered,
                "processed_documents": current_status.documents_processed,
                "failed_documents": current_status.documents_failed,
                "success_rate": (
                    current_status.documents_processed / max(current_status.documents_discovered, 1)
                ) * 100
            },
            "processing_time": {
                "started_at": current_status.started_at.isoformat() if current_status.started_at else None,
                "completed_at": current_status.completed_at.isoformat() if current_status.completed_at else None
            }
        }
        
        extraction_results = []
        # Mock extraction results
        for i in range(current_status.documents_processed):
            extraction_results.append({
                "document_id": f"doc_{i+1}",
                "extraction_status": "completed",
                "extracted_data": {
                    "financial_metrics": {"revenue": 1000000, "profit": 150000},
                    "confidence_score": 0.95
                }
            })
        
        return WorkflowResultsResponse(
            workflow_id=workflow_id,
            status=current_status.status,
            results=results,
            documents_processed=current_status.documents_processed,
            extraction_results=extraction_results,
            error_summary=None if current_status.documents_failed == 0 else {
                "failed_count": current_status.documents_failed,
                "error_types": ["extraction_timeout", "invalid_format"]
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get workflow results {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get workflow results: {str(e)}"
        )


# Background task functions
async def _execute_workflow_background(workflow_id: str, override_config: Optional[Dict[str, Any]] = None):
    """
    Background task to execute workflow
    """
    try:
        import asyncio
        
        # Simulate workflow execution
        status = workflow_status_storage[workflow_id]
        
        # Step 1: Initialize crawling
        status.current_step = "Initializing crawling"
        status.progress_percentage = 10.0
        await asyncio.sleep(2)
        
        # Add log
        workflow_logs_storage[workflow_id].append({
            "timestamp": datetime.utcnow().isoformat(),
            "level": "INFO",
            "message": "Crawling phase started",
            "component": "crawl_executor"
        })
        
        # Step 2: Execute crawling
        status.current_step = "Executing crawling"
        status.progress_percentage = 30.0
        status.documents_discovered = 5
        await asyncio.sleep(3)
        
        # Step 3: Initialize DocIQ processing
        status.current_step = "Initializing DocIQ processing"
        status.progress_percentage = 50.0
        await asyncio.sleep(2)
        
        # Add log
        workflow_logs_storage[workflow_id].append({
            "timestamp": datetime.utcnow().isoformat(),
            "level": "INFO",
            "message": "DocIQ processing phase started",
            "component": "dociq_executor"
        })
        
        # Step 4: Process documents
        status.current_step = "Processing documents"
        for i in range(5):
            if status.status == JobStatus.PAUSED:
                return  # Exit if paused
            
            status.progress_percentage = 60.0 + (i * 8)
            status.documents_processed = i + 1
            await asyncio.sleep(1)
        
        # Step 5: Finalize
        status.current_step = "Finalizing results"
        status.progress_percentage = 100.0
        status.status = JobStatus.COMPLETED
        status.completed_at = datetime.utcnow()
        
        # Add completion log
        workflow_logs_storage[workflow_id].append({
            "timestamp": datetime.utcnow().isoformat(),
            "level": "INFO",
            "message": "Workflow execution completed successfully",
            "component": "workflow_executor"
        })
        
    except Exception as e:
        # Handle execution errors
        if workflow_id in workflow_status_storage:
            workflow_status_storage[workflow_id].status = JobStatus.FAILED
            workflow_status_storage[workflow_id].error_message = str(e)
        
        if workflow_id in workflow_logs_storage:
            workflow_logs_storage[workflow_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "level": "ERROR",
                "message": f"Workflow execution failed: {str(e)}",
                "component": "workflow_executor"
            })
        
        logger.error(f"Workflow execution failed for {workflow_id}: {str(e)}")


async def _stop_workflow_execution(workflow_id: str):
    """
    Stop workflow execution
    """
    if workflow_id in workflow_status_storage:
        workflow_status_storage[workflow_id].status = JobStatus.CANCELLED
        workflow_status_storage[workflow_id].completed_at = datetime.utcnow()
    
    # Add log entry
    if workflow_id in workflow_logs_storage:
        workflow_logs_storage[workflow_id].append({
            "timestamp": datetime.utcnow().isoformat(),
            "level": "INFO",
            "message": "Workflow execution stopped",
            "component": "workflow_executor"
        })


# Import required models at the end to avoid circular imports
from pydantic import BaseModel