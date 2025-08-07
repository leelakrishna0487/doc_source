"""
Unit tests for DocIQ™ Q&A Service
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime, timedelta

from app.services.qa_service import QAService
from app.models.pydantic.financial_models import QAAnswer, CitationSource


class TestQAService:
    """Test suite for QAService"""
    
    @pytest.fixture
    def qa_service(self):
        """Create QAService instance for testing"""
        return QAService()
    
    @pytest.fixture
    def mock_database(self):
        """Mock MongoDB database"""
        db = Mock()
        collection = Mock()
        collection.insert_one = AsyncMock()
        collection.update_one = AsyncMock()
        collection.delete_one = AsyncMock()
        collection.delete_many = AsyncMock()
        collection.count_documents = AsyncMock()
        collection.find_one = AsyncMock()
        collection.find = Mock()
        collection.aggregate = Mock()
        db.qa_history = collection
        return db
    
    @pytest.fixture
    def sample_qa_answer(self):
        """Sample QA answer for testing"""
        return QAAnswer(
            question_id="test-id-1",
            question="What are the total assets?",
            answer="The company's total assets are $1.2 billion.",
            confidence_score=0.9,
            citations=[
                CitationSource(
                    document_id="doc-001",
                    document_title="Annual Report 2023",
                    page_number=45,
                    confidence_score=0.95
                )
            ],
            follow_up_questions=["How have assets changed?"],
            related_topics=["Balance Sheet", "Financial Position"],
            limitations=["Data as of Dec 31, 2023"],
            timestamp=datetime.utcnow(),
            model_used="gpt-4",
            processing_time_seconds=2.5
        )
    
    @pytest.mark.asyncio
    async def test_store_qa_answer_success(self, qa_service, mock_database, sample_qa_answer):
        """Test successful Q&A answer storage"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            mock_database.qa_history.insert_one.return_value = None
            
            result = await qa_service.store_qa_answer(
                sample_qa_answer,
                {"user_id": "user-123"}
            )
            
            assert result is True
            
            # Verify database was called correctly
            mock_database.qa_history.insert_one.assert_called_once()
            call_args = mock_database.qa_history.insert_one.call_args
            stored_data = call_args[0][0]
            
            assert stored_data["question_id"] == "test-id-1"
            assert stored_data["question"] == "What are the total assets?"
            assert stored_data["user_id"] == "user-123"
            assert stored_data["bookmarked"] is False
            assert stored_data["view_count"] == 0
            assert "created_at" in stored_data
            assert "category" in stored_data
            assert "complexity_score" in stored_data
    
    @pytest.mark.asyncio
    async def test_store_qa_answer_failure(self, qa_service, mock_database, sample_qa_answer):
        """Test Q&A answer storage failure"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            mock_database.qa_history.insert_one.side_effect = Exception("Database error")
            
            result = await qa_service.store_qa_answer(sample_qa_answer)
            
            assert result is False
    
    @pytest.mark.asyncio
    async def test_get_qa_history_success(self, qa_service, mock_database, sample_qa_answer):
        """Test successful Q&A history retrieval"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            # Mock database responses
            mock_database.qa_history.count_documents.return_value = 1
            
            # Mock cursor for find operation
            mock_cursor = Mock()
            mock_cursor.sort.return_value = mock_cursor
            mock_cursor.skip.return_value = mock_cursor
            mock_cursor.limit.return_value = mock_cursor
            mock_cursor.__aiter__ = AsyncMock(return_value=iter([sample_qa_answer.model_dump()]))
            mock_database.qa_history.find.return_value = mock_cursor
            
            # Mock update_one for view count increment
            mock_database.qa_history.update_one.return_value = None
            
            qa_answers, total_count = await qa_service.get_qa_history(
                user_id="user-123",
                page=1,
                page_size=10,
                search="assets"
            )
            
            assert len(qa_answers) == 1
            assert total_count == 1
            assert qa_answers[0].question == "What are the total assets?"
            
            # Verify database was called correctly
            mock_database.qa_history.count_documents.assert_called_once()
            mock_database.qa_history.find.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_qa_rating_success(self, qa_service, mock_database):
        """Test successful Q&A rating update"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            # Mock successful update
            mock_result = Mock()
            mock_result.matched_count = 1
            mock_database.qa_history.update_one.return_value = mock_result
            
            result = await qa_service.update_qa_rating(
                question_id="test-id-1",
                rating=4,
                feedback="Good answer",
                user_id="user-123"
            )
            
            assert result is True
            
            # Verify database was called correctly
            mock_database.qa_history.update_one.assert_called_once()
            call_args = mock_database.qa_history.update_one.call_args
            
            assert call_args[0][0] == {"question_id": "test-id-1", "user_id": "user-123"}
            update_data = call_args[0][1]["$set"]
            assert update_data["user_rating"] == 4
            assert update_data["user_feedback"] == "Good answer"
            assert "feedback_timestamp" in update_data
    
    @pytest.mark.asyncio
    async def test_update_qa_rating_not_found(self, qa_service, mock_database):
        """Test Q&A rating update when question not found"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            # Mock no match
            mock_result = Mock()
            mock_result.matched_count = 0
            mock_database.qa_history.update_one.return_value = mock_result
            
            result = await qa_service.update_qa_rating(
                question_id="nonexistent-id",
                rating=4
            )
            
            assert result is False
    
    @pytest.mark.asyncio
    async def test_toggle_bookmark_success(self, qa_service, mock_database):
        """Test successful bookmark toggle"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            # Mock successful update
            mock_result = Mock()
            mock_result.matched_count = 1
            mock_database.qa_history.update_one.return_value = mock_result
            
            result = await qa_service.toggle_bookmark(
                question_id="test-id-1",
                bookmarked=True,
                user_id="user-123"
            )
            
            assert result is True
            
            # Verify database was called correctly
            mock_database.qa_history.update_one.assert_called_once()
            call_args = mock_database.qa_history.update_one.call_args
            
            assert call_args[0][0] == {"question_id": "test-id-1", "user_id": "user-123"}
            update_data = call_args[0][1]["$set"]
            assert update_data["bookmarked"] is True
            assert "bookmark_timestamp" in update_data
    
    @pytest.mark.asyncio
    async def test_delete_qa_success(self, qa_service, mock_database):
        """Test successful Q&A deletion"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            # Mock successful deletion
            mock_result = Mock()
            mock_result.deleted_count = 1
            mock_database.qa_history.delete_one.return_value = mock_result
            
            result = await qa_service.delete_qa(
                question_id="test-id-1",
                user_id="user-123"
            )
            
            assert result is True
            
            # Verify database was called correctly
            mock_database.qa_history.delete_one.assert_called_once_with({
                "question_id": "test-id-1",
                "user_id": "user-123"
            })
    
    @pytest.mark.asyncio
    async def test_delete_qa_not_found(self, qa_service, mock_database):
        """Test Q&A deletion when question not found"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            # Mock no deletion
            mock_result = Mock()
            mock_result.deleted_count = 0
            mock_database.qa_history.delete_one.return_value = mock_result
            
            result = await qa_service.delete_qa("nonexistent-id")
            
            assert result is False
    
    @pytest.mark.asyncio
    async def test_clear_history_success(self, qa_service, mock_database):
        """Test successful history clearing"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            # Mock successful deletion
            mock_result = Mock()
            mock_result.deleted_count = 5
            mock_database.qa_history.delete_many.return_value = mock_result
            
            deleted_count = await qa_service.clear_history(
                user_id="user-123",
                older_than_days=30
            )
            
            assert deleted_count == 5
            
            # Verify database was called correctly
            mock_database.qa_history.delete_many.assert_called_once()
            call_args = mock_database.qa_history.delete_many.call_args
            delete_filter = call_args[0][0]
            
            assert delete_filter["user_id"] == "user-123"
            assert "timestamp" in delete_filter
            assert "$lt" in delete_filter["timestamp"]
    
    @pytest.mark.asyncio
    async def test_get_analytics_success(self, qa_service, mock_database):
        """Test successful analytics retrieval"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            # Mock analytics methods
            with patch.object(qa_service, '_get_basic_analytics') as mock_basic, \
                 patch.object(qa_service, '_get_topic_analytics') as mock_topics, \
                 patch.object(qa_service, '_get_activity_analytics') as mock_activity, \
                 patch.object(qa_service, '_get_performance_analytics') as mock_performance, \
                 patch.object(qa_service, '_get_user_engagement_analytics') as mock_engagement:
                
                # Set up mock returns
                mock_basic.return_value = {
                    "total_questions": 10,
                    "average_confidence": 0.85,
                    "average_rating": 4.2
                }
                mock_topics.return_value = [{"topic": "Balance Sheet", "count": 5}]
                mock_activity.return_value = [{"date": "2024-01-15", "question_count": 3}]
                mock_performance.return_value = {"high_confidence_percentage": 80.0}
                mock_engagement.return_value = {"engagement_score": 0.75}
                
                analytics = await qa_service.get_analytics(
                    user_id="user-123",
                    days=30
                )
                
                assert analytics["total_questions"] == 10
                assert analytics["average_confidence"] == 0.85
                assert analytics["average_rating"] == 4.2
                assert len(analytics["most_common_topics"]) == 1
                assert len(analytics["recent_activity"]) == 1
                assert analytics["performance_metrics"]["high_confidence_percentage"] == 80.0
                assert analytics["user_engagement"]["engagement_score"] == 0.75
    
    @pytest.mark.asyncio
    async def test_get_question_insights_success(self, qa_service, mock_database):
        """Test successful question insights retrieval"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            # Mock database response
            qa_doc = {
                "question_id": "test-id-1",
                "question": "What are the total assets?",
                "category": "balance_sheet",
                "complexity_score": 0.6,
                "view_count": 5,
                "confidence_score": 0.9,
                "user_rating": 4,
                "processing_time_seconds": 2.5,
                "citations": [{"document_id": "doc-001"}],
                "follow_up_questions": ["How have assets changed?"]
            }
            mock_database.qa_history.find_one.return_value = qa_doc
            
            # Mock similar questions
            with patch.object(qa_service, '_find_similar_questions') as mock_similar:
                mock_similar.return_value = [{"question_id": "similar-1", "question": "Similar question"}]
                
                insights = await qa_service.get_question_insights(
                    question_id="test-id-1",
                    user_id="user-123"
                )
                
                assert insights["question_id"] == "test-id-1"
                assert insights["category"] == "balance_sheet"
                assert insights["complexity_score"] == 0.6
                assert insights["view_count"] == 5
                assert insights["confidence_score"] == 0.9
                assert insights["citation_count"] == 1
                assert insights["follow_up_count"] == 1
                assert len(insights["similar_questions"]) == 1
                assert len(insights["improvement_suggestions"]) > 0
    
    def test_categorize_question(self, qa_service):
        """Test question categorization"""
        assert qa_service._categorize_question("What are the total assets?") == "balance_sheet"
        assert qa_service._categorize_question("What is the revenue?") == "income_statement"
        assert qa_service._categorize_question("What is the cash flow?") == "cash_flow"
        assert qa_service._categorize_question("What are the financial ratios?") == "ratios"
        assert qa_service._categorize_question("How have sales changed?") == "trends"
        assert qa_service._categorize_question("What are the risk factors?") == "risk"
        assert qa_service._categorize_question("Tell me about the company") == "general"
    
    def test_calculate_complexity_score(self, qa_service, sample_qa_answer):
        """Test complexity score calculation"""
        score = qa_service._calculate_complexity_score(sample_qa_answer)
        
        assert 0.0 <= score <= 1.0
        assert isinstance(score, float)
        
        # Test with different parameters
        simple_answer = QAAnswer(
            question_id="simple",
            question="What?",
            answer="Yes.",
            confidence_score=0.95,
            citations=[],
            timestamp=datetime.utcnow(),
            model_used="gpt-4"
        )
        
        simple_score = qa_service._calculate_complexity_score(simple_answer)
        assert simple_score < score  # Simple answer should have lower complexity
    
    @pytest.mark.asyncio
    async def test_get_basic_analytics(self, qa_service, mock_database):
        """Test basic analytics aggregation"""
        # Mock aggregation result
        mock_cursor = Mock()
        mock_cursor.to_list.return_value = [{
            "_id": None,
            "total_questions": 10,
            "average_confidence": 0.85,
            "average_rating": 4.2,
            "total_processing_time": 25.0,
            "total_view_count": 50,
            "bookmarked_count": 3
        }]
        mock_database.qa_history.aggregate.return_value = mock_cursor
        
        result = await qa_service._get_basic_analytics(mock_database.qa_history, {})
        
        assert result["total_questions"] == 10
        assert result["average_confidence"] == 0.85
        assert result["average_rating"] == 4.2
        assert result["total_processing_time"] == 25.0
        assert result["total_view_count"] == 50
        assert result["bookmarked_count"] == 3
    
    @pytest.mark.asyncio
    async def test_get_topic_analytics(self, qa_service, mock_database):
        """Test topic analytics aggregation"""
        # Mock aggregation result
        mock_cursor = Mock()
        mock_cursor.to_list.return_value = [
            {
                "_id": "Balance Sheet",
                "count": 5,
                "avg_confidence": 0.9,
                "avg_rating": 4.5
            },
            {
                "_id": "Income Statement",
                "count": 3,
                "avg_confidence": 0.8,
                "avg_rating": 4.0
            }
        ]
        mock_database.qa_history.aggregate.return_value = mock_cursor
        
        result = await qa_service._get_topic_analytics(mock_database.qa_history, {})
        
        assert len(result) == 2
        assert result[0]["topic"] == "Balance Sheet"
        assert result[0]["count"] == 5
        assert result[0]["average_confidence"] == 0.9
        assert result[1]["topic"] == "Income Statement"
    
    @pytest.mark.asyncio
    async def test_find_similar_questions(self, qa_service, mock_database):
        """Test finding similar questions"""
        # Mock database response
        mock_cursor = Mock()
        mock_cursor.limit.return_value = mock_cursor
        mock_cursor.__aiter__ = AsyncMock(return_value=iter([
            {
                "question_id": "similar-1",
                "question": "What are the current assets?",
                "confidence_score": 0.8,
                "user_rating": 4
            }
        ]))
        mock_database.find.return_value = mock_cursor
        
        result = await qa_service._find_similar_questions(
            mock_database,
            "What are the total assets?",
            "balance_sheet",
            "user-123"
        )
        
        assert len(result) == 1
        assert result[0]["question_id"] == "similar-1"
        assert result[0]["question"] == "What are the current assets?"
    
    def test_generate_improvement_suggestions(self, qa_service):
        """Test improvement suggestions generation"""
        # Test low confidence
        qa_doc = {
            "confidence_score": 0.5,
            "user_rating": 2,
            "processing_time_seconds": 15,
            "citations": [],
            "follow_up_questions": []
        }
        
        suggestions = qa_service._generate_improvement_suggestions(qa_doc)
        
        assert len(suggestions) > 0
        assert any("clarity" in s for s in suggestions)  # Low confidence suggestion
        assert any("quality" in s for s in suggestions)  # Low rating suggestion
        assert any("processing time" in s for s in suggestions)  # High processing time
        assert any("citations" in s for s in suggestions)  # Low citation count
        assert any("follow-up" in s for s in suggestions)  # No follow-ups
    
    @pytest.mark.asyncio
    async def test_error_handling(self, qa_service, mock_database):
        """Test error handling in various methods"""
        with patch.object(qa_service, '_get_db', return_value=mock_database):
            # Test database error in get_qa_history
            mock_database.qa_history.count_documents.side_effect = Exception("DB Error")
            
            qa_answers, total_count = await qa_service.get_qa_history()
            
            assert qa_answers == []
            assert total_count == 0
            
            # Reset mock
            mock_database.qa_history.count_documents.side_effect = None
            
            # Test database error in get_analytics
            with patch.object(qa_service, '_get_basic_analytics', side_effect=Exception("Analytics Error")):
                analytics = await qa_service.get_analytics()
                
                assert analytics == {}