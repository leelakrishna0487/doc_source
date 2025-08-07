"""
DocIQ™ Workflow API Endpoints

API endpoints for managing DocIQ™ advanced workflow operations including:
- Enhanced workflow creation with multiple document sources
- Workflow execution and monitoring
- System health and metrics
- Cross-domain workflow integration

Note: Basic job management moved to jobs.py
Note: Document management moved to documents.py
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from datetime import datetime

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
    JobSummary,
    JobExecutionLog,
    JobMetrics,
    JobAuditTrail,
    SystemHealthMetrics
)
from app.services.dociq_settings_service import DocIQSettingsService, get_dociq_settings_service
from app.db.mongodb import get_database
from app.utils.logger import get_logger
from app.utils.dociq_errors import DocIQProcessingError, DocIQErrorHandler

router = APIRouter(prefix="/dociq/workflow", tags=["DocIQ Workflow"])
logger = get_logger(__name__)


# Request/Response Models

class JobCreateRequest(BaseModel):
    """Request model for creating a new DocIQ™ job"""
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


class JobCreateResponse(BaseModel):
    """Response model for job creation"""
    job_id: str
    status: str
    message: str
    created_at: datetime


class JobStatusResponse(BaseModel):
    """Response model for job status"""
    job_summary: JobSummary
    progress: Optional[DocIQJobProgress] = None
    logs: List[JobExecutionLog] = Field(default_factory=list)
    metrics: Optional[JobMetrics] = None


class JobListResponse(BaseModel):
    """Response model for job listing"""
    jobs: List[JobSummary]
    total_count: int
    page: int = 1
    limit: int = 100


class DocumentUploadResponse(BaseModel):
    """Response model for document upload"""
    document_id: str
    filename: str
    file_size_bytes: int
    upload_path: str
    status: str
    message: str


class WorkflowExecutionRequest(BaseModel):
    """Request model for executing a complete workflow"""
    documents: List[str] = Field(..., description="Document paths or IDs to process")
    workflow_type: str = Field(default="full_pipeline", description="Type of workflow to execute")
    priority: DocIQJobPriority = DocIQJobPriority.NORMAL
    options: Dict[str, Any] = Field(default_factory=dict, description="Workflow-specific options")


# Dependency Functions

async def get_job_service() -> DocIQJobService:
    """Get DocIQ™ job service instance"""
    db = await get_database()
    settings_service = await get_dociq_settings_service(db)
    return await get_dociq_job_service(settings_service)


async def get_settings_service() -> DocIQSettingsService:
    """Get DocIQ™ settings service instance"""
    db = await get_database()
    return await get_dociq_settings_service(db)


# Note: Document management endpoints moved to documents.py
# Note: Job management endpoints moved to jobs.py


# Workflow Execution Endpoints

@router.post("/execute")
async def execute_workflow(
    request: WorkflowExecutionRequest,
    background_tasks: BackgroundTasks,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Execute a complete DocIQ™ workflow.
    
    Args:
        request: Workflow execution request
        background_tasks: FastAPI background tasks
        job_service: DocIQ™ job service
        
    Returns:
        Workflow execution response
    """
    try:
        # Determine job type based on workflow type
        job_type_mapping = {
            "full_pipeline": DocIQJobType.FULL_PIPELINE,
            "financial_extraction": DocIQJobType.FINANCIAL_EXTRACTION,
            "embedding_generation": DocIQJobType.EMBEDDING_GENERATION,
            "change_detection": DocIQJobType.CHANGE_DETECTION,
            "qa_processing": DocIQJobType.QA_PROCESSING
        }
        
        job_type = job_type_mapping.get(request.workflow_type, DocIQJobType.FULL_PIPELINE)
        
        # Create job configuration
        job_config = DocIQJobConfig(
            job_type=job_type,
            priority=request.priority,
            document_paths=request.documents,
            extraction_options=request.options.get("extraction", {}),
            embedding_options=request.options.get("embedding", {}),
            comparison_options=request.options.get("comparison", {}),
            qa_options=request.options.get("qa", {}),
            metadata={"workflow_type": request.workflow_type}
        )
        
        # Create and start job
        job_id = await job_service.create_job(job_config)
        
        logger.info(f"Started workflow execution: {job_id} (type: {request.workflow_type})")
        
        return {
            "status": "started",
            "job_id": job_id,
            "workflow_type": request.workflow_type,
            "message": "Workflow execution started",
            "documents_count": len(request.documents)
        }
        
    except Exception as e:
        logger.error(f"Workflow execution failed: {str(e)}")
        DocIQErrorHandler.handle_exception(
            e,
            context={"operation": "execute_workflow", "workflow_type": request.workflow_type},
            reraise=False
        )
        raise HTTPException(status_code=500, detail=f"Workflow execution failed: {str(e)}")


# Note: System monitoring endpoints moved to jobs.py


# Note: Job logs and audit endpoints moved to jobs.py


