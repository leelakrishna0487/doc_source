"""
DocIQ™ Export API Endpoints

API endpoints for exporting financial data with comprehensive metadata inclusion.
Supports CSV, Excel, and JSON formats with filtering and batch operations.
"""

from fastapi import APIRouter, HTTPException, Query, Depends, BackgroundTasks
from fastapi.responses import StreamingResponse
from typing import List, Optional, Dict, Any
from datetime import date, datetime
from pydantic import BaseModel, Field
import io

from app.services.dociq_export_service import DocIQExportService, ExportFilter
from app.models.pydantic.financial_models import (
    DocIQExtractionResult,
    FilingType,
    PeriodType,
    CurrencyCode
)
from app.services.dociq_job_service import DocIQJobService, get_dociq_job_service
from app.services.dociq_settings_service import DocIQSettingsService, get_dociq_settings_service
from app.db.mongodb import get_database
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/dociq/export", tags=["DocIQ Export"])


class ExportRequest(BaseModel):
    """Request model for document export"""
    document_ids: List[str] = Field(..., description="List of document IDs to export")
    format: str = Field(..., description="Export format: csv, excel, json")
    include_metadata: bool = Field(default=True, description="Include comprehensive metadata")
    include_validation_details: bool = Field(default=True, description="Include validation errors/warnings")
    aggregate_metadata: bool = Field(default=True, description="Aggregate metadata across documents")


class BatchExportRequest(BaseModel):
    """Request model for batch export with filtering"""
    format: str = Field(..., description="Export format: csv, excel, json")
    include_metadata: bool = Field(default=True, description="Include comprehensive metadata")
    aggregate_metadata: bool = Field(default=True, description="Aggregate metadata across documents")
    
    # Filter criteria
    filing_types: Optional[List[FilingType]] = Field(None, description="Filter by filing types")
    period_types: Optional[List[PeriodType]] = Field(None, description="Filter by period types")
    languages: Optional[List[str]] = Field(None, description="Filter by languages")
    currencies: Optional[List[CurrencyCode]] = Field(None, description="Filter by currencies")
    date_range_start: Optional[date] = Field(None, description="Start date for filing date filter")
    date_range_end: Optional[date] = Field(None, description="End date for filing date filter")
    amendment_status: Optional[bool] = Field(None, description="Filter by amendment status")
    preliminary_status: Optional[bool] = Field(None, description="Filter by preliminary status")
    audit_status: Optional[bool] = Field(None, description="Filter by audit status")
    company_tickers: Optional[List[str]] = Field(None, description="Filter by company tickers")
    confidence_threshold: Optional[float] = Field(None, ge=0.0, le=1.0, description="Minimum confidence threshold")


class ScheduledExportRequest(BaseModel):
    """Request model for scheduled export"""
    name: str = Field(..., description="Export schedule name")
    format: str = Field(..., description="Export format: csv, excel, json")
    schedule_cron: str = Field(..., description="Cron expression for schedule")
    filter_criteria: BatchExportRequest = Field(..., description="Export filter criteria")
    notification_email: Optional[str] = Field(None, description="Email for export notifications")


class ExportStatus(BaseModel):
    """Export status response"""
    export_id: str
    status: str  # pending, processing, completed, failed
    created_at: datetime
    completed_at: Optional[datetime] = None
    document_count: Optional[int] = None
    file_size_bytes: Optional[int] = None
    download_url: Optional[str] = None
    error_message: Optional[str] = None


# Initialize services
export_service = DocIQExportService()


# Dependency Functions

async def get_job_service() -> DocIQJobService:
    """Get DocIQ™ job service instance"""
    db = await get_database()
    settings_service = await get_dociq_settings_service(db)
    return await get_dociq_job_service(settings_service)


