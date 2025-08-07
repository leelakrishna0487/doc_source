"""
Unit tests for DocIQ™ Q&A API endpoints
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
from fastapi.testclient import TestClient
from fastapi import FastAPI

from app.api.dociq.qa import router
from app.models.pydantic.financial_models import QAAnswer, CitationSource


# Create test app
app = FastAPI()
app.include_router(router)
client = TestClient(app)


class TestQAAPI:
    """Test suite for Q&A API endpoints"""
    
    @pytest.fixture
    def mock_qa_agent(self):
        """Mock QA agent"""
        agent = Mock()
        agent.answer_question = AsyncMock()
        agent.get_question_suggestions = AsyncMock()
        agent.rate_answer = AsyncMock()
        return agent
    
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
            limitations=["Data as of Dec 31, 2023"],
            timestamp=datetime.utcnow(),
            model_used="gpt-4"
        )
    
    @patch('app.api.dociq.qa.get_qa_agent')
    @patch('app.api.dociq.qa._store_qa_in_history')
    def test_ask_question_success(self, mock_store, mock_get_agent, mock_qa_agent, sample_qa_answer):
        """Test successful question asking"""
        mock_get_agent.return_value = mock_qa_agent
        mock_qa_agent.answer_question.return_value = sample_qa_answer
        mock_store.return_value = None
        
        response = client.post("/dociq/qa/ask", json={
            "question": "What are the total assets?",
            "document_ids": ["doc-001"],
            "collection_name": "financial_documents"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["question"] == "What are the total assets?"
        assert data["answer"] == "The company's total assets are $1.2 billion."
        assert data["confidence_score"] == 0.9
        
        # Verify agent was called correctly
        mock_qa_agent.answer_question.assert_called_once()
        call_args = mock_qa_agent.answer_question.call_args
        assert call_args[1]["question"] == "What are the total assets?"
        assert call_args[1]["document_ids"] == ["doc-001"]
        assert call_args[1]["collection_name"] == "financial_documents"
    
    @patch('app.api.dociq.qa.get_qa_agent')
    def test_ask_question_validation_error(self, mock_get_agent):
        """Test question validation errors"""
        response = client.post("/dociq/qa/ask", json={
            "question": "",  # Empty question
            "document_ids": ["doc-001"]
        })
        
        assert response.status_code == 422  # Validation error
    
    @patch('app.api.dociq.qa.get_qa_agent')
    def test_ask_question_agent_error(self, mock_get_agent, mock_qa_agent):
        """Test handling of agent errors"""
        mock_get_agent.return_value = mock_qa_agent
        mock_qa_agent.answer_question.side_effect = Exception("Agent error")
        
        response = client.post("/dociq/qa/ask", json={
            "question": "What are the total assets?",
            "document_ids": ["doc-001"]
        })
        
        assert response.status_code == 500
        assert "Failed to process question" in response.json()["detail"]
    
    @patch('app.api.dociq.qa.get_qa_agent')
    def test_get_suggestions_success(self, mock_get_agent, mock_qa_agent):
        """Test successful question suggestions"""
        mock_get_agent.return_value = mock_qa_agent
        mock_qa_agent.get_question_suggestions.return_value = [
            "What are the total assets?",
            "What is the revenue?",
            "How much cash does the company have?"
        ]
        
        response = client.get("/dociq/qa/suggestions?document_ids=doc-001&document_ids=doc-002")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert "What are the total assets?" in data
        
        # Verify agent was called correctly
        mock_qa_agent.get_question_suggestions.assert_called_once()
        call_args = mock_qa_agent.get_question_suggestions.call_args
        assert call_args[1]["document_ids"] == ["doc-001", "doc-002"]
    
    @patch('app.api.dociq.qa.get_qa_agent')
    @patch('app.api.dociq.qa._update_qa_rating')
    def test_rate_answer_success(self, mock_update, mock_get_agent, mock_qa_agent):
        """Test successful answer rating"""
        mock_get_agent.return_value = mock_qa_agent
        mock_qa_agent.rate_answer.return_value = True
        mock_update.return_value = None
        
        response = client.post("/dociq/qa/rate", json={
            "question_id": "test-id-1",
            "rating": 4,
            "feedback": "Good answer",
            "user_id": "user-123"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "Rating recorded successfully" in data["message"]
        
        # Verify agent was called correctly
        mock_qa_agent.rate_answer.assert_called_once_with(
            question_id="test-id-1",
            rating=4,
            feedback="Good answer",
            user_id="user-123"
        )
    
    @patch('app.api.dociq.qa.get_qa_agent')
    def test_rate_answer_validation_error(self, mock_get_agent):
        """Test rating validation errors"""
        response = client.post("/dociq/qa/rate", json={
            "question_id": "test-id-1",
            "rating": 6,  # Invalid rating (> 5)
        })
        
        assert response.status_code == 422  # Validation error
    
    @patch('app.api.dociq.qa.get_database')
    def test_get_history_success(self, mock_get_db, mock_database, sample_qa_answer):
        """Test successful history retrieval"""
        mock_get_db.return_value = mock_database
        
        # Mock database responses
        mock_database.qa_history.count_documents.return_value = 1
        
        # Mock cursor for find operation
        mock_cursor = Mock()
        mock_cursor.sort.return_value = mock_cursor
        mock_cursor.skip.return_value = mock_cursor
        mock_cursor.limit.return_value = mock_cursor
        mock_cursor.__aiter__ = AsyncMock(return_value=iter([sample_qa_answer.model_dump()]))
        mock_database.qa_history.find.return_value = mock_cursor
        
        response = client.get("/dociq/qa/history?page=1&page_size=10")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_count"] == 1
        assert data["page"] == 1
        assert data["page_size"] == 10
        assert len(data["questions"]) == 1
        assert data["questions"][0]["question"] == "What are the total assets?"
    
    @patch('app.api.dociq.qa.get_database')
    def test_delete_question_success(self, mock_get_db, mock_database):
        """Test successful question deletion"""
        mock_get_db.return_value = mock_database
        
        # Mock successful deletion
        mock_result = Mock()
        mock_result.deleted_count = 1
        mock_database.qa_history.delete_one.return_value = mock_result
        
        response = client.delete("/dociq/qa/history/test-id-1?user_id=user-123")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "Question deleted successfully" in data["message"]
        
        # Verify database was called correctly
        mock_database.qa_history.delete_one.assert_called_once_with({
            "question_id": "test-id-1",
            "user_id": "user-123"
        })
    
    @patch('app.api.dociq.qa.get_database')
    def test_delete_question_not_found(self, mock_get_db, mock_database):
        """Test deletion of non-existent question"""
        mock_get_db.return_value = mock_database
        
        # Mock no deletion (question not found)
        mock_result = Mock()
        mock_result.deleted_count = 0
        mock_database.qa_history.delete_one.return_value = mock_result
        
        response = client.delete("/dociq/qa/history/nonexistent-id")
        
        assert response.status_code == 404
        assert "Question not found" in response.json()["detail"]
    
    @patch('app.api.dociq.qa.get_database')
    def test_toggle_bookmark_success(self, mock_get_db, mock_database):
        """Test successful bookmark toggle"""
        mock_get_db.return_value = mock_database
        
        # Mock successful update
        mock_result = Mock()
        mock_result.matched_count = 1
        mock_database.qa_history.update_one.return_value = mock_result
        
        response = client.post("/dociq/qa/bookmark/test-id-1?user_id=user-123", json=True)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "Question bookmarked successfully" in data["message"]
        
        # Verify database was called correctly
        mock_database.qa_history.update_one.assert_called_once()
        call_args = mock_database.qa_history.update_one.call_args
        assert call_args[0][0] == {"question_id": "test-id-1", "user_id": "user-123"}
        assert call_args[0][1]["$set"]["bookmarked"] is True
    
    @patch('app.api.dociq.qa.get_database')
    def test_get_analytics_success(self, mock_get_db, mock_database):
        """Test successful analytics retrieval"""
        mock_get_db.return_value = mock_database
        
        # Mock aggregation results
        analytics_result = [{
            "_id": None,
            "total_questions": 10,
            "average_confidence": 0.85,
            "average_rating": 4.2,
            "total_processing_time": 25.0
        }]
        
        topics_result = [
            {"_id": "Balance Sheet", "count": 5},
            {"_id": "Income Statement", "count": 3}
        ]
        
        activity_result = [
            {"_id": "2024-01-15", "count": 3, "avg_confidence": 0.9},
            {"_id": "2024-01-14", "count": 2, "avg_confidence": 0.8}
        ]
        
        # Mock aggregate method to return different results based on pipeline
        def mock_aggregate(pipeline):
            mock_cursor = Mock()
            if any("$group" in stage and stage["$group"].get("_id") is None for stage in pipeline):
                mock_cursor.to_list.return_value = analytics_result
            elif any("$unwind" in stage for stage in pipeline):
                mock_cursor.to_list.return_value = topics_result
            else:
                mock_cursor.to_list.return_value = activity_result
            return mock_cursor
        
        mock_database.qa_history.aggregate = mock_aggregate
        mock_database.qa_history.count_documents.return_value = 8  # High confidence count
        
        response = client.get("/dociq/qa/analytics?days=30")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_questions"] == 10
        assert data["average_confidence"] == 0.85
        assert data["average_rating"] == 4.2
        assert len(data["most_common_topics"]) == 2
        assert len(data["recent_activity"]) == 2
        assert "performance_metrics" in data
    
    @patch('app.api.dociq.qa.get_database')
    def test_clear_history_success(self, mock_get_db, mock_database):
        """Test successful history clearing"""
        mock_get_db.return_value = mock_database
        
        # Mock successful deletion
        mock_result = Mock()
        mock_result.deleted_count = 5
        mock_database.qa_history.delete_many.return_value = mock_result
        
        response = client.delete("/dociq/qa/history?user_id=user-123&confirm=true")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "Cleared 5 questions from history" in data["message"]
        
        # Verify database was called correctly
        mock_database.qa_history.delete_many.assert_called_once_with({"user_id": "user-123"})
    
    def test_clear_history_no_confirmation(self):
        """Test history clearing without confirmation"""
        response = client.delete("/dociq/qa/history?user_id=user-123&confirm=false")
        
        assert response.status_code == 400
        assert "Confirmation required" in response.json()["detail"]
    
    @patch('app.api.dociq.qa.get_database')
    async def test_store_qa_in_history(self, mock_get_db, mock_database, sample_qa_answer):
        """Test storing Q&A in history"""
        from app.api.dociq.qa import _store_qa_in_history
        
        mock_get_db.return_value = mock_database
        mock_database.qa_history.insert_one.return_value = None
        
        await _store_qa_in_history(sample_qa_answer, {"user_id": "user-123"})
        
        # Verify database was called
        mock_database.qa_history.insert_one.assert_called_once()
        call_args = mock_database.qa_history.insert_one.call_args
        stored_data = call_args[0][0]
        
        assert stored_data["question_id"] == "test-id-1"
        assert stored_data["question"] == "What are the total assets?"
        assert stored_data["user_id"] == "user-123"
        assert stored_data["bookmarked"] is False
        assert "created_at" in stored_data
    
    @patch('app.api.dociq.qa.get_database')
    async def test_update_qa_rating(self, mock_get_db, mock_database):
        """Test updating Q&A rating"""
        from app.api.dociq.qa import _update_qa_rating
        
        mock_get_db.return_value = mock_database
        mock_database.qa_history.update_one.return_value = None
        
        await _update_qa_rating("test-id-1", 4, "Good answer", "user-123")
        
        # Verify database was called correctly
        mock_database.qa_history.update_one.assert_called_once()
        call_args = mock_database.qa_history.update_one.call_args
        
        assert call_args[0][0] == {"question_id": "test-id-1", "user_id": "user-123"}
        update_data = call_args[0][1]["$set"]
        assert update_data["user_rating"] == 4
        assert update_data["user_feedback"] == "Good answer"
        assert "feedback_timestamp" in update_data