# Enhanced workflow endpoints for multiple document sources

@router.post("/workflow", response_model=Dict[str, Any])
async def create_enhanced_dociq_workflow(
    config: Dict[str, Any],
    background_tasks: BackgroundTasks,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Create DocIQ workflow that can process documents from crawling jobs,
    direct uploads, or URLs.
    
    Args:
        config: DocIQ workflow configuration with multiple document sources
        background_tasks: FastAPI background tasks
        job_service: DocIQ job service
        
    Returns:
        Dict[str, Any]: Workflow creation response
    """
    try:
        # Generate workflow ID
        workflow_id = str(uuid.uuid4())
        
        workflow_name = config.get("workflow_name", f"workflow_{workflow_id[:8]}")
        logger.info(f"Creating DocIQ workflow: {workflow_name}")
        
        # Validate document sources
        document_sources = config.get("document_sources", [])
        if not document_sources:
            raise HTTPException(
                status_code=400,
                detail="At least one document source must be specified"
            )
        
        # Resolve documents from various sources
        resolved_documents = await _resolve_document_sources(document_sources)
        
        if not resolved_documents:
            raise HTTPException(
                status_code=400,
                detail="No valid documents found from specified sources"
            )
        
        # Convert to DocIQ job configuration
        job_config = DocIQJobConfig(
            job_type=_workflow_type_to_job_type(config.get("workflow_type", "batch_extraction")),
            priority=DocIQJobPriority.NORMAL,
            document_paths=[doc.get("file_path", "") for doc in resolved_documents if doc.get("file_path")],
            document_ids=[doc.get("document_id", "") for doc in resolved_documents if doc.get("document_id")],
            extraction_options=config.get("extraction_config", {}),
            embedding_options=config.get("embedding_config", {}),
            parallel_processing=config.get("parallel_processing", True),
            max_concurrent_documents=config.get("max_concurrent_documents", 5),
            metadata={
                "workflow_id": workflow_id,
                "workflow_name": workflow_name,
                "workflow_type": config.get("workflow_type", "batch_extraction"),
                "source_crawl_job_id": config.get("source_crawl_job_id"),
                "document_sources": document_sources,
                "created_by": config.get("created_by"),
                "tags": config.get("tags", [])
            }
        )
        
        # Create DocIQ job
        job_id = await job_service.create_job(job_config)
        
        # Store workflow information
        db = await get_database()
        workflow_doc = {
            "workflow_id": workflow_id,
            "job_id": job_id,
            "workflow_name": workflow_name,
            "workflow_type": config.get("workflow_type", "batch_extraction"),
            "status": "created",
            "document_count": len(resolved_documents),
            "config": config,
            "resolved_documents": resolved_documents,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        await db.dociq_workflows.insert_one(workflow_doc)
        
        logger.info(f"DocIQ workflow created: {workflow_id} with {len(resolved_documents)} documents")
        
        return {
            "workflow_id": workflow_id,
            "workflow_name": workflow_name,
            "workflow_type": config.get("workflow_type", "batch_extraction"),
            "status": "created",
            "document_count": len(resolved_documents),
            "created_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create DocIQ workflow: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create DocIQ workflow: {str(e)}"
        )


@router.get("/workflow/{workflow_id}")
async def get_enhanced_dociq_workflow_status(
    workflow_id: str,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Get DocIQ workflow status including source crawling job if applicable.
    
    Args:
        workflow_id: Workflow identifier
        job_service: DocIQ job service
        
    Returns:
        Dict[str, Any]: Workflow status information
    """
    try:
        # Get workflow from database
        db = await get_database()
        workflow = await db.dociq_workflows.find_one({"workflow_id": workflow_id})
        
        if not workflow:
            raise HTTPException(
                status_code=404,
                detail="Workflow not found"
            )
        
        # Get associated job status
        job_id = workflow.get("job_id")
        job_status = None
        if job_id:
            job_status = job_service.get_job_status(job_id)
        
        # Remove MongoDB ObjectId
        workflow.pop("_id", None)
        
        # Combine workflow and job information
        response = {
            **workflow,
            "job_status": job_status.dict() if job_status else None,
            "last_updated": datetime.utcnow().isoformat()
        }
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get workflow status: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get workflow status: {str(e)}"
        )


