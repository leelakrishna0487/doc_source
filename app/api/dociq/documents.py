"""
DocIQ™ Documents API
Handles document upload, management, and metadata operations.
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from datetime import datetime
import os
import uuid
import shutil
from pathlib import Path

from app.models.pydantic.financial_models import DocumentMetadata
from app.services.dociq_settings_service import DocIQSettingsService, get_dociq_settings_service
from app.db.mongodb import get_database
from app.utils.logger import get_logger
from app.utils.dociq_errors import DocIQProcessingError, DocIQErrorHandler

router = APIRouter(prefix="/dociq/documents", tags=["DocIQ Documents"])
logger = get_logger(__name__)

# Request/Response Models

class DocumentUploadResponse(BaseModel):
    """Response model for document upload"""
    document_id: str
    filename: str
    original_filename: str
    file_size: int
    mime_type: str
    upload_path: str
    status: str
    message: str
    upload_timestamp: datetime


class DocumentListResponse(BaseModel):
    """Response model for document listing"""
    documents: List[DocumentMetadata]
    total_count: int
    page: int
    limit: int


class DocumentUpdateRequest(BaseModel):
    """Request model for document updates"""
    filename: Optional[str] = None
    document_type: Optional[str] = None
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None


# Helper Functions

def get_upload_directory() -> Path:
    """Get the upload directory path"""
    upload_dir = Path("./uploads/dociq")
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir


def get_allowed_file_types() -> List[str]:
    """Get list of allowed file types"""
    return [
        "application/pdf",
        "text/plain",
        "text/csv",
        "application/vnd.ms-excel",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ]


def validate_file_type(file: UploadFile) -> bool:
    """Validate if file type is allowed"""
    allowed_types = get_allowed_file_types()
    return file.content_type in allowed_types


def get_file_extension(filename: str) -> str:
    """Get file extension from filename"""
    return Path(filename).suffix.lower()


# Document Upload Endpoints

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form(default="financial"),
    tags: Optional[str] = Form(default=None),
    db = Depends(get_database)
):
    """
    Upload a document for processing.
    
    Args:
        file: The uploaded file
        document_type: Type of document (financial, legal, other)
        tags: Comma-separated tags for the document
        db: Database connection
        
    Returns:
        DocumentUploadResponse with upload details
    """
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        if not validate_file_type(file):
            raise HTTPException(
                status_code=400, 
                detail=f"File type {file.content_type} not supported. Allowed types: {', '.join(get_allowed_file_types())}"
            )
        
        # Generate document ID and paths
        document_id = str(uuid.uuid4())
        upload_dir = get_upload_directory()
        file_extension = get_file_extension(file.filename)
        stored_filename = f"{document_id}{file_extension}"
        upload_path = upload_dir / stored_filename
        
        # Save file
        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Get file size
        file_size = upload_path.stat().st_size
        
        # Parse tags
        tag_list = []
        if tags:
            tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()]
        
        # Create document metadata
        document_metadata = {
            "document_id": document_id,
            "filename": stored_filename,
            "original_filename": file.filename,
            "file_size": file_size,
            "mime_type": file.content_type,
            "document_type": document_type,
            "upload_path": str(upload_path),
            "upload_timestamp": datetime.utcnow(),
            "status": "uploaded",
            "tags": tag_list,
            "metadata": {
                "uploader": "api",
                "processing_status": "pending"
            }
        }
        
        # Store in database
        await db.dociq_documents.insert_one(document_metadata)
        
        logger.info(f"Document uploaded successfully: {document_id} ({file.filename})")
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=stored_filename,
            original_filename=file.filename,
            file_size=file_size,
            mime_type=file.content_type,
            upload_path=str(upload_path),
            status="uploaded",
            message="Document uploaded successfully",
            upload_timestamp=document_metadata["upload_timestamp"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document upload failed: {str(e)}")
        DocIQErrorHandler.handle_exception(
            e,
            context={"operation": "upload_document", "filename": file.filename if file else "unknown"},
            reraise=False
        )
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    document_type: Optional[str] = None,
    status: Optional[str] = None,
    tags: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    db = Depends(get_database)
):
    """
    List uploaded documents with filtering.
    
    Args:
        document_type: Filter by document type
        status: Filter by status
        tags: Filter by tags (comma-separated)
        page: Page number
        limit: Items per page
        db: Database connection
        
    Returns:
        DocumentListResponse with document list
    """
    try:
        # Build query filter
        query_filter = {}
        
        if document_type:
            query_filter["document_type"] = document_type
        
        if status:
            query_filter["status"] = status
        
        if tags:
            tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()]
            query_filter["tags"] = {"$in": tag_list}
        
        # Calculate pagination
        skip = (page - 1) * limit
        
        # Get documents
        cursor = db.dociq_documents.find(query_filter).skip(skip).limit(limit)
        documents = await cursor.to_list(length=limit)
        
        # Get total count
        total_count = await db.dociq_documents.count_documents(query_filter)
        
        # Convert to response format
        document_list = []
        for doc in documents:
            # Convert MongoDB document to DocumentMetadata format
            doc_metadata = DocumentMetadata(
                document_id=doc["document_id"],
                filename=doc["filename"],
                original_filename=doc["original_filename"],
                file_size=doc["file_size"],
                mime_type=doc["mime_type"],
                document_type=doc["document_type"],
                upload_timestamp=doc["upload_timestamp"],
                status=doc["status"],
                tags=doc.get("tags", []),
                metadata=doc.get("metadata", {})
            )
            document_list.append(doc_metadata)
        
        return DocumentListResponse(
            documents=document_list,
            total_count=total_count,
            page=page,
            limit=limit
        )
        
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")


@router.get("/{document_id}", response_model=DocumentMetadata)
async def get_document(
    document_id: str,
    db = Depends(get_database)
):
    """
    Get document metadata by ID.
    
    Args:
        document_id: Document identifier
        db: Database connection
        
    Returns:
        DocumentMetadata
    """
    try:
        # Find document
        doc = await db.dociq_documents.find_one({"document_id": document_id})
        
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Convert to response format
        return DocumentMetadata(
            document_id=doc["document_id"],
            filename=doc["filename"],
            original_filename=doc["original_filename"],
            file_size=doc["file_size"],
            mime_type=doc["mime_type"],
            document_type=doc["document_type"],
            upload_timestamp=doc["upload_timestamp"],
            status=doc["status"],
            tags=doc.get("tags", []),
            metadata=doc.get("metadata", {})
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting document {document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting document: {str(e)}")


@router.put("/{document_id}", response_model=DocumentMetadata)
async def update_document(
    document_id: str,
    update_request: DocumentUpdateRequest,
    db = Depends(get_database)
):
    """
    Update document metadata.
    
    Args:
        document_id: Document identifier
        update_request: Update request
        db: Database connection
        
    Returns:
        Updated DocumentMetadata
    """
    try:
        # Check if document exists
        existing_doc = await db.dociq_documents.find_one({"document_id": document_id})
        if not existing_doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Build update data
        update_data = {}
        
        if update_request.filename:
            update_data["filename"] = update_request.filename
        
        if update_request.document_type:
            update_data["document_type"] = update_request.document_type
        
        if update_request.tags is not None:
            update_data["tags"] = update_request.tags
        
        if update_request.metadata:
            # Merge with existing metadata
            existing_metadata = existing_doc.get("metadata", {})
            existing_metadata.update(update_request.metadata)
            update_data["metadata"] = existing_metadata
        
        if update_data:
            update_data["last_modified"] = datetime.utcnow()
            
            # Update document
            await db.dociq_documents.update_one(
                {"document_id": document_id},
                {"$set": update_data}
            )
        
        # Return updated document
        return await get_document(document_id, db)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating document {document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating document: {str(e)}")


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    db = Depends(get_database)
):
    """
    Delete a document and its file.
    
    Args:
        document_id: Document identifier
        db: Database connection
        
    Returns:
        Success message
    """
    try:
        # Find document
        doc = await db.dociq_documents.find_one({"document_id": document_id})
        
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Delete file if it exists
        upload_path = Path(doc["upload_path"])
        if upload_path.exists():
            upload_path.unlink()
            logger.info(f"Deleted file: {upload_path}")
        
        # Delete from database
        await db.dociq_documents.delete_one({"document_id": document_id})
        
        logger.info(f"Document deleted: {document_id}")
        
        return {"message": "Document deleted successfully", "document_id": document_id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document {document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")


@router.get("/{document_id}/download")
async def download_document(
    document_id: str,
    db = Depends(get_database)
):
    """
    Download a document file.
    
    Args:
        document_id: Document identifier
        db: Database connection
        
    Returns:
        File download response
    """
    try:
        # Find document
        doc = await db.dociq_documents.find_one({"document_id": document_id})
        
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Check if file exists
        upload_path = Path(doc["upload_path"])
        if not upload_path.exists():
            raise HTTPException(status_code=404, detail="Document file not found")
        
        # Return file
        return FileResponse(
            path=str(upload_path),
            filename=doc["original_filename"],
            media_type=doc["mime_type"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading document {document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error downloading document: {str(e)}")


# Statistics Endpoints

@router.get("/stats/summary")
async def get_document_statistics(
    db = Depends(get_database)
):
    """
    Get document statistics summary.
    
    Args:
        db: Database connection
        
    Returns:
        Document statistics
    """
    try:
        # Get total documents
        total_documents = await db.dociq_documents.count_documents({})
        
        # Get documents by type
        type_pipeline = [
            {"$group": {"_id": "$document_type", "count": {"$sum": 1}}}
        ]
        type_counts = {}
        async for result in db.dociq_documents.aggregate(type_pipeline):
            type_counts[result["_id"]] = result["count"]
        
        # Get documents by status
        status_pipeline = [
            {"$group": {"_id": "$status", "count": {"$sum": 1}}}
        ]
        status_counts = {}
        async for result in db.dociq_documents.aggregate(status_pipeline):
            status_counts[result["_id"]] = result["count"]
        
        # Get total file size
        size_pipeline = [
            {"$group": {"_id": None, "total_size": {"$sum": "$file_size"}}}
        ]
        total_size = 0
        async for result in db.dociq_documents.aggregate(size_pipeline):
            total_size = result["total_size"]
        
        return {
            "total_documents": total_documents,
            "documents_by_type": type_counts,
            "documents_by_status": status_counts,
            "total_file_size_bytes": total_size,
            "total_file_size_mb": round(total_size / (1024 * 1024), 2),
            "statistics_timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting document statistics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting statistics: {str(e)}")