"""
DocIQ™ Extraction API Endpoints

API endpoints for financial data extraction including:
- Document extraction requests
- Extraction status tracking
- Results retrieval and export
- Validation and error handling
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from datetime import datetime

from app.agents.dociq_financial_extraction_agent import DocIQFinancialExtractionAgent
from app.models.pydantic.financial_models import (
    DocIQExtractionResult,
    BalanceSheetSchema,
    IncomeStatementSchema,
    CashFlowStatementSchema,
    DocumentMetadata
)
from app.services.dociq_settings_service import DocIQSettingsService, get_dociq_settings_service
from app.services.dociq_job_service import DocIQJobService, get_dociq_job_service
from app.agents.dociq_orchestrator import DocIQJobConfig, DocIQJobType, DocIQJobPriority
from app.db.mongodb import get_database
from app.utils.logger import get_logger
from app.utils.dociq_errors import DocIQProcessingError, DocIQErrorHandler

router = APIRouter(prefix="/dociq/extraction", tags=["DocIQ Extraction"])
logger = get_logger(__name__)


# Request/Response Models

class ExtractionRequest(BaseModel):
    """Request model for financial data extraction"""
    document_path: Optional[str] = None
    document_id: Optional[str] = None
    extraction_type: str = Field(default="full", description="Type of extraction: full, balance_sheet, income_statement, cash_flow")
    validation_level: str = Field(default="strict", description="Validation level: strict, moderate, lenient")
    include_metadata: bool = True
    include_raw_data: bool = False
    priority: DocIQJobPriority = DocIQJobPriority.NORMAL


class ExtractionResponse(BaseModel):
    """Response model for extraction request"""
    extraction_id: str
    job_id: str
    status: str
    message: str
    estimated_completion_time: Optional[datetime] = None


class ExtractionResultResponse(BaseModel):
    """Response model for extraction results"""
    extraction_id: str
    job_id: str
    status: str
    extraction_result: Optional[DocIQExtractionResult] = None
    processing_time_seconds: Optional[float] = None
    validation_errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class ExtractionStatusResponse(BaseModel):
    """Response model for extraction status"""
    extraction_id: str
    job_id: str
    status: str
    progress_percentage: float
    current_step: str
    estimated_remaining_seconds: Optional[float] = None
    documents_processed: int = 0
    total_documents: int = 0
    last_updated: datetime


class BatchExtractionRequest(BaseModel):
    """Request model for batch extraction"""
    documents: List[str] = Field(..., description="List of document paths or IDs")
    extraction_type: str = Field(default="full", description="Type of extraction")
    validation_level: str = Field(default="strict", description="Validation level")
    parallel_processing: bool = True
    max_concurrent_documents: int = 3
    priority: DocIQJobPriority = DocIQJobPriority.NORMAL


class BatchExtractionResponse(BaseModel):
    """Response model for batch extraction"""
    batch_id: str
    job_id: str
    status: str
    total_documents: int
    message: str


class ExtractionExportRequest(BaseModel):
    """Request model for exporting extraction results"""
    extraction_ids: List[str] = Field(..., description="List of extraction IDs to export")
    export_format: str = Field(default="json", description="Export format: json, csv, excel")
    include_metadata: bool = True
    include_validation_info: bool = False


# Dependency Functions

async def get_extraction_agent() -> DocIQFinancialExtractionAgent:
    """Get DocIQ™ financial extraction agent"""
    db = await get_database()
    settings_service = await get_dociq_settings_service(db)
    settings = await settings_service.get_settings()
    return DocIQFinancialExtractionAgent(settings)


async def get_job_service() -> DocIQJobService:
    """Get DocIQ™ job service instance"""
    db = await get_database()
    settings_service = await get_dociq_settings_service(db)
    return await get_dociq_job_service(settings_service)


# Extraction Endpoints

@router.post("/extract", response_model=ExtractionResponse)
async def extract_financial_data(
    request: ExtractionRequest,
    background_tasks: BackgroundTasks,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Extract financial data from a single document.
    
    Args:
        request: Extraction request
        background_tasks: FastAPI background tasks
        job_service: DocIQ™ job service
        
    Returns:
        ExtractionResponse with extraction details
    """
    try:
        import uuid
        
        # Validate input
        if not request.document_path and not request.document_id:
            raise HTTPException(
                status_code=400,
                detail="Either document_path or document_id must be provided"
            )
        
        # Generate extraction ID
        extraction_id = str(uuid.uuid4())
        
        # Determine document to process
        documents = []
        if request.document_path:
            documents.append(request.document_path)
        if request.document_id:
            # Convert document ID to path by looking up in database
            db = await get_database()
            doc_info = await db.dociq_documents.find_one({"document_id": request.document_id})
            if doc_info:
                documents.append(doc_info["upload_path"])
            else:
                raise HTTPException(status_code=404, detail="Document not found")
        
        # Create job configuration
        job_config = DocIQJobConfig(
            job_type=DocIQJobType.FINANCIAL_EXTRACTION,
            priority=request.priority,
            document_paths=documents,
            extraction_options={
                "extraction_id": extraction_id,
                "extraction_type": request.extraction_type,
                "validation_level": request.validation_level,
                "include_metadata": request.include_metadata,
                "include_raw_data": request.include_raw_data
            },
            metadata={"extraction_id": extraction_id}
        )
        
        # Create and start job
        job_id = await job_service.create_job(job_config)
        
        logger.info(f"Started financial extraction: {extraction_id} (job: {job_id})")
        
        return ExtractionResponse(
            extraction_id=extraction_id,
            job_id=job_id,
            status="started",
            message="Financial extraction started",
            estimated_completion_time=None  # Could be calculated based on document size
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Financial extraction failed: {str(e)}")
        DocIQErrorHandler.handle_exception(
            e,
            context={"operation": "extract_financial_data"},
            reraise=False
        )
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")


@router.post("/extract/batch", response_model=BatchExtractionResponse)
async def extract_batch(
    request: BatchExtractionRequest,
    background_tasks: BackgroundTasks,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Extract financial data from multiple documents in batch.
    
    Args:
        request: Batch extraction request
        background_tasks: FastAPI background tasks
        job_service: DocIQ™ job service
        
    Returns:
        BatchExtractionResponse with batch details
    """
    try:
        import uuid
        
        if not request.documents:
            raise HTTPException(status_code=400, detail="No documents provided")
        
        # Generate batch ID
        batch_id = str(uuid.uuid4())
        
        # Create job configuration
        job_config = DocIQJobConfig(
            job_type=DocIQJobType.FINANCIAL_EXTRACTION,
            priority=request.priority,
            document_paths=request.documents,
            extraction_options={
                "batch_id": batch_id,
                "extraction_type": request.extraction_type,
                "validation_level": request.validation_level
            },
            parallel_processing=request.parallel_processing,
            max_concurrent_documents=request.max_concurrent_documents,
            metadata={"batch_id": batch_id, "batch_size": len(request.documents)}
        )
        
        # Create and start job
        job_id = await job_service.create_job(job_config)
        
        logger.info(f"Started batch extraction: {batch_id} (job: {job_id}, documents: {len(request.documents)})")
        
        return BatchExtractionResponse(
            batch_id=batch_id,
            job_id=job_id,
            status="started",
            total_documents=len(request.documents),
            message="Batch extraction started"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Batch extraction failed: {str(e)}")
        DocIQErrorHandler.handle_exception(
            e,
            context={"operation": "extract_batch", "document_count": len(request.documents)},
            reraise=False
        )
        raise HTTPException(status_code=500, detail=f"Batch extraction failed: {str(e)}")


@router.get("/extract/{extraction_id}/status", response_model=ExtractionStatusResponse)
async def get_extraction_status(
    extraction_id: str,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Get status of a financial extraction.
    
    Args:
        extraction_id: Extraction identifier
        job_service: DocIQ™ job service
        
    Returns:
        ExtractionStatusResponse with status details
    """
    try:
        # Find job by extraction ID in metadata
        jobs = job_service.list_jobs(limit=1000)  # Get all jobs to search
        
        target_job = None
        for job in jobs:
            if job.job_id in job_service.jobs:
                job_config = job_service.jobs[job.job_id]
                if job_config.metadata.get("extraction_id") == extraction_id:
                    target_job = job
                    break
        
        if not target_job:
            raise HTTPException(status_code=404, detail="Extraction not found")
        
        # Get progress information
        progress = job_service.get_job_progress(target_job.job_id)
        
        return ExtractionStatusResponse(
            extraction_id=extraction_id,
            job_id=target_job.job_id,
            status=target_job.status.value,
            progress_percentage=progress.percentage if progress else 0.0,
            current_step=progress.current_step if progress else "unknown",
            estimated_remaining_seconds=progress.estimated_remaining_seconds if progress else None,
            documents_processed=progress.documents_processed if progress else 0,
            total_documents=progress.total_documents if progress else 0,
            last_updated=progress.last_updated if progress else datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting extraction status {extraction_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting extraction status: {str(e)}")


@router.get("/extract/{extraction_id}/result", response_model=ExtractionResultResponse)
async def get_extraction_result(
    extraction_id: str,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Get results of a completed financial extraction.
    
    Args:
        extraction_id: Extraction identifier
        job_service: DocIQ™ job service
        
    Returns:
        ExtractionResultResponse with extraction results
    """
    try:
        # Find job by extraction ID
        jobs = job_service.list_jobs(limit=1000)
        
        target_job = None
        for job in jobs:
            if job.job_id in job_service.jobs:
                job_config = job_service.jobs[job.job_id]
                if job_config.metadata.get("extraction_id") == extraction_id:
                    target_job = job
                    break
        
        if not target_job:
            raise HTTPException(status_code=404, detail="Extraction not found")
        
        # Get job result
        job_result = job_service.job_results.get(target_job.job_id)
        
        if not job_result:
            if target_job.status.value in ["pending", "running"]:
                raise HTTPException(status_code=202, detail="Extraction still in progress")
            else:
                raise HTTPException(status_code=404, detail="Extraction result not found")
        
        # Extract the financial extraction result
        extraction_result = None
        if job_result.extraction_results:
            extraction_result = job_result.extraction_results[0]  # Get first result
        
        return ExtractionResultResponse(
            extraction_id=extraction_id,
            job_id=target_job.job_id,
            status=job_result.status.value,
            extraction_result=extraction_result,
            processing_time_seconds=job_result.duration_seconds,
            validation_errors=[],  # Would be populated from job result
            warnings=[]  # Would be populated from job result
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting extraction result {extraction_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting extraction result: {str(e)}")


@router.post("/extract/export")
async def export_extraction_results(
    request: ExtractionExportRequest,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Export extraction results in various formats.
    
    Args:
        request: Export request
        job_service: DocIQ™ job service
        
    Returns:
        Export file or download link
    """
    try:
        if not request.extraction_ids:
            raise HTTPException(status_code=400, detail="No extraction IDs provided")
        
        # Collect extraction results
        results = []
        for extraction_id in request.extraction_ids:
            # Find and get result (similar to get_extraction_result)
            jobs = job_service.list_jobs(limit=1000)
            
            target_job = None
            for job in jobs:
                if job.job_id in job_service.jobs:
                    job_config = job_service.jobs[job.job_id]
                    if job_config.metadata.get("extraction_id") == extraction_id:
                        target_job = job
                        break
            
            if target_job:
                job_result = job_service.job_results.get(target_job.job_id)
                if job_result and job_result.extraction_results:
                    results.extend(job_result.extraction_results)
        
        if not results:
            raise HTTPException(status_code=404, detail="No extraction results found")
        
        # Format results based on export format
        if request.export_format.lower() == "json":
            export_data = {
                "extraction_results": [result.dict() for result in results],
                "export_metadata": {
                    "export_time": datetime.utcnow().isoformat(),
                    "total_results": len(results),
                    "include_metadata": request.include_metadata,
                    "include_validation_info": request.include_validation_info
                }
            }
            return export_data
        
        elif request.export_format.lower() == "csv":
            # Convert to CSV format (simplified)
            import csv
            import io
            
            output = io.StringIO()
            writer = csv.writer(output)
            
            # Write headers
            headers = ["extraction_id", "document_id", "company_name", "period_ended"]
            if request.include_metadata:
                headers.extend(["filing_date", "filing_type", "language"])
            writer.writerow(headers)
            
            # Write data rows
            for result in results:
                row = [
                    result.extraction_metadata.extraction_id if result.extraction_metadata else "",
                    result.document_metadata.document_id if result.document_metadata else "",
                    result.document_metadata.company_name if result.document_metadata else "",
                    result.document_metadata.period_ended.isoformat() if result.document_metadata and result.document_metadata.period_ended else ""
                ]
                
                if request.include_metadata and result.document_metadata:
                    row.extend([
                        result.document_metadata.filing_date.isoformat() if result.document_metadata.filing_date else "",
                        result.document_metadata.filing_type.value if result.document_metadata.filing_type else "",
                        result.document_metadata.language
                    ])
                
                writer.writerow(row)
            
            csv_content = output.getvalue()
            output.close()
            
            return {
                "format": "csv",
                "content": csv_content,
                "filename": f"dociq_extraction_results_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
            }
        
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported export format: {request.export_format}")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting extraction results: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


# Validation Endpoints

@router.post("/validate/{extraction_id}")
async def validate_extraction_result(
    extraction_id: str,
    validation_level: str = "strict",
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Validate extraction results against schema and business rules.
    
    Args:
        extraction_id: Extraction identifier
        validation_level: Validation level (strict, moderate, lenient)
        job_service: DocIQ™ job service
        
    Returns:
        Validation results
    """
    try:
        # Get extraction result
        result_response = await get_extraction_result(extraction_id, job_service)
        
        if not result_response.extraction_result:
            raise HTTPException(status_code=404, detail="Extraction result not found")
        
        extraction_result = result_response.extraction_result
        
        # Perform validation
        validation_errors = []
        validation_warnings = []
        
        # Schema validation (already done by Pydantic, but we can add business rules)
        if extraction_result.balance_sheet:
            # Example: Check if assets equal liabilities + equity
            bs = extraction_result.balance_sheet
            if bs.total_assets and bs.total_liabilities_and_equity:
                if abs(bs.total_assets.amount - bs.total_liabilities_and_equity.amount) > 1000:  # Allow small rounding differences
                    validation_errors.append("Balance sheet does not balance: Assets != Liabilities + Equity")
        
        if extraction_result.income_statement:
            # Example: Check if revenue is positive for most companies
            is_stmt = extraction_result.income_statement
            if is_stmt.total_revenue and is_stmt.total_revenue.amount < 0:
                validation_warnings.append("Negative revenue detected - please verify")
        
        # Calculate validation score
        total_checks = 10  # Example total number of validation checks
        failed_checks = len(validation_errors)
        validation_score = max(0, (total_checks - failed_checks) / total_checks)
        
        return {
            "extraction_id": extraction_id,
            "validation_level": validation_level,
            "validation_score": validation_score,
            "is_valid": len(validation_errors) == 0,
            "errors": validation_errors,
            "warnings": validation_warnings,
            "validation_timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error validating extraction {extraction_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")


# Statistics and Analytics Endpoints

@router.get("/stats")
async def get_extraction_statistics(
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Get extraction statistics and analytics.
    
    Args:
        job_service: DocIQ™ job service
        
    Returns:
        Extraction statistics
    """
    try:
        # Get all extraction jobs
        all_jobs = job_service.list_jobs(job_type_filter=DocIQJobType.FINANCIAL_EXTRACTION, limit=1000)
        
        # Calculate statistics
        total_extractions = len(all_jobs)
        completed_extractions = len([job for job in all_jobs if job.status.value == "completed"])
        failed_extractions = len([job for job in all_jobs if job.status.value == "failed"])
        running_extractions = len([job for job in all_jobs if job.status.value == "running"])
        
        # Calculate success rate
        success_rate = (completed_extractions / total_extractions * 100) if total_extractions > 0 else 0
        
        # Get processing times for completed jobs
        processing_times = []
        for job in all_jobs:
            if job.status.value == "completed":
                metrics = job_service.get_job_metrics(job.job_id)
                if metrics and metrics.duration_seconds:
                    processing_times.append(metrics.duration_seconds)
        
        avg_processing_time = sum(processing_times) / len(processing_times) if processing_times else 0
        
        return {
            "total_extractions": total_extractions,
            "completed_extractions": completed_extractions,
            "failed_extractions": failed_extractions,
            "running_extractions": running_extractions,
            "success_rate_percentage": success_rate,
            "average_processing_time_seconds": avg_processing_time,
            "statistics_timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting extraction statistics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting statistics: {str(e)}")