async def _resolve_document_sources(sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Resolve documents from various sources (crawl jobs, uploads, URLs).
    
    Args:
        sources: List of document sources to resolve
        
    Returns:
        List[Dict[str, Any]]: Resolved document metadata
    """
    resolved_documents = []
    
    for source in sources:
        try:
            source_type = source.get("source_type")
            source_id = source.get("source_id")
            
            if source_type == "crawl_job":
                # Get documents from crawl job
                crawl_docs = await _get_crawl_job_documents(source_id, source.get("filters"))
                resolved_documents.extend(crawl_docs)
                
            elif source_type == "direct_upload":
                # Process direct upload
                upload_doc = await _process_direct_upload(source_id)
                if upload_doc:
                    resolved_documents.append(upload_doc)
                    
            elif source_type == "url":
                # Download and process URL
                url_doc = await _process_url_document(source_id)
                if url_doc:
                    resolved_documents.append(url_doc)
                    
            elif source_type == "file_path":
                # Process file path
                file_doc = await _process_file_path(source_id)
                if file_doc:
                    resolved_documents.append(file_doc)
                    
        except Exception as e:
            logger.error(f"Failed to resolve document source {source_id}: {e}")
            continue
    
    return resolved_documents


async def _get_crawl_job_documents(
    crawl_job_id: str,
    filters: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """Get documents from a crawl job"""
    try:
        db = await get_database()
        crawl_job = await db.crawl_jobs.find_one({"job_id": crawl_job_id})
        
        if not crawl_job:
            logger.warning(f"Crawl job not found: {crawl_job_id}")
            return []
        
        # Get financial documents if available, otherwise all documents
        documents = crawl_job.get("financial_documents", crawl_job.get("documents", []))
        
        # Apply filters if specified
        if filters:
            filtered_docs = []
            for doc in documents:
                # Apply document type filter
                document_types = filters.get("document_types", [])
                if document_types:
                    doc_type = doc.get("document_type", "unknown")
                    if doc_type not in document_types:
                        continue
                
                # Apply confidence threshold
                min_confidence = filters.get("min_confidence_threshold", 0.0)
                confidence = doc.get("confidence_score", 0.0)
                if confidence < min_confidence:
                    continue
                
                # Apply file size filter
                max_size_mb = filters.get("max_file_size_mb", 100.0)
                file_size_mb = doc.get("file_size_bytes", 0) / (1024 * 1024)
                if file_size_mb > max_size_mb:
                    continue
                
                filtered_docs.append(doc)
            
            documents = filtered_docs
        
        return documents
        
    except Exception as e:
        logger.error(f"Failed to get crawl job documents: {e}")
        return []


async def _process_direct_upload(document_id: str) -> Optional[Dict[str, Any]]:
    """Process direct upload document"""
    try:
        db = await get_database()
        document = await db.dociq_documents.find_one({"document_id": document_id})
        
        if not document:
            logger.warning(f"Upload document not found: {document_id}")
            return None
        
        return {
            "document_id": document_id,
            "source_type": "direct_upload",
            "file_path": document.get("upload_path"),
            "filename": document.get("original_filename"),
            "document_type": document.get("document_type", "unknown"),
            "file_size_bytes": document.get("file_size_bytes", 0),
            "metadata": document.get("metadata", {})
        }
        
    except Exception as e:
        logger.error(f"Failed to process direct upload: {e}")
        return None


async def _process_url_document(url: str) -> Optional[Dict[str, Any]]:
    """Download and process URL document"""
    try:
        import tempfile
        import requests
        from pathlib import Path
        
        # Download document
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Create temporary file
        temp_dir = Path(tempfile.gettempdir()) / "dociq_url_downloads"
        temp_dir.mkdir(exist_ok=True)
        
        filename = url.split("/")[-1] or "downloaded_document"
        temp_file = temp_dir / f"{uuid.uuid4().hex}_{filename}"
        
        with open(temp_file, "wb") as f:
            f.write(response.content)
        
        return {
            "document_id": str(uuid.uuid4()),
            "source_type": "url",
            "source_url": url,
            "file_path": str(temp_file),
            "filename": filename,
            "document_type": "unknown",
            "file_size_bytes": len(response.content),
            "metadata": {
                "content_type": response.headers.get("content-type"),
                "downloaded_at": datetime.utcnow().isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to process URL document: {e}")
        return None


async def _process_file_path(file_path: str) -> Optional[Dict[str, Any]]:
    """Process file path document"""
    try:
        from pathlib import Path
        
        path = Path(file_path)
        if not path.exists():
            logger.warning(f"File not found: {file_path}")
            return None
        
        return {
            "document_id": str(uuid.uuid4()),
            "source_type": "file_path",
            "file_path": file_path,
            "filename": path.name,
            "document_type": "unknown",
            "file_size_bytes": path.stat().st_size,
            "metadata": {
                "file_extension": path.suffix,
                "last_modified": datetime.fromtimestamp(path.stat().st_mtime).isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to process file path: {e}")
        return None


def _workflow_type_to_job_type(workflow_type: str) -> DocIQJobType:
    """Convert workflow type to job type"""
    mapping = {
        "batch_extraction": DocIQJobType.FULL_PIPELINE,
        "real_time_extraction": DocIQJobType.FINANCIAL_EXTRACTION,
        "scheduled_extraction": DocIQJobType.FULL_PIPELINE,
        "comparative_analysis": DocIQJobType.CHANGE_DETECTION
    }
    
    return mapping.get(workflow_type, DocIQJobType.FULL_PIPELINE)