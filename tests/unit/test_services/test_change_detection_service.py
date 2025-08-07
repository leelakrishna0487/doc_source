"""
Unit tests for ChangeDetectionService

Tests the service layer functionality for change detection data management.
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime, timedelta
from bson import ObjectId

from app.services.change_detection_service import ChangeDetectionService
from app.models.pydantic.change_detection_models import (
    ChangeDetectionResult,
    ComparisonSummary,
    FinancialLineItemChange,
    ChangeType,
    SignificanceLevel,
    ChangeCategory
)
from app.models.pydantic.financial_models import FinancialAmount


class TestChangeDetectionService:
    """Test cases for ChangeDetectionService"""
    
    @pytest.fixture
    def mock_db(self):
        """Create a mock database connection"""
        db = Mock()
        db.dociq_comparison_results = Mock()
        db.dociq_comparisons = Mock()
        db.dociq_documents = Mock()
        return db
    
    @pytest.fixture
    def service(self, mock_db):
        """Create a ChangeDetectionService instance with mock database"""
        return ChangeDetectionService(db_connection=mock_db)
    
    @pytest.fixture
    def sample_comparison_result(self):
        """Sample ChangeDetectionResult for testing"""
        return ChangeDetectionResult(
            comparison_summary=ComparisonSummary(
                old_document_id="doc_old_123",
                new_document_id="doc_new_456",
                old_document_period="2023-12-31",
                new_document_period="2024-12-31",
                total_changes=5,
                critical_changes=1,
                high_significance_changes=2,
                medium_significance_changes=1,
                low_significance_changes=1,
                balance_sheet_changes=3,
                income_statement_changes=2,
                cash_flow_changes=0,
                metadata_changes=0,
                major_changes_summary=["Revenue increased by 20%"],
                analyst_attention_items=["Margin compression"],
                overall_change_magnitude=SignificanceLevel.HIGH,
                change_assessment="Significant changes detected"
            ),
            line_item_changes=[
                FinancialLineItemChange(
                    line_item_name="Total Revenue",
                    category=ChangeCategory.INCOME_STATEMENT,
                    change_type=ChangeType.MODIFICATION,
                    significance_level=SignificanceLevel.HIGH,
                    old_value=FinancialAmount(value=1000000, currency="USD"),
                    new_value=FinancialAmount(value=1200000, currency="USD"),
                    absolute_change=FinancialAmount(value=200000, currency="USD"),
                    percentage_change=20.0,
                    description="Total Revenue increased from $1.0M to $1.2M (+20.0%)",
                    requires_attention=True,
                    confidence_score=0.95
                )
            ],
            key_findings=["Strong revenue growth"],
            recommendations=["Monitor cost structure"],
            risk_factors=["Margin pressure"],
            analysis_confidence=0.92,
            processing_time_seconds=2.5
        )
    
    @pytest.mark.asyncio
    async def test_store_comparison_result(self, service, sample_comparison_result):
        """Test storing a comparison result"""
        # Mock database operations
        service.db.dociq_comparison_results.insert_one = AsyncMock()
        service.db.dociq_comparisons.insert_one = AsyncMock()
        
        # Store comparison result
        comparison_id = await service.store_comparison_result(
            sample_comparison_result,
            "doc_old_123",
            "doc_new_456"
        )
        
        # Verify comparison ID format
        assert comparison_id.startswith("comp_doc_old_123_doc_new_456_")
        
        # Verify database calls
        service.db.dociq_comparison_results.insert_one.assert_called_once()
        service.db.dociq_comparisons.insert_one.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_comparison_result_found(self, service, sample_comparison_result):
        """Test retrieving an existing comparison result"""
        # Mock database response
        mock_doc = sample_comparison_result.model_dump()
        mock_doc["_id"] = "test_comparison_id"
        mock_doc["created_at"] = datetime.utcnow()
        mock_doc["old_document_id"] = "doc_old_123"
        mock_doc["new_document_id"] = "doc_new_456"
        
        service.db.dociq_comparison_results.find_one = AsyncMock(return_value=mock_doc)
        
        # Retrieve comparison result
        result = await service.get_comparison_result("test_comparison_id")
        
        # Verify result
        assert result is not None
        assert isinstance(result, ChangeDetectionResult)
        assert result.analysis_confidence == 0.92
        assert len(result.line_item_changes) == 1
        
        # Verify database call
        service.db.dociq_comparison_results.find_one.assert_called_once_with(
            {"_id": "test_comparison_id"}
        )
    
    @pytest.mark.asyncio
    async def test_get_comparison_result_not_found(self, service):
        """Test retrieving a non-existent comparison result"""
        # Mock database response
        service.db.dociq_comparison_results.find_one = AsyncMock(return_value=None)
        
        # Retrieve comparison result
        result = await service.get_comparison_result("nonexistent_id")
        
        # Verify result
        assert result is None
        
        # Verify database call
        service.db.dociq_comparison_results.find_one.assert_called_once_with(
            {"_id": "nonexistent_id"}
        )
    
    @pytest.mark.asyncio
    async def test_get_document_comparison_history(self, service):
        """Test retrieving comparison history for a document"""
        # Mock database response
        mock_docs = [
            {
                "_id": "comp_1",
                "old_document_id": "doc_123",
                "new_document_id": "doc_456",
                "total_changes": 5,
                "critical_changes": 1,
                "high_significance_changes": 2,
                "medium_significance_changes": 1,
                "low_significance_changes": 1,
                "balance_sheet_changes": 3,
                "income_statement_changes": 2,
                "cash_flow_changes": 0,
                "metadata_changes": 0,
                "major_changes_summary": ["Revenue increased"],
                "analyst_attention_items": ["Check margins"],
                "overall_change_magnitude": "high",
                "change_assessment": "Significant changes",
                "comparison_timestamp": datetime.utcnow()
            }
        ]
        
        mock_cursor = Mock()
        mock_cursor.__aiter__ = AsyncMock(return_value=iter(mock_docs))
        
        service.db.dociq_comparisons.find.return_value.sort.return_value.limit.return_value = mock_cursor
        
        # Get comparison history
        history = await service.get_document_comparison_history("doc_123", limit=10)
        
        # Verify result
        assert len(history) == 1
        assert isinstance(history[0], ComparisonSummary)
        assert history[0].old_document_id == "doc_123"
        assert history[0].total_changes == 5
        
        # Verify database call
        service.db.dociq_comparisons.find.assert_called_once_with({
            "$or": [
                {"old_document_id": "doc_123"},
                {"new_document_id": "doc_123"}
            ]
        })
    
    @pytest.mark.asyncio
    async def test_get_filtered_changes(self, service):
        """Test retrieving filtered line item changes"""
        # Mock database response
        mock_doc = {
            "_id": "comp_123",
            "line_item_changes": [
                {
                    "line_item_name": "Total Revenue",
                    "category": "income_statement",
                    "change_type": "modification",
                    "significance_level": "high",
                    "old_value": 1000000,
                    "new_value": 1200000,
                    "absolute_change": 200000,
                    "percentage_change": 20.0,
                    "description": "Revenue increased",
                    "requires_attention": True,
                    "confidence_score": 0.95
                },
                {
                    "line_item_name": "Cash",
                    "category": "balance_sheet",
                    "change_type": "modification",
                    "significance_level": "medium",
                    "old_value": 500000,
                    "new_value": 600000,
                    "absolute_change": 100000,
                    "percentage_change": 20.0,
                    "description": "Cash increased",
                    "requires_attention": False,
                    "confidence_score": 0.90
                }
            ]
        }
        
        service.db.dociq_comparison_results.find_one = AsyncMock(return_value=mock_doc)
        
        # Get filtered changes (high significance only)
        changes = await service.get_filtered_changes(
            "comp_123",
            significance_level=SignificanceLevel.HIGH
        )
        
        # Verify result
        assert len(changes) == 1
        assert isinstance(changes[0], FinancialLineItemChange)
        assert changes[0].line_item_name == "Total Revenue"
        assert changes[0].significance_level == SignificanceLevel.HIGH
        
        # Verify database call
        service.db.dociq_comparison_results.find_one.assert_called_once_with(
            {"_id": "comp_123"}
        )
    
    @pytest.mark.asyncio
    async def test_get_filtered_changes_multiple_filters(self, service):
        """Test retrieving changes with multiple filters"""
        # Mock database response
        mock_doc = {
            "_id": "comp_123",
            "line_item_changes": [
                {
                    "line_item_name": "Total Revenue",
                    "category": "income_statement",
                    "change_type": "modification",
                    "significance_level": "high",
                    "old_value": 1000000,
                    "new_value": 1200000,
                    "absolute_change": 200000,
                    "percentage_change": 20.0,
                    "description": "Revenue increased",
                    "requires_attention": True,
                    "confidence_score": 0.95
                },
                {
                    "line_item_name": "Net Income",
                    "category": "income_statement",
                    "change_type": "modification",
                    "significance_level": "high",
                    "old_value": 100000,
                    "new_value": 80000,
                    "absolute_change": -20000,
                    "percentage_change": -20.0,
                    "description": "Net Income decreased",
                    "requires_attention": False,
                    "confidence_score": 0.92
                }
            ]
        }
        
        service.db.dociq_comparison_results.find_one = AsyncMock(return_value=mock_doc)
        
        # Get filtered changes (income statement + requires attention)
        changes = await service.get_filtered_changes(
            "comp_123",
            category=ChangeCategory.INCOME_STATEMENT,
            requires_attention=True
        )
        
        # Verify result
        assert len(changes) == 1
        assert changes[0].line_item_name == "Total Revenue"
        assert changes[0].requires_attention == True
    
    @pytest.mark.asyncio
    async def test_get_change_statistics(self, service):
        """Test retrieving change statistics"""
        # Mock aggregation result
        mock_result = [{
            "_id": None,
            "total_comparisons": 10,
            "total_changes": 50,
            "critical_changes": 5,
            "high_changes": 15,
            "medium_changes": 20,
            "low_changes": 10,
            "avg_changes_per_comparison": 5.0,
            "avg_confidence": 0.92,
            "avg_processing_time": 2.5
        }]
        
        mock_cursor = Mock()
        mock_cursor.to_list = AsyncMock(return_value=mock_result)
        service.db.dociq_comparisons.aggregate.return_value = mock_cursor
        
        # Get statistics
        stats = await service.get_change_statistics(document_id="doc_123")
        
        # Verify result
        assert stats["total_comparisons"] == 10
        assert stats["total_changes"] == 50
        assert stats["critical_changes"] == 5
        assert stats["avg_confidence"] == 0.92
        assert "_id" not in stats
        
        # Verify database call
        service.db.dociq_comparisons.aggregate.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_change_statistics_no_data(self, service):
        """Test retrieving statistics when no data exists"""
        # Mock empty aggregation result
        mock_cursor = Mock()
        mock_cursor.to_list = AsyncMock(return_value=[])
        service.db.dociq_comparisons.aggregate.return_value = mock_cursor
        
        # Get statistics
        stats = await service.get_change_statistics()
        
        # Verify default values
        assert stats["total_comparisons"] == 0
        assert stats["total_changes"] == 0
        assert stats["avg_confidence"] == 0
    
    @pytest.mark.asyncio
    async def test_delete_comparison(self, service):
        """Test deleting a comparison"""
        # Mock database responses
        mock_result_delete = Mock()
        mock_result_delete.deleted_count = 1
        mock_summary_delete = Mock()
        mock_summary_delete.deleted_count = 1
        
        service.db.dociq_comparison_results.delete_one = AsyncMock(return_value=mock_result_delete)
        service.db.dociq_comparisons.delete_one = AsyncMock(return_value=mock_summary_delete)
        
        # Delete comparison
        success = await service.delete_comparison("comp_123")
        
        # Verify result
        assert success == True
        
        # Verify database calls
        service.db.dociq_comparison_results.delete_one.assert_called_once_with({"_id": "comp_123"})
        service.db.dociq_comparisons.delete_one.assert_called_once_with({"_id": "comp_123"})
    
    @pytest.mark.asyncio
    async def test_delete_comparison_not_found(self, service):
        """Test deleting a non-existent comparison"""
        # Mock database responses
        mock_result_delete = Mock()
        mock_result_delete.deleted_count = 0
        mock_summary_delete = Mock()
        mock_summary_delete.deleted_count = 0
        
        service.db.dociq_comparison_results.delete_one = AsyncMock(return_value=mock_result_delete)
        service.db.dociq_comparisons.delete_one = AsyncMock(return_value=mock_summary_delete)
        
        # Delete comparison
        success = await service.delete_comparison("nonexistent_id")
        
        # Verify result
        assert success == False
    
    @pytest.mark.asyncio
    async def test_cleanup_old_comparisons(self, service):
        """Test cleaning up old comparisons"""
        # Mock database responses
        mock_result_delete = Mock()
        mock_result_delete.deleted_count = 5
        mock_summary_delete = Mock()
        mock_summary_delete.deleted_count = 5
        
        service.db.dociq_comparison_results.delete_many = AsyncMock(return_value=mock_result_delete)
        service.db.dociq_comparisons.delete_many = AsyncMock(return_value=mock_summary_delete)
        
        # Cleanup old comparisons
        deleted_count = await service.cleanup_old_comparisons(days_old=30)
        
        # Verify result
        assert deleted_count == 10
        
        # Verify database calls
        service.db.dociq_comparison_results.delete_many.assert_called_once()
        service.db.dociq_comparisons.delete_many.assert_called_once()
        
        # Verify date filter
        call_args = service.db.dociq_comparison_results.delete_many.call_args[0][0]
        assert "created_at" in call_args
        assert "$lt" in call_args["created_at"]
    
    @pytest.mark.asyncio
    async def test_error_handling_in_store_comparison_result(self, service, sample_comparison_result):
        """Test error handling when storing comparison result fails"""
        # Mock database to raise exception
        service.db.dociq_comparison_results.insert_one = AsyncMock(side_effect=Exception("Database error"))
        
        # Attempt to store comparison result
        with pytest.raises(Exception, match="Database error"):
            await service.store_comparison_result(
                sample_comparison_result,
                "doc_old_123",
                "doc_new_456"
            )
    
    @pytest.mark.asyncio
    async def test_error_handling_in_get_comparison_result(self, service):
        """Test error handling when retrieving comparison result fails"""
        # Mock database to raise exception
        service.db.dociq_comparison_results.find_one = AsyncMock(side_effect=Exception("Database error"))
        
        # Attempt to retrieve comparison result
        result = await service.get_comparison_result("test_id")
        
        # Should return None on error
        assert result is None