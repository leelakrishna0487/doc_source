"""
DocIQ™ Q&A API Endpoints

FastAPI endpoints for question answering, history management, and feedback collection.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timedelta

from app.models.pydantic.financial_models import QAAnswer
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel
from app.agents.qa_agent import QAAgent
from app.db.chromadb_client import get_chromadb_client
from app.services.dociq_settings_service import DocIQSettingsService
from app.db.mongodb import get_database
from app.utils.logger import get_logger

# Mock QA Agent for testing when ChromaDB is not available
class MockQAAgent:
    """Mock QA Agent for testing purposes"""
    
    async def answer_question(self, question: str, document_ids=None, collection_name=None, user_context=None):
        """Mock answer question method"""
        return QAAnswer(
            question_id=str(uuid.uuid4()),
            question=question,
            answer="This is a mock answer for testing purposes. The Q&A system is currently in development mode.",
            confidence_score=0.8,
            sources=[],
            related_topics=["testing", "mock"],
            processing_time_seconds=0.1,
            timestamp=datetime.utcnow()
        )
    
    async def get_question_suggestions(self, document_ids=None, context=None):
        """Mock question suggestions"""
        return [
            "What are the total assets?",
            "What is the revenue for the latest period?",
            "How has the company's debt changed?",
            "What are the key financial ratios?"
        ]
    
    async def rate_answer(self, question_id: str, rating: int, feedback=None, user_id=None):
        """Mock rate answer method"""
        return True

logger = get_logger(__name__)

router = APIRouter(prefix="/dociq/qa", tags=["DocIQ Q&A"])


# Pydantic models for API requests/responses
from pydantic import BaseModel, Field

class QuestionRequest(BaseModel):
    """Request model for asking questions"""
    question: str = Field(..., min_length=1, max_length=1000, description="Question to ask")
    document_ids: Optional[List[str]] = Field(None, description="Specific documents to search")
    collection_name: str = Field(default="financial_documents", description="ChromaDB collection to search")
    user_context: Optional[Dict[str, Any]] = Field(None, description="User context information")

class QuestionSuggestionRequest(BaseModel):
    """Request model for getting question suggestions"""
    document_ids: List[str] = Field(..., description="Document IDs to analyze for suggestions")
    context: Optional[str] = Field(None, description="Optional context for suggestions")

class RatingRequest(BaseModel):
    """Request model for rating answers"""
    question_id: str = Field(..., description="Question ID to rate")
    rating: int = Field(..., ge=1, le=5, description="Rating from 1-5")
    feedback: Optional[str] = Field(None, max_length=1000, description="Optional feedback text")
    user_id: Optional[str] = Field(None, description="User identifier")

class QAHistoryResponse(BaseModel):
    """Response model for Q&A history"""
    questions: List[QAAnswer]
    total_count: int
    page: int
    page_size: int
    has_more: bool

class QAAnalyticsResponse(BaseModel):
    """Response model for Q&A analytics"""
    total_questions: int
    average_confidence: float
    average_rating: Optional[float]
    most_common_topics: List[Dict[str, Any]]
    recent_activity: List[Dict[str, Any]]
    performance_metrics: Dict[str, Any]


# Dependency to get QA agent
async def get_qa_agent() -> QAAgent:
    """Get QA agent instance"""
    try:
        chromadb_client = await get_chromadb_client()
        settings_service = DocIQSettingsService()
        return QAAgent(chromadb_client, settings_service)
    except Exception as e:
        logger.error(f"Failed to initialize QA agent: {str(e)}")
        # Return a mock QA agent for testing purposes
        return MockQAAgent()


@router.post("/ask", response_model=QAAnswer)
async def ask_question(
    request: QuestionRequest,
    qa_agent: QAAgent = Depends(get_qa_agent)
) -> QAAnswer:
    """
    Ask a question about financial documents
    
    This endpoint processes natural language questions and returns structured answers
    with citations, confidence scores, and follow-up suggestions.
    """
    try:
        logger.info(f"Processing question: {request.question[:50]}...")
        
        # Answer the question using the QA agent
        answer = await qa_agent.answer_question(
            question=request.question,
            document_ids=request.document_ids,
            collection_name=request.collection_name,
            user_context=request.user_context
        )
        
        # Store the Q&A in MongoDB for history
        await _store_qa_in_history(answer, request.user_context)
        
        logger.info(f"Question answered successfully: {answer.question_id}")
        return answer
        
    except Exception as e:
        logger.error(f"Failed to process question: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to process question: {str(e)}"
        )


@router.get("/suggestions", response_model=List[str])
async def get_question_suggestions(
    document_ids: List[str] = Query(..., description="Document IDs to analyze"),
    context: Optional[str] = Query(None, description="Optional context"),
    qa_agent: QAAgent = Depends(get_qa_agent)
) -> List[str]:
    """
    Get suggested questions based on available documents
    
    Analyzes document content and metadata to suggest relevant questions
    that users might want to ask.
    """
    try:
        suggestions = await qa_agent.get_question_suggestions(
            document_ids=document_ids,
            context=context
        )
        
        logger.info(f"Generated {len(suggestions)} question suggestions")
        return suggestions
        
    except Exception as e:
        logger.error(f"Failed to generate suggestions: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate question suggestions: {str(e)}"
        )


@router.post("/rate")
async def rate_answer(
    request: RatingRequest,
    qa_agent: QAAgent = Depends(get_qa_agent)
) -> Dict[str, Any]:
    """
    Rate an answer for quality improvement
    
    Collects user ratings and feedback to improve the Q&A system performance.
    """
    try:
        # Record the rating using the QA agent
        success = await qa_agent.rate_answer(
            question_id=request.question_id,
            rating=request.rating,
            feedback=request.feedback,
            user_id=request.user_id
        )
        
        if success:
            # Update the rating in MongoDB
            await _update_qa_rating(
                request.question_id, 
                request.rating, 
                request.feedback,
                request.user_id
            )
            
            logger.info(f"Answer rated: {request.question_id} - Rating: {request.rating}")
            return {
                "success": True,
                "message": "Rating recorded successfully"
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to record rating")
            
    except Exception as e:
        logger.error(f"Failed to rate answer: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to record rating: {str(e)}"
        )


@router.get("/history", response_model=QAHistoryResponse)
async def get_qa_history(
    user_id: Optional[str] = Query(None, description="User ID to filter by"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search query"),
    sort_by: str = Query("timestamp", description="Sort field"),
    sort_order: str = Query("desc", description="Sort order (asc/desc)"),
    bookmarked_only: bool = Query(False, description="Show only bookmarked questions")
) -> QAHistoryResponse:
    """
    Get Q&A history with filtering and pagination
    
    Retrieves historical questions and answers with support for search,
    filtering, and pagination.
    """
    try:
        db = await get_database()
        collection = db.qa_history
        
        # Build query filter
        query_filter = {}
        if user_id:
            query_filter["user_id"] = user_id
        if bookmarked_only:
            query_filter["bookmarked"] = True
        if search:
            query_filter["$or"] = [
                {"question": {"$regex": search, "$options": "i"}},
                {"answer": {"$regex": search, "$options": "i"}}
            ]
        
        # Get total count
        total_count = await collection.count_documents(query_filter)
        
        # Build sort criteria
        sort_direction = 1 if sort_order == "asc" else -1
        sort_criteria = [(sort_by, sort_direction)]
        
        # Get paginated results
        skip = (page - 1) * page_size
        cursor = collection.find(query_filter).sort(sort_criteria).skip(skip).limit(page_size)
        
        questions = []
        async for doc in cursor:
            # Convert MongoDB document to QAAnswer
            qa_answer = QAAnswer(**doc)
            questions.append(qa_answer)
        
        has_more = skip + len(questions) < total_count
        
        logger.info(f"Retrieved {len(questions)} Q&A history items")
        
        return QAHistoryResponse(
            questions=questions,
            total_count=total_count,
            page=page,
            page_size=page_size,
            has_more=has_more
        )
        
    except Exception as e:
        logger.error(f"Failed to get Q&A history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve Q&A history: {str(e)}"
        )


@router.delete("/history/{question_id}")
async def delete_question(
    question_id: str,
    user_id: Optional[str] = Query(None, description="User ID for authorization")
) -> Dict[str, Any]:
    """
    Delete a question from history
    
    Removes a specific question and its answer from the user's history.
    """
    try:
        db = await get_database()
        collection = db.qa_history
        
        # Build delete filter
        delete_filter = {"question_id": question_id}
        if user_id:
            delete_filter["user_id"] = user_id
        
        result = await collection.delete_one(delete_filter)
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Question not found")
        
        logger.info(f"Deleted question: {question_id}")
        return {
            "success": True,
            "message": "Question deleted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete question: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete question: {str(e)}"
        )


@router.post("/bookmark/{question_id}")
async def toggle_bookmark(
    question_id: str,
    bookmarked: bool = Body(..., description="Bookmark status"),
    user_id: Optional[str] = Query(None, description="User ID for authorization")
) -> Dict[str, Any]:
    """
    Toggle bookmark status for a question
    
    Adds or removes a bookmark for a specific question in the user's history.
    """
    try:
        db = await get_database()
        collection = db.qa_history
        
        # Build update filter
        update_filter = {"question_id": question_id}
        if user_id:
            update_filter["user_id"] = user_id
        
        result = await collection.update_one(
            update_filter,
            {"$set": {"bookmarked": bookmarked, "bookmark_timestamp": datetime.utcnow()}}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Question not found")
        
        action = "bookmarked" if bookmarked else "unbookmarked"
        logger.info(f"Question {action}: {question_id}")
        
        return {
            "success": True,
            "message": f"Question {action} successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to toggle bookmark: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update bookmark: {str(e)}"
        )


@router.get("/analytics", response_model=QAAnalyticsResponse)
async def get_qa_analytics(
    user_id: Optional[str] = Query(None, description="User ID to filter by"),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze")
) -> QAAnalyticsResponse:
    """
    Get Q&A analytics and performance metrics
    
    Provides insights into Q&A usage patterns, performance metrics,
    and user engagement statistics.
    """
    try:
        db = await get_database()
        collection = db.qa_history
        
        # Build base filter
        base_filter = {}
        if user_id:
            base_filter["user_id"] = user_id
        
        # Add date filter
        since_date = datetime.utcnow() - timedelta(days=days)
        date_filter = {**base_filter, "timestamp": {"$gte": since_date}}
        
        # Aggregate analytics data
        pipeline = [
            {"$match": date_filter},
            {
                "$group": {
                    "_id": None,
                    "total_questions": {"$sum": 1},
                    "average_confidence": {"$avg": "$confidence_score"},
                    "average_rating": {"$avg": "$user_rating"},
                    "total_processing_time": {"$sum": "$processing_time_seconds"}
                }
            }
        ]
        
        analytics_result = await collection.aggregate(pipeline).to_list(1)
        analytics = analytics_result[0] if analytics_result else {
            "total_questions": 0,
            "average_confidence": 0.0,
            "average_rating": None,
            "total_processing_time": 0.0
        }
        
        # Get most common topics
        topics_pipeline = [
            {"$match": date_filter},
            {"$unwind": "$related_topics"},
            {
                "$group": {
                    "_id": "$related_topics",
                    "count": {"$sum": 1}
                }
            },
            {"$sort": {"count": -1}},
            {"$limit": 10}
        ]
        
        topics_result = await collection.aggregate(topics_pipeline).to_list(10)
        most_common_topics = [
            {"topic": doc["_id"], "count": doc["count"]}
            for doc in topics_result
        ]
        
        # Get recent activity (daily counts)
        activity_pipeline = [
            {"$match": date_filter},
            {
                "$group": {
                    "_id": {
                        "$dateToString": {
                            "format": "%Y-%m-%d",
                            "date": "$timestamp"
                        }
                    },
                    "count": {"$sum": 1},
                    "avg_confidence": {"$avg": "$confidence_score"}
                }
            },
            {"$sort": {"_id": -1}},
            {"$limit": 30}
        ]
        
        activity_result = await collection.aggregate(activity_pipeline).to_list(30)
        recent_activity = [
            {
                "date": doc["_id"],
                "question_count": doc["count"],
                "average_confidence": doc["avg_confidence"]
            }
            for doc in activity_result
        ]
        
        # Calculate performance metrics
        performance_metrics = {
            "average_processing_time": analytics.get("total_processing_time", 0) / max(analytics.get("total_questions", 1), 1),
            "high_confidence_percentage": 0.0,
            "user_satisfaction": analytics.get("average_rating", 0) or 0
        }
        
        # Get high confidence percentage
        if analytics.get("total_questions", 0) > 0:
            high_conf_count = await collection.count_documents({
                **date_filter,
                "confidence_score": {"$gte": 0.8}
            })
            performance_metrics["high_confidence_percentage"] = (high_conf_count / analytics["total_questions"]) * 100
        
        logger.info(f"Generated Q&A analytics for {days} days")
        
        return QAAnalyticsResponse(
            total_questions=analytics.get("total_questions", 0),
            average_confidence=analytics.get("average_confidence", 0.0),
            average_rating=analytics.get("average_rating"),
            most_common_topics=most_common_topics,
            recent_activity=recent_activity,
            performance_metrics=performance_metrics
        )
        
    except Exception as e:
        logger.error(f"Failed to get Q&A analytics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve analytics: {str(e)}"
        )


@router.delete("/history")
async def clear_qa_history(
    user_id: Optional[str] = Query(None, description="User ID to clear history for"),
    confirm: bool = Query(False, description="Confirmation flag")
) -> Dict[str, Any]:
    """
    Clear Q&A history
    
    Removes all questions and answers from the user's history.
    Requires confirmation to prevent accidental deletion.
    """
    if not confirm:
        raise HTTPException(
            status_code=400,
            detail="Confirmation required. Set confirm=true to proceed."
        )
    
    try:
        db = await get_database()
        collection = db.qa_history
        
        # Build delete filter
        delete_filter = {}
        if user_id:
            delete_filter["user_id"] = user_id
        
        result = await collection.delete_many(delete_filter)
        
        logger.info(f"Cleared {result.deleted_count} Q&A history items")
        
        return {
            "success": True,
            "message": f"Cleared {result.deleted_count} questions from history"
        }
        
    except Exception as e:
        logger.error(f"Failed to clear Q&A history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to clear history: {str(e)}"
        )


# Helper functions

async def _store_qa_in_history(qa_answer: QAAnswer, user_context: Optional[Dict[str, Any]]) -> None:
    """Store Q&A answer in MongoDB history collection"""
    try:
        db = await get_database()
        collection = db.qa_history
        
        # Convert QAAnswer to dict and add additional fields
        qa_dict = qa_answer.model_dump()
        qa_dict["created_at"] = datetime.utcnow()
        qa_dict["bookmarked"] = False
        
        # Add user context if available
        if user_context:
            qa_dict.update(user_context)
        
        await collection.insert_one(qa_dict)
        logger.debug(f"Stored Q&A in history: {qa_answer.question_id}")
        
    except Exception as e:
        logger.error(f"Failed to store Q&A in history: {str(e)}")
        # Don't raise exception as this is not critical for the main flow


async def _update_qa_rating(
    question_id: str, 
    rating: int, 
    feedback: Optional[str],
    user_id: Optional[str]
) -> None:
    """Update Q&A rating in MongoDB"""
    try:
        db = await get_database()
        collection = db.qa_history
        
        update_data = {
            "user_rating": rating,
            "feedback_timestamp": datetime.utcnow()
        }
        
        if feedback:
            update_data["user_feedback"] = feedback
        
        # Build update filter
        update_filter = {"question_id": question_id}
        if user_id:
            update_filter["user_id"] = user_id
        
        await collection.update_one(
            update_filter,
            {"$set": update_data}
        )
        
        logger.debug(f"Updated Q&A rating: {question_id}")
        
    except Exception as e:
        logger.error(f"Failed to update Q&A rating: {str(e)}")
        # Don't raise exception as this is not critical