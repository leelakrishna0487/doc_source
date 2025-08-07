"""
DocIQ™ Q&A Service

Service layer for Q&A data management, analytics, and performance monitoring.
"""

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import asyncio
from collections import defaultdict

from app.models.pydantic.financial_models import QAAnswer
from app.db.mongodb import get_database
from app.utils.logger import get_logger

logger = get_logger(__name__)


class QAService:
    """
    Service for managing Q&A data, analytics, and performance monitoring
    """
    
    def __init__(self):
        self.db = None
    
    async def _get_db(self):
        """Get database connection"""
        if not self.db:
            self.db = await get_database()
        return self.db
    
    async def store_qa_answer(
        self, 
        qa_answer: QAAnswer, 
        user_context: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Store Q&A answer in the database
        
        Args:
            qa_answer: The QA answer to store
            user_context: Optional user context information
            
        Returns:
            True if stored successfully, False otherwise
        """
        try:
            db = await self._get_db()
            collection = db.qa_history
            
            # Convert QAAnswer to dict and add metadata
            qa_dict = qa_answer.model_dump()
            qa_dict["created_at"] = datetime.utcnow()
            qa_dict["bookmarked"] = False
            qa_dict["view_count"] = 0
            qa_dict["last_accessed"] = datetime.utcnow()
            
            # Add user context if provided
            if user_context:
                qa_dict.update(user_context)
            
            # Add categorization
            qa_dict["category"] = self._categorize_question(qa_answer.question)
            qa_dict["complexity_score"] = self._calculate_complexity_score(qa_answer)
            
            await collection.insert_one(qa_dict)
            logger.info(f"Stored Q&A answer: {qa_answer.question_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to store Q&A answer: {str(e)}")
            return False
    
    async def get_qa_history(
        self,
        user_id: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        category: Optional[str] = None,
        sort_by: str = "timestamp",
        sort_order: str = "desc",
        bookmarked_only: bool = False,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None
    ) -> Tuple[List[QAAnswer], int]:
        """
        Get Q&A history with advanced filtering and pagination
        
        Returns:
            Tuple of (qa_answers, total_count)
        """
        try:
            db = await self._get_db()
            collection = db.qa_history
            
            # Build query filter
            query_filter = {}
            
            if user_id:
                query_filter["user_id"] = user_id
            
            if bookmarked_only:
                query_filter["bookmarked"] = True
            
            if category:
                query_filter["category"] = category
            
            if search:
                query_filter["$or"] = [
                    {"question": {"$regex": search, "$options": "i"}},
                    {"answer": {"$regex": search, "$options": "i"}},
                    {"related_topics": {"$in": [{"$regex": search, "$options": "i"}]}}
                ]
            
            if date_from or date_to:
                date_filter = {}
                if date_from:
                    date_filter["$gte"] = date_from
                if date_to:
                    date_filter["$lte"] = date_to
                query_filter["timestamp"] = date_filter
            
            # Get total count
            total_count = await collection.count_documents(query_filter)
            
            # Build sort criteria
            sort_direction = 1 if sort_order == "asc" else -1
            sort_criteria = [(sort_by, sort_direction)]
            
            # Get paginated results
            skip = (page - 1) * page_size
            cursor = collection.find(query_filter).sort(sort_criteria).skip(skip).limit(page_size)
            
            qa_answers = []
            async for doc in cursor:
                # Update last accessed time
                await collection.update_one(
                    {"_id": doc["_id"]},
                    {"$set": {"last_accessed": datetime.utcnow()}, "$inc": {"view_count": 1}}
                )
                
                # Convert to QAAnswer
                qa_answer = QAAnswer(**doc)
                qa_answers.append(qa_answer)
            
            logger.info(f"Retrieved {len(qa_answers)} Q&A history items")
            return qa_answers, total_count
            
        except Exception as e:
            logger.error(f"Failed to get Q&A history: {str(e)}")
            return [], 0
    
    async def update_qa_rating(
        self,
        question_id: str,
        rating: int,
        feedback: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> bool:
        """
        Update Q&A rating and feedback
        
        Args:
            question_id: Question ID to update
            rating: Rating from 1-5
            feedback: Optional feedback text
            user_id: Optional user ID for authorization
            
        Returns:
            True if updated successfully, False otherwise
        """
        try:
            db = await self._get_db()
            collection = db.qa_history
            
            # Build update filter
            update_filter = {"question_id": question_id}
            if user_id:
                update_filter["user_id"] = user_id
            
            # Build update data
            update_data = {
                "user_rating": rating,
                "feedback_timestamp": datetime.utcnow(),
                "last_accessed": datetime.utcnow()
            }
            
            if feedback:
                update_data["user_feedback"] = feedback
            
            result = await collection.update_one(
                update_filter,
                {"$set": update_data, "$inc": {"view_count": 1}}
            )
            
            if result.matched_count > 0:
                logger.info(f"Updated Q&A rating: {question_id} - Rating: {rating}")
                return True
            else:
                logger.warning(f"Q&A not found for rating update: {question_id}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to update Q&A rating: {str(e)}")
            return False
    
    async def toggle_bookmark(
        self,
        question_id: str,
        bookmarked: bool,
        user_id: Optional[str] = None
    ) -> bool:
        """
        Toggle bookmark status for a Q&A
        
        Args:
            question_id: Question ID to update
            bookmarked: New bookmark status
            user_id: Optional user ID for authorization
            
        Returns:
            True if updated successfully, False otherwise
        """
        try:
            db = await self._get_db()
            collection = db.qa_history
            
            # Build update filter
            update_filter = {"question_id": question_id}
            if user_id:
                update_filter["user_id"] = user_id
            
            result = await collection.update_one(
                update_filter,
                {
                    "$set": {
                        "bookmarked": bookmarked,
                        "bookmark_timestamp": datetime.utcnow(),
                        "last_accessed": datetime.utcnow()
                    },
                    "$inc": {"view_count": 1}
                }
            )
            
            if result.matched_count > 0:
                action = "bookmarked" if bookmarked else "unbookmarked"
                logger.info(f"Q&A {action}: {question_id}")
                return True
            else:
                logger.warning(f"Q&A not found for bookmark toggle: {question_id}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to toggle bookmark: {str(e)}")
            return False
    
    async def delete_qa(
        self,
        question_id: str,
        user_id: Optional[str] = None
    ) -> bool:
        """
        Delete a Q&A from history
        
        Args:
            question_id: Question ID to delete
            user_id: Optional user ID for authorization
            
        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            db = await self._get_db()
            collection = db.qa_history
            
            # Build delete filter
            delete_filter = {"question_id": question_id}
            if user_id:
                delete_filter["user_id"] = user_id
            
            result = await collection.delete_one(delete_filter)
            
            if result.deleted_count > 0:
                logger.info(f"Deleted Q&A: {question_id}")
                return True
            else:
                logger.warning(f"Q&A not found for deletion: {question_id}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to delete Q&A: {str(e)}")
            return False
    
    async def clear_history(
        self,
        user_id: Optional[str] = None,
        older_than_days: Optional[int] = None
    ) -> int:
        """
        Clear Q&A history
        
        Args:
            user_id: Optional user ID to clear history for
            older_than_days: Optional age threshold in days
            
        Returns:
            Number of items deleted
        """
        try:
            db = await self._get_db()
            collection = db.qa_history
            
            # Build delete filter
            delete_filter = {}
            if user_id:
                delete_filter["user_id"] = user_id
            
            if older_than_days:
                cutoff_date = datetime.utcnow() - timedelta(days=older_than_days)
                delete_filter["timestamp"] = {"$lt": cutoff_date}
            
            result = await collection.delete_many(delete_filter)
            
            logger.info(f"Cleared {result.deleted_count} Q&A history items")
            return result.deleted_count
            
        except Exception as e:
            logger.error(f"Failed to clear Q&A history: {str(e)}")
            return 0
    
    async def get_analytics(
        self,
        user_id: Optional[str] = None,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get comprehensive Q&A analytics
        
        Args:
            user_id: Optional user ID to filter by
            days: Number of days to analyze
            
        Returns:
            Dictionary with analytics data
        """
        try:
            db = await self._get_db()
            collection = db.qa_history
            
            # Build base filter
            base_filter = {}
            if user_id:
                base_filter["user_id"] = user_id
            
            # Add date filter
            since_date = datetime.utcnow() - timedelta(days=days)
            date_filter = {**base_filter, "timestamp": {"$gte": since_date}}
            
            # Run analytics aggregations in parallel
            analytics_tasks = [
                self._get_basic_analytics(collection, date_filter),
                self._get_topic_analytics(collection, date_filter),
                self._get_activity_analytics(collection, date_filter),
                self._get_performance_analytics(collection, date_filter),
                self._get_user_engagement_analytics(collection, date_filter)
            ]
            
            results = await asyncio.gather(*analytics_tasks)
            
            analytics = {
                **results[0],  # Basic analytics
                "most_common_topics": results[1],
                "recent_activity": results[2],
                "performance_metrics": results[3],
                "user_engagement": results[4]
            }
            
            logger.info(f"Generated Q&A analytics for {days} days")
            return analytics
            
        except Exception as e:
            logger.error(f"Failed to get Q&A analytics: {str(e)}")
            return {}
    
    async def get_question_insights(
        self,
        question_id: str,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get detailed insights for a specific question
        
        Args:
            question_id: Question ID to analyze
            user_id: Optional user ID for authorization
            
        Returns:
            Dictionary with question insights
        """
        try:
            db = await self._get_db()
            collection = db.qa_history
            
            # Build query filter
            query_filter = {"question_id": question_id}
            if user_id:
                query_filter["user_id"] = user_id
            
            qa_doc = await collection.find_one(query_filter)
            if not qa_doc:
                return {}
            
            # Get similar questions
            similar_questions = await self._find_similar_questions(
                collection, qa_doc["question"], qa_doc.get("category"), user_id
            )
            
            # Calculate insights
            insights = {
                "question_id": question_id,
                "category": qa_doc.get("category", "unknown"),
                "complexity_score": qa_doc.get("complexity_score", 0),
                "view_count": qa_doc.get("view_count", 0),
                "last_accessed": qa_doc.get("last_accessed"),
                "confidence_score": qa_doc.get("confidence_score", 0),
                "user_rating": qa_doc.get("user_rating"),
                "processing_time": qa_doc.get("processing_time_seconds", 0),
                "citation_count": len(qa_doc.get("citations", [])),
                "follow_up_count": len(qa_doc.get("follow_up_questions", [])),
                "similar_questions": similar_questions,
                "improvement_suggestions": self._generate_improvement_suggestions(qa_doc)
            }
            
            return insights
            
        except Exception as e:
            logger.error(f"Failed to get question insights: {str(e)}")
            return {}
    
    def _categorize_question(self, question: str) -> str:
        """Categorize a question based on its content"""
        question_lower = question.lower()
        
        # Financial statement categories
        if any(term in question_lower for term in ["asset", "liability", "equity", "balance"]):
            return "balance_sheet"
        elif any(term in question_lower for term in ["revenue", "income", "profit", "loss", "expense"]):
            return "income_statement"
        elif any(term in question_lower for term in ["cash", "flow", "operating", "investing", "financing"]):
            return "cash_flow"
        elif any(term in question_lower for term in ["ratio", "margin", "return", "performance"]):
            return "ratios"
        elif any(term in question_lower for term in ["trend", "compare", "change", "growth"]):
            return "trends"
        elif any(term in question_lower for term in ["risk", "factor", "uncertainty"]):
            return "risk"
        else:
            return "general"
    
    def _calculate_complexity_score(self, qa_answer: QAAnswer) -> float:
        """Calculate complexity score for a Q&A based on various factors"""
        score = 0.0
        
        # Question length factor
        question_words = len(qa_answer.question.split())
        score += min(question_words / 20, 0.3)  # Max 0.3 for length
        
        # Answer length factor
        answer_words = len(qa_answer.answer.split())
        score += min(answer_words / 100, 0.2)  # Max 0.2 for answer length
        
        # Citation count factor
        citation_count = len(qa_answer.citations)
        score += min(citation_count / 10, 0.2)  # Max 0.2 for citations
        
        # Processing time factor
        if qa_answer.processing_time_seconds:
            score += min(qa_answer.processing_time_seconds / 10, 0.2)  # Max 0.2 for processing time
        
        # Confidence factor (inverse - lower confidence = higher complexity)
        score += (1 - qa_answer.confidence_score) * 0.1  # Max 0.1
        
        return min(score, 1.0)
    
    async def _get_basic_analytics(self, collection, date_filter: Dict) -> Dict[str, Any]:
        """Get basic analytics metrics"""
        pipeline = [
            {"$match": date_filter},
            {
                "$group": {
                    "_id": None,
                    "total_questions": {"$sum": 1},
                    "average_confidence": {"$avg": "$confidence_score"},
                    "average_rating": {"$avg": "$user_rating"},
                    "total_processing_time": {"$sum": "$processing_time_seconds"},
                    "total_view_count": {"$sum": "$view_count"},
                    "bookmarked_count": {"$sum": {"$cond": ["$bookmarked", 1, 0]}}
                }
            }
        ]
        
        result = await collection.aggregate(pipeline).to_list(1)
        if result:
            data = result[0]
            return {
                "total_questions": data.get("total_questions", 0),
                "average_confidence": data.get("average_confidence", 0.0),
                "average_rating": data.get("average_rating"),
                "total_processing_time": data.get("total_processing_time", 0.0),
                "total_view_count": data.get("total_view_count", 0),
                "bookmarked_count": data.get("bookmarked_count", 0)
            }
        
        return {
            "total_questions": 0,
            "average_confidence": 0.0,
            "average_rating": None,
            "total_processing_time": 0.0,
            "total_view_count": 0,
            "bookmarked_count": 0
        }
    
    async def _get_topic_analytics(self, collection, date_filter: Dict) -> List[Dict[str, Any]]:
        """Get topic analytics"""
        pipeline = [
            {"$match": date_filter},
            {"$unwind": "$related_topics"},
            {
                "$group": {
                    "_id": "$related_topics",
                    "count": {"$sum": 1},
                    "avg_confidence": {"$avg": "$confidence_score"},
                    "avg_rating": {"$avg": "$user_rating"}
                }
            },
            {"$sort": {"count": -1}},
            {"$limit": 10}
        ]
        
        result = await collection.aggregate(pipeline).to_list(10)
        return [
            {
                "topic": doc["_id"],
                "count": doc["count"],
                "average_confidence": doc["avg_confidence"],
                "average_rating": doc["avg_rating"]
            }
            for doc in result
        ]
    
    async def _get_activity_analytics(self, collection, date_filter: Dict) -> List[Dict[str, Any]]:
        """Get activity analytics"""
        pipeline = [
            {"$match": date_filter},
            {
                "$group": {
                    "_id": {
                        "$dateToString": {
                            "format": "%Y-%m-%d",
                            "date": "$timestamp"
                        }
                    },
                    "question_count": {"$sum": 1},
                    "avg_confidence": {"$avg": "$confidence_score"},
                    "avg_processing_time": {"$avg": "$processing_time_seconds"}
                }
            },
            {"$sort": {"_id": -1}},
            {"$limit": 30}
        ]
        
        result = await collection.aggregate(pipeline).to_list(30)
        return [
            {
                "date": doc["_id"],
                "question_count": doc["question_count"],
                "average_confidence": doc["avg_confidence"],
                "average_processing_time": doc["avg_processing_time"]
            }
            for doc in result
        ]
    
    async def _get_performance_analytics(self, collection, date_filter: Dict) -> Dict[str, Any]:
        """Get performance analytics"""
        # Get high confidence percentage
        total_count = await collection.count_documents(date_filter)
        high_conf_count = await collection.count_documents({
            **date_filter,
            "confidence_score": {"$gte": 0.8}
        })
        
        # Get average processing time by category
        category_pipeline = [
            {"$match": date_filter},
            {
                "$group": {
                    "_id": "$category",
                    "avg_processing_time": {"$avg": "$processing_time_seconds"},
                    "count": {"$sum": 1}
                }
            }
        ]
        
        category_result = await collection.aggregate(category_pipeline).to_list(20)
        
        return {
            "high_confidence_percentage": (high_conf_count / max(total_count, 1)) * 100,
            "category_performance": [
                {
                    "category": doc["_id"],
                    "average_processing_time": doc["avg_processing_time"],
                    "question_count": doc["count"]
                }
                for doc in category_result
            ]
        }
    
    async def _get_user_engagement_analytics(self, collection, date_filter: Dict) -> Dict[str, Any]:
        """Get user engagement analytics"""
        pipeline = [
            {"$match": date_filter},
            {
                "$group": {
                    "_id": None,
                    "avg_view_count": {"$avg": "$view_count"},
                    "rated_questions": {"$sum": {"$cond": [{"$ne": ["$user_rating", None]}, 1, 0]}},
                    "questions_with_feedback": {"$sum": {"$cond": [{"$ne": ["$user_feedback", None]}, 1, 0]}},
                    "total_questions": {"$sum": 1}
                }
            }
        ]
        
        result = await collection.aggregate(pipeline).to_list(1)
        if result:
            data = result[0]
            total = data["total_questions"]
            return {
                "average_views_per_question": data["avg_view_count"],
                "rating_percentage": (data["rated_questions"] / max(total, 1)) * 100,
                "feedback_percentage": (data["questions_with_feedback"] / max(total, 1)) * 100,
                "engagement_score": (data["avg_view_count"] + data["rated_questions"]) / max(total, 1)
            }
        
        return {
            "average_views_per_question": 0,
            "rating_percentage": 0,
            "feedback_percentage": 0,
            "engagement_score": 0
        }
    
    async def _find_similar_questions(
        self, 
        collection, 
        question: str, 
        category: Optional[str], 
        user_id: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Find similar questions"""
        # Simple similarity based on category and keywords
        query_filter = {}
        if user_id:
            query_filter["user_id"] = user_id
        if category:
            query_filter["category"] = category
        
        # Add text search
        keywords = question.lower().split()[:5]  # Use first 5 words
        if keywords:
            query_filter["question"] = {"$regex": "|".join(keywords), "$options": "i"}
        
        cursor = collection.find(query_filter).limit(5)
        similar = []
        async for doc in cursor:
            similar.append({
                "question_id": doc["question_id"],
                "question": doc["question"],
                "confidence_score": doc.get("confidence_score", 0),
                "user_rating": doc.get("user_rating")
            })
        
        return similar
    
    def _generate_improvement_suggestions(self, qa_doc: Dict) -> List[str]:
        """Generate improvement suggestions for a Q&A"""
        suggestions = []
        
        confidence = qa_doc.get("confidence_score", 0)
        rating = qa_doc.get("user_rating")
        processing_time = qa_doc.get("processing_time_seconds", 0)
        citation_count = len(qa_doc.get("citations", []))
        
        if confidence < 0.7:
            suggestions.append("Consider rephrasing the question for better clarity")
        
        if rating and rating < 3:
            suggestions.append("Review answer quality and add more detailed explanations")
        
        if processing_time > 10:
            suggestions.append("Optimize document search to reduce processing time")
        
        if citation_count < 2:
            suggestions.append("Include more supporting citations for better credibility")
        
        if not qa_doc.get("follow_up_questions"):
            suggestions.append("Add relevant follow-up questions to enhance user engagement")
        
        return suggestions