@router.post("/single/{document_id}")
async def export_single_document(
    document_id: str,
    format: str = Query(..., description="Export format: csv, excel, json"),
    include_metadata: bool = Query(True, description="Include comprehensive metadata"),
    include_validation_details: bool = Query(True, description="Include validation errors/warnings"),
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Export a single document's financial data
    
    Args:
        document_id: Document ID to export
        format: Export format (csv, excel, json)
        include_metadata: Include comprehensive metadata
        include_validation_details: Include validation errors/warnings
        
    Returns:
        StreamingResponse with exported data
    """
    try:
        # Validate format
        if format.lower() not in ['csv', 'excel', 'json']:
            raise HTTPException(status_code=400, detail="Invalid format. Must be csv, excel, or json")
        
        # Get document data
        document_data = await job_service.get_extraction_result(document_id)
        if not document_data:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Export data
        exported_data = export_service.export_single_document(
            data=document_data,
            format=format,
            include_metadata=include_metadata,
            include_validation_details=include_validation_details
        )
        
        # Determine content type and filename
        content_type, file_extension = _get_content_type_and_extension(format)
        filename = f"dociq_export_{document_id[:8]}.{file_extension}"
        
        # Create streaming response
        return StreamingResponse(
            io.BytesIO(exported_data),
            media_type=content_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except Exception as e:
        logger.error(f"Error exporting single document {document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@router.post("/batch")
async def export_batch_documents(
    request: ExportRequest,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Export multiple documents
    
    Args:
        request: Export request with document IDs and options
        
    Returns:
        StreamingResponse with exported data
    """
    try:
        # Validate format
        if request.format.lower() not in ['csv', 'excel', 'json']:
            raise HTTPException(status_code=400, detail="Invalid format. Must be csv, excel, or json")
        
        # Get document data
        documents = []
        for doc_id in request.document_ids:
            doc_data = await job_service.get_extraction_result(doc_id)
            if doc_data:
                documents.append(doc_data)
        
        if not documents:
            raise HTTPException(status_code=404, detail="No valid documents found")
        
        # Export data
        exported_data = export_service.export_batch_documents(
            documents=documents,
            format=request.format,
            include_metadata=request.include_metadata,
            aggregate_metadata=request.aggregate_metadata
        )
        
        # Determine content type and filename
        if len(documents) > 1 and request.format.lower() == 'csv':
            content_type = "application/zip"
            file_extension = "zip"
        else:
            content_type, file_extension = _get_content_type_and_extension(request.format)
        
        filename = f"dociq_batch_export_{len(documents)}_docs.{file_extension}"
        
        # Create streaming response
        return StreamingResponse(
            io.BytesIO(exported_data),
            media_type=content_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except Exception as e:
        logger.error(f"Error exporting batch documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch export failed: {str(e)}")


@router.post("/filtered")
async def export_filtered_documents(
    request: BatchExportRequest,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Export documents with metadata-based filtering
    
    Args:
        request: Batch export request with filter criteria
        
    Returns:
        StreamingResponse with exported data
    """
    try:
        # Validate format
        if request.format.lower() not in ['csv', 'excel', 'json']:
            raise HTTPException(status_code=400, detail="Invalid format. Must be csv, excel, or json")
        
        # Create export filter
        date_range = None
        if request.date_range_start and request.date_range_end:
            date_range = (request.date_range_start, request.date_range_end)
        
        export_filter = ExportFilter(
            filing_types=request.filing_types,
            period_types=request.period_types,
            languages=request.languages,
            currencies=request.currencies,
            date_range=date_range,
            amendment_status=request.amendment_status,
            preliminary_status=request.preliminary_status,
            audit_status=request.audit_status,
            company_tickers=request.company_tickers,
            confidence_threshold=request.confidence_threshold
        )
        
        # Get all documents (this would typically come from a database query)
        all_documents = await job_service.get_all_extraction_results()
        
        if not all_documents:
            raise HTTPException(status_code=404, detail="No documents found")
        
        # Export with filtering
        exported_data = export_service.export_batch_documents(
            documents=all_documents,
            format=request.format,
            export_filter=export_filter,
            include_metadata=request.include_metadata,
            aggregate_metadata=request.aggregate_metadata
        )
        
        # Determine content type and filename
        if request.format.lower() == 'csv':
            content_type = "application/zip"
            file_extension = "zip"
        else:
            content_type, file_extension = _get_content_type_and_extension(request.format)
        
        filename = f"dociq_filtered_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"
        
        # Create streaming response
        return StreamingResponse(
            io.BytesIO(exported_data),
            media_type=content_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except Exception as e:
        logger.error(f"Error exporting filtered documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Filtered export failed: {str(e)}")


@router.post("/schedule")
async def create_scheduled_export(
    request: ScheduledExportRequest,
    background_tasks: BackgroundTasks,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Create a scheduled export job
    
    Args:
        request: Scheduled export request
        background_tasks: FastAPI background tasks
        
    Returns:
        Export schedule confirmation
    """
    try:
        # Validate cron expression (basic validation)
        if not _validate_cron_expression(request.schedule_cron):
            raise HTTPException(status_code=400, detail="Invalid cron expression")
        
        # Create scheduled export job
        schedule_id = await job_service.create_scheduled_export(
            name=request.name,
            format=request.format,
            schedule_cron=request.schedule_cron,
            filter_criteria=request.filter_criteria.model_dump(),
            notification_email=request.notification_email
        )
        
        return {
            "schedule_id": schedule_id,
            "name": request.name,
            "status": "scheduled",
            "next_run": _get_next_cron_run(request.schedule_cron),
            "created_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error creating scheduled export: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create scheduled export: {str(e)}")


@router.get("/schedules")
async def list_scheduled_exports(
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    List all scheduled export jobs
    
    Returns:
        List of scheduled export jobs
    """
    try:
        schedules = await job_service.get_scheduled_exports()
        return {"schedules": schedules}
        
    except Exception as e:
        logger.error(f"Error listing scheduled exports: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list scheduled exports: {str(e)}")


@router.delete("/schedule/{schedule_id}")
async def delete_scheduled_export(
    schedule_id: str,
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Delete a scheduled export job
    
    Args:
        schedule_id: Schedule ID to delete
        
    Returns:
        Deletion confirmation
    """
    try:
        success = await job_service.delete_scheduled_export(schedule_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Scheduled export not found")
        
        return {
            "schedule_id": schedule_id,
            "status": "deleted",
            "deleted_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error deleting scheduled export {schedule_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete scheduled export: {str(e)}")


@router.get("/status/{export_id}")
async def get_export_status(
    export_id: str,
    job_service: DocIQJobService = Depends(get_job_service)
) -> ExportStatus:
    """
    Get the status of an export job
    
    Args:
        export_id: Export job ID
        
    Returns:
        Export status information
    """
    try:
        status = await job_service.get_export_status(export_id)
        
        if not status:
            raise HTTPException(status_code=404, detail="Export job not found")
        
        return ExportStatus(**status)
        
    except Exception as e:
        logger.error(f"Error getting export status {export_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get export status: {str(e)}")


@router.get("/formats")
async def get_supported_formats():
    """
    Get list of supported export formats
    
    Returns:
        List of supported formats with descriptions
    """
    return {
        "formats": [
            {
                "format": "csv",
                "description": "Comma-separated values format",
                "supports_batch": True,
                "supports_metadata": True,
                "file_extension": "csv"
            },
            {
                "format": "excel",
                "description": "Microsoft Excel format with multiple sheets",
                "supports_batch": True,
                "supports_metadata": True,
                "file_extension": "xlsx"
            },
            {
                "format": "json",
                "description": "JavaScript Object Notation format",
                "supports_batch": True,
                "supports_metadata": True,
                "file_extension": "json"
            }
        ]
    }


@router.get("/filters")
async def get_available_filters(
    job_service: DocIQJobService = Depends(get_job_service)
):
    """
    Get available filter options for exports
    
    Returns:
        Available filter options
    """
    try:
        # Get unique values from existing documents
        filter_options = await job_service.get_export_filter_options()
        
        return {
            "filing_types": [ft.value for ft in FilingType],
            "period_types": [pt.value for pt in PeriodType],
            "currencies": [cc.value for cc in CurrencyCode],
            "available_languages": filter_options.get("languages", []),
            "available_companies": filter_options.get("companies", []),
            "available_tickers": filter_options.get("tickers", []),
            "date_range": filter_options.get("date_range", {}),
            "confidence_range": {"min": 0.0, "max": 1.0}
        }
        
    except Exception as e:
        logger.error(f"Error getting available filters: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get available filters: {str(e)}")


def _get_content_type_and_extension(format: str) -> tuple[str, str]:
    """Get content type and file extension for format"""
    format_map = {
        'csv': ('text/csv', 'csv'),
        'excel': ('application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'xlsx'),
        'json': ('application/json', 'json')
    }
    return format_map.get(format.lower(), ('application/octet-stream', 'bin'))


def _validate_cron_expression(cron_expr: str) -> bool:
    """Basic cron expression validation"""
    try:
        parts = cron_expr.split()
        if len(parts) != 5:
            return False
        
        # Basic validation - would use croniter or similar library in production
        return True
    except:
        return False


def _get_next_cron_run(cron_expr: str) -> str:
    """Get next run time for cron expression"""
    # This would use croniter or similar library in production
    return "Next run calculation not implemented"