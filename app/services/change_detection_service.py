"""
DocIQ™ Change Detection Service

Service layer for managing change detection data storage, history tracking,
and trend analysis. Provides business logic for comparison operations.
"""

from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
import logging

from app.models.pydantic.change_detection_models import (
    ChangeDetectionResult,
    ComparisonSummary,
    FinancialLineItemChange,
    TrendAnalysis,
    SignificanceLevel,
    ChangeCategory,
    ChangeType
)
from app.models.pydantic.financial_models import DocumentMetadata
from app.db.mongodb import mongodb_client
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ChangeDetectionService:
    """Service for managing change detection operations and data storage"""
    
    def __init__(self, db_connection=None):
        self.db = db_connection
    
    async def _ensure_connection(self):
        """Ensure database connection is available"""
        if not self.db:
            if not mongodb_client.is_connected():
                await mongodb_client.connect()
            self.db = mongodb_client.database
    
    async def store_comparison_result(
        self,
        result: ChangeDetectionResult,
        old_document_id: str,
        new_document_id: str
    ) -> str:
        """
        Store a comparison result in the database
        
        Args:
            result: ChangeDetectionResult to store
            old_document_id: ID of the older document
            new_document_id: ID of the newer document
            
        Returns:
            Comparison ID
        """
        try:
            await self._ensure_connection()
            
            # Generate unique comparison ID
            comparison_id = f"comp_{old_document_id}_{new_document_id}_{int(datetime.utcnow().timestamp())}"
            
            # Store detailed result
            result_collection = self.db.dociq_comparison_results
            result_doc = result.model_dump()
            result_doc["_id"] = comparison_id
            result_doc["old_document_id"] = old_document_id
            result_doc["new_document_id"] = new_document_id
            result_doc["created_at"] = datetime.utcnow()
            result_doc["updated_at"] = datetime.utcnow()
            
            await result_collection.insert_one(result_doc)
            
            # Store summary for quick queries
            await self._store_comparison_summary(comparison_id, result, old_document_id, new_document_id)
            
            logger.info(f"Stored comparison result: {comparison_id}")
            return comparison_id
            
        except Exception as e:
            logger.error(f"Error storing comparison result: {str(e)}")
            raise
    
    async def get_comparison_result(self, comparison_id: str) -> Optional[ChangeDetectionResult]:
        """
        Retrieve a comparison result by ID
        
        Args:
            comparison_id: ID of the comparison
            
        Returns:
            ChangeDetectionResult or None if not found
        """
        try:
            await self._ensure_connection()
            
            collection = self.db.dociq_comparison_results
            doc = await collection.find_one({"_id": comparison_id})
            
            if not doc:
                return None
            
            # Remove MongoDB-specific fields
            doc.pop("_id", None)
            doc.pop("created_at", None)
            doc.pop("updated_at", None)
            doc.pop("old_document_id", None)
            doc.pop("new_document_id", None)
            
            return ChangeDetectionResult(**doc)
            
        except Exception as e:
            logger.error(f"Error retrieving comparison result {comparison_id}: {str(e)}")
            return None
    
    async def get_document_comparison_history(
        self,
        document_id: str,
        limit: int = 20
    ) -> List[ComparisonSummary]:
        """
        Get comparison history for a document
        
        Args:
            document_id: ID of the document
            limit: Maximum number of comparisons to return
            
        Returns:
            List of comparison summaries
        """
        try:
            await self._ensure_connection()
            
            collection = self.db.dociq_comparisons
            
            # Find comparisons involving this document
            cursor = collection.find({
                "$or": [
                    {"old_document_id": document_id},
                    {"new_document_id": document_id}
                ]
            }).sort("comparison_timestamp", -1).limit(limit)
            
            comparisons = []
            async for doc in cursor:
                # Remove MongoDB-specific fields
                doc.pop("_id", None)
                doc.pop("comparison_timestamp", None)
                doc.pop("analysis_confidence", None)
                doc.pop("processing_time_seconds", None)
                
                comparison = ComparisonSummary(**doc)
                comparisons.append(comparison)
            
            return comparisons
            
        except Exception as e:
            logger.error(f"Error retrieving comparison history for {document_id}: {str(e)}")
            return []
    
    async def delete_comparison(self, comparison_id: str) -> bool:
        """
        Delete a comparison result and its summary
        
        Args:
            comparison_id: ID of the comparison to delete
            
        Returns:
            True if deleted successfully
        """
        try:
            await self._ensure_connection()
            
            # Delete from both collections
            result_collection = self.db.dociq_comparison_results
            summary_collection = self.db.dociq_comparisons
            
            result_deleted = await result_collection.delete_one({"_id": comparison_id})
            summary_deleted = await summary_collection.delete_one({"_id": comparison_id})
            
            success = result_deleted.deleted_count > 0 or summary_deleted.deleted_count > 0
            
            if success:
                logger.info(f"Deleted comparison: {comparison_id}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error deleting comparison {comparison_id}: {str(e)}")
            return False
    
    async def _store_comparison_summary(
        self,
        comparison_id: str,
        result: ChangeDetectionResult,
        old_document_id: str,
        new_document_id: str
    ) -> None:
        """Store comparison summary for quick access"""
        try:
            collection = self.db.dociq_comparisons
            
            summary_doc = result.comparison_summary.model_dump()
            summary_doc["_id"] = comparison_id
            summary_doc["comparison_timestamp"] = datetime.utcnow()
            summary_doc["analysis_confidence"] = result.analysis_confidence
            summary_doc["processing_time_seconds"] = result.processing_time_seconds
            
            await collection.insert_one(summary_doc)
            
        except Exception as e:
            logger.error(f"Error storing comparison summary: {str(e)}")
            raise