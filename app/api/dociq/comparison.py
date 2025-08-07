"""
DocIQ™ Change Detection API Endpoints

FastAPI endpoints for document comparison and change detection functionality.
Provides endpoints for comparing financial documents, retrieving change history,
and managing comparison results.
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import List, Optional, Dict, Any
from datetime import datetime, date
import logging

from app.agents.change_detection_agent import ChangeDetectionAgent
from app.db.mongodb import get_database
from app.models.pydantic.change_detection_models import (
    ChangeDetectionRequest,
    ChangeDetectionResult,
    ChangeDetectionConfig,
    ComparisonSummary,
    FinancialLineItemChange,
    MetadataChange,
    TrendAnalysis
)
from app.models.pydantic.financial_models import DocumentMetadata
from app.db.mongodb import mongodb_client
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/dociq/comparison", tags=["DocIQ Change Detection"])


@router.post("/compare", response_model=ChangeDetectionResult)
async def compare_documents(
    request: ChangeDetectionRequest,
    background_tasks: BackgroundTasks
) -> ChangeDetectionResult:
    """
    Compare two financial documents and detect changes
    
    Args:
        request: Change detection request with document IDs and options
        background_tasks: FastAPI background tasks for async processing
        db: MongoDB database connection
        
    Returns:
        ChangeDetectionResult with detailed analysis
    """
    try:
        logger.info(f"Starting document comparison: {request.old_document_id} vs {request.new_document_id}")
        
        # Ensure database connection
        if not mongodb_client.is_connected():
            await mongodb_client.connect()
        
        # Retrieve document data from database
        old_document_data = await _get_document_data(request.old_document_id)
        new_document_data = await _get_document_data(request.new_document_id)
        
        if not old_document_data:
            raise HTTPException(status_code=404, detail=f"Document {request.old_document_id} not found")
        
        if not new_document_data:
            raise HTTPException(status_code=404, detail=f"Document {request.new_document_id} not found")
        
        # Create change detection agent with configuration
        config = ChangeDetectionConfig(
            critical_change_threshold=request.change_threshold_percentage * 4,  # 4x for critical
            high_change_threshold=request.change_threshold_percentage * 2,      # 2x for high
            medium_change_threshold=request.change_threshold_percentage,        # Base threshold
            low_change_threshold=request.change_threshold_percentage * 0.2,     # 0.2x for low
            enable_trend_analysis=request.include_trend_analysis
        )
        
        agent = ChangeDetectionAgent(config=config)
        
        # Perform comparison
        result = await agent.compare_documents(
            old_document_data,
            new_document_data,
            request
        )
        
        # Store comparison result in background
        background_tasks.add_task(
            _store_comparison_result,
            result,
            request.old_document_id,
            request.new_document_id
        )
        
        logger.info(f"Document comparison completed: {len(result.line_item_changes)} changes detected")
        return result
        
    except Exception as e:
        logger.error(f"Error in document comparison: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(e)}")


@router.get("/history/{document_id}", response_model=List[ComparisonSummary])
async def get_comparison_history(
    document_id: str,
    limit: int = 10
) -> List[ComparisonSummary]:
    """
    Get comparison history for a specific document
    
    Args:
        document_id: ID of the document to get history for
        limit: Maximum number of comparisons to return
        
    Returns:
        List of comparison summaries
    """
    try:
        from app.services.change_detection_service import ChangeDetectionService
        service = ChangeDetectionService()
        comparisons = await service.get_document_comparison_history(document_id, limit)
        return comparisons
        
    except Exception as e:
        logger.error(f"Error retrieving comparison history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve history: {str(e)}")


@router.get("/result/{comparison_id}", response_model=ChangeDetectionResult)
async def get_comparison_result(
    comparison_id: str
) -> ChangeDetectionResult:
    """
    Get detailed comparison result by ID
    
    Args:
        comparison_id: ID of the comparison result
        
    Returns:
        Complete ChangeDetectionResult
    """
    try:
        from app.services.change_detection_service import ChangeDetectionService
        service = ChangeDetectionService()
        result = await service.get_comparison_result(comparison_id)
        
        if not result:
            raise HTTPException(status_code=404, detail="Comparison result not found")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving comparison result: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve result: {str(e)}")


@router.get("/changes/{comparison_id}", response_model=List[FinancialLineItemChange])
async def get_line_item_changes(
    comparison_id: str,
    category: Optional[str] = None,
    significance_level: Optional[str] = None,
    requires_attention: Optional[bool] = None,
    limit: int = 100,
    db = Depends(get_database)
) -> List[FinancialLineItemChange]:
    """
    Get filtered line item changes from a comparison
    
    Args:
        comparison_id: ID of the comparison
        category: Filter by category (balance_sheet, income_statement, cash_flow)
        significance_level: Filter by significance (critical, high, medium, low)
        requires_attention: Filter by attention requirement
        limit: Maximum number of changes to return
        db: MongoDB database connection
        
    Returns:
        List of filtered financial line item changes
    """
    try:
        collection = db.dociq_comparison_results
        
        # Build filter query
        match_filter = {"_id": comparison_id}
        
        doc = await collection.find_one(match_filter)
        if not doc:
            raise HTTPException(status_code=404, detail="Comparison not found")
        
        # Filter line item changes
        changes = doc.get("line_item_changes", [])
        filtered_changes = []
        
        for change_data in changes:
            # Apply filters
            if category and change_data.get("category") != category:
                continue
            if significance_level and change_data.get("significance_level") != significance_level:
                continue
            if requires_attention is not None and change_data.get("requires_attention") != requires_attention:
                continue
            
            # Convert to FinancialLineItemChange
            change = FinancialLineItemChange(**change_data)
            filtered_changes.append(change)
            
            if len(filtered_changes) >= limit:
                break
        
        return filtered_changes
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving line item changes: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve changes: {str(e)}")


@router.get("/trends/{document_id}", response_model=List[TrendAnalysis])
async def get_trend_analysis(
    document_id: str,
    metric_name: Optional[str] = None,
    periods: int = 5,
    db = Depends(get_database)
) -> List[TrendAnalysis]:
    """
    Get trend analysis for a document across multiple periods
    
    Args:
        document_id: ID of the document
        metric_name: Specific metric to analyze (optional)
        periods: Number of periods to include in analysis
        db: MongoDB database connection
        
    Returns:
        List of trend analyses
    """
    try:
        # This would typically involve querying multiple documents
        # from the same company across different periods
        collection = db.dociq_documents
        
        # Find related documents from the same company
        base_doc = await collection.find_one({"_id": document_id})
        if not base_doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        company_name = base_doc.get("metadata", {}).get("company_name")
        if not company_name:
            raise HTTPException(status_code=400, detail="Company name not found in document")
        
        # Find other documents from the same company
        cursor = collection.find({
            "metadata.company_name": company_name
        }).sort("metadata.period_ended_on", -1).limit(periods)
        
        documents = []
        async for doc in cursor:
            documents.append(doc)
        
        if len(documents) < 2:
            return []  # Need at least 2 periods for trend analysis
        
        # Create change detection agent for trend analysis
        agent = ChangeDetectionAgent()
        
        # Extract trend data (this would be implemented in the agent)
        trends = []
        # This is a simplified implementation - in practice, you'd analyze
        # specific metrics across the historical documents
        
        return trends
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving trend analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve trends: {str(e)}")


@router.delete("/result/{comparison_id}")
async def delete_comparison_result(
    comparison_id: str,
    db = Depends(get_database)
) -> Dict[str, str]:
    """
    Delete a comparison result
    
    Args:
        comparison_id: ID of the comparison to delete
        db: MongoDB database connection
        
    Returns:
        Success message
    """
    try:
        # Delete from both collections
        result_collection = db.dociq_comparison_results
        summary_collection = db.dociq_comparisons
        
        result_deleted = await result_collection.delete_one({"_id": comparison_id})
        summary_deleted = await summary_collection.delete_one({"_id": comparison_id})
        
        if result_deleted.deleted_count == 0 and summary_deleted.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Comparison not found")
        
        return {"message": "Comparison deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting comparison: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete comparison: {str(e)}")


async def _get_document_data(document_id: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve document data from database
    
    Args:
        document_id: ID of the document to retrieve
        
    Returns:
        Document data dictionary or None if not found
    """
    try:
        collection = mongodb_client.database.dociq_documents
        doc = await collection.find_one({"_id": document_id})
        return doc
    except Exception as e:
        logger.error(f"Error retrieving document {document_id}: {str(e)}")
        return None


async def _store_comparison_result(
    result: ChangeDetectionResult,
    old_document_id: str,
    new_document_id: str
) -> None:
    """
    Store comparison result in database (background task)
    
    Args:
        result: ChangeDetectionResult to store
        old_document_id: ID of older document
        new_document_id: ID of newer document
    """
    try:
        # Use the service to store the result
        from app.services.change_detection_service import ChangeDetectionService
        service = ChangeDetectionService()
        await service.store_comparison_result(result, old_document_id, new_document_id)
        
    except Exception as e:
        logger.error(f"Error storing comparison result: {str(e)}")
        # Don't raise exception in background task