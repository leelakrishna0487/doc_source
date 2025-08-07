"""
DocIQ™ Q&A Agent

PydanticAI-powered agent for natural language question answering over financial documents.
Uses vector search with ChromaDB for relevant content retrieval and structured answer generation.
"""

from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime
import asyncio

from pydantic_ai import Agent
from pydantic_ai.tools import Tool

from app.agents.base import BaseAgent
from app.models.pydantic.financial_models import QAAnswer, CitationSource
from app.db.chromadb_client import DocIQChromaDBClient
from app.services.dociq_settings_service import DocIQSettingsService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class QAAgent(BaseAgent):
    """
    DocIQ™ Q&A Agent using PydanticAI for intelligent question answering
    
    Features:
    - Vector search for relevant content retrieval
    - Structured answer generation with citations
    - Follow-up question suggestions
    - Confidence scoring and quality assessment
    """
    
    def __init__(self, chromadb_client: DocIQChromaDBClient, settings_service: DocIQSettingsService):
        super().__init__("QAAgent")
        self.chromadb_client = chromadb_client
        self.settings_service = settings_service
        self.pydantic_agent = None
        self._initialize_agent()
    
    def _initialize_agent(self):
        """Initialize PydanticAI agent with tools and configuration"""
        try:
            # Get current settings
            settings = asyncio.run(self.settings_service.get_settings())
            
            # Initialize PydanticAI agent
            self.pydantic_agent = Agent(
                model=f"{settings.llm_provider}:{settings.llm_model}",
                result_type=QAAnswer,
                system_prompt=self._get_qa_system_prompt(),
                tools=[
                    self._create_vector_search_tool(),
                    self._create_citation_tool(),
                    self._create_follow_up_tool(),
                    self._create_document_context_tool()
                ]
            )
            
            # Store Q&A specific configuration
            self.max_context_length = 8000  # Maximum context length for Q&A
            self.similarity_threshold = settings.qa_similarity_threshold
            self.max_results = settings.qa_max_results
            self.enable_follow_ups = settings.qa_enable_follow_ups
            
            logger.info("QAAgent initialized with PydanticAI")
            
        except Exception as e:
            logger.error(f"Failed to initialize QAAgent: {str(e)}")
            raise
    
    def _get_qa_system_prompt(self) -> str:
        """Get the system prompt for Q&A agent"""
        return """
You are DocIQ™, an expert financial document analysis assistant. Your role is to answer questions about financial documents with accuracy, precision, and proper citations.

CORE RESPONSIBILITIES:
1. Answer questions based ONLY on the provided document content
2. Provide accurate citations with document references
3. Assess confidence and completeness of answers
4. Suggest relevant follow-up questions
5. Identify limitations and assumptions

ANSWER GUIDELINES:
- Be precise and factual - only state what is explicitly supported by the documents
- Always provide specific citations (document ID, page number, section when available)
- If information is insufficient, clearly state limitations
- Use financial terminology appropriately
- Structure answers clearly with supporting evidence

CITATION REQUIREMENTS:
- Every factual claim must have a citation
- Include document ID, page number, and relevant text excerpt
- Rank citations by relevance and confidence
- Distinguish between primary and supporting sources

QUALITY STANDARDS:
- Confidence score: How certain you are about the answer (0.0-1.0)
- Completeness score: How fully the question is answered (0.0-1.0)
- Relevance score: How relevant the answer is to the question (0.0-1.0)

FOLLOW-UP SUGGESTIONS:
- Suggest 2-3 relevant follow-up questions when appropriate
- Focus on related financial metrics, trends, or analysis opportunities
- Consider different perspectives or time periods

Remember: Accuracy and proper attribution are paramount. If you cannot answer confidently based on available documents, say so clearly.
"""
    
    def _create_vector_search_tool(self) -> Tool:
        """Create vector search tool for content retrieval"""
        @Tool
        async def search_documents(
            query: str, 
            document_ids: Optional[List[str]] = None,
            collection_name: str = "financial_documents",
            max_results: int = 10
        ) -> List[Dict[str, Any]]:
            """
            Search relevant content in documents using vector similarity
            
            Args:
                query: Search query text
                document_ids: Optional list of specific document IDs to search
                collection_name: ChromaDB collection to search
                max_results: Maximum number of results to return
            
            Returns:
                List of search results with content and metadata
            """
            try:
                # Build metadata filters if document IDs specified
                where_filter = None
                if document_ids:
                    where_filter = {"document_id": {"$in": document_ids}}
                
                # Perform vector search
                results = await self.chromadb_client.query_with_metadata_filters(
                    collection_name=collection_name,
                    query_embeddings=[[0.0] * 384],  # Placeholder - would use actual embedding
                    metadata_filters=where_filter or {},
                    n_results=min(max_results, self.max_results),
                    include=["documents", "metadatas", "distances"]
                )
                
                # Format results for the agent
                formatted_results = []
                if results.get("documents") and len(results["documents"]) > 0:
                    documents = results["documents"][0]  # First query results
                    metadatas = results.get("metadatas", [[]])[0]
                    distances = results.get("distances", [[]])[0]
                    
                    for i, (doc, metadata, distance) in enumerate(zip(documents, metadatas, distances)):
                        formatted_results.append({
                            "content": doc,
                            "metadata": metadata or {},
                            "similarity_score": 1.0 - distance if distance else 0.0,
                            "document_id": metadata.get("document_id") if metadata else f"doc_{i}",
                            "page_number": metadata.get("page_number") if metadata else None,
                            "section": metadata.get("section") if metadata else None,
                            "filing_type": metadata.get("filing_type") if metadata else None,
                            "filing_date": metadata.get("filing_date") if metadata else None
                        })
                
                # Filter by similarity threshold
                filtered_results = [
                    r for r in formatted_results 
                    if r["similarity_score"] >= self.similarity_threshold
                ]
                
                logger.info(f"Vector search returned {len(filtered_results)} relevant results")
                return filtered_results
                
            except Exception as e:
                logger.error(f"Vector search failed: {str(e)}")
                return []
        
        return search_documents
    
    def _create_citation_tool(self) -> Tool:
        """Create citation generation tool"""
        @Tool
        async def generate_citations(
            content_sources: List[Dict[str, Any]], 
            answer_text: str
        ) -> List[CitationSource]:
            """
            Generate proper citations for answer sources
            
            Args:
                content_sources: List of content sources from vector search
                answer_text: The generated answer text
            
            Returns:
                List of CitationSource objects
            """
            try:
                citations = []
                
                for source in content_sources:
                    # Extract relevant text excerpt (first 200 chars of content)
                    content = source.get("content", "")
                    text_excerpt = content[:200] + "..." if len(content) > 200 else content
                    
                    citation = CitationSource(
                        document_id=source.get("document_id", "unknown"),
                        document_title=source.get("metadata", {}).get("document_title"),
                        page_number=source.get("page_number"),
                        section=source.get("section"),
                        table_number=source.get("metadata", {}).get("table_number"),
                        text_excerpt=text_excerpt,
                        confidence_score=source.get("similarity_score", 0.5)
                    )
                    citations.append(citation)
                
                # Sort citations by confidence score (highest first)
                citations.sort(key=lambda x: x.confidence_score, reverse=True)
                
                logger.info(f"Generated {len(citations)} citations")
                return citations
                
            except Exception as e:
                logger.error(f"Citation generation failed: {str(e)}")
                return []
        
        return generate_citations
    
    def _create_follow_up_tool(self) -> Tool:
        """Create follow-up question suggestion tool"""
        @Tool
        async def suggest_follow_ups(
            question: str, 
            answer: str, 
            document_context: List[Dict[str, Any]]
        ) -> List[str]:
            """
            Suggest relevant follow-up questions
            
            Args:
                question: Original question
                answer: Generated answer
                document_context: Available document context
            
            Returns:
                List of suggested follow-up questions
            """
            try:
                if not self.enable_follow_ups:
                    return []
                
                follow_ups = []
                
                # Analyze document context to suggest relevant questions
                filing_types = set()
                companies = set()
                periods = set()
                
                for doc in document_context:
                    metadata = doc.get("metadata", {})
                    if metadata.get("filing_type"):
                        filing_types.add(metadata["filing_type"])
                    if metadata.get("company_name"):
                        companies.add(metadata["company_name"])
                    if metadata.get("period_ended_on"):
                        periods.add(metadata["period_ended_on"])
                
                # Generate contextual follow-up questions
                if len(periods) > 1:
                    follow_ups.append("How do these metrics compare across different reporting periods?")
                
                if len(companies) > 1:
                    follow_ups.append("How do these figures compare between different companies?")
                
                if "balance" in question.lower() or "asset" in question.lower():
                    follow_ups.extend([
                        "What are the key drivers of changes in this balance sheet item?",
                        "How does this relate to the company's cash flow?"
                    ])
                
                if "revenue" in question.lower() or "income" in question.lower():
                    follow_ups.extend([
                        "What are the main components of this revenue/income?",
                        "How has this metric trended over time?"
                    ])
                
                if "debt" in question.lower() or "liability" in question.lower():
                    follow_ups.extend([
                        "What are the terms and maturity of this debt?",
                        "How does this impact the company's financial flexibility?"
                    ])
                
                # Limit to top 3 most relevant follow-ups
                return follow_ups[:3]
                
            except Exception as e:
                logger.error(f"Follow-up generation failed: {str(e)}")
                return []
        
        return suggest_follow_ups
    
    def _create_document_context_tool(self) -> Tool:
        """Create document context analysis tool"""
        @Tool
        async def analyze_document_context(
            document_ids: List[str]
        ) -> Dict[str, Any]:
            """
            Analyze available document context for better Q&A
            
            Args:
                document_ids: List of document IDs to analyze
            
            Returns:
                Dictionary with document context analysis
            """
            try:
                context = {
                    "total_documents": len(document_ids),
                    "filing_types": [],
                    "companies": [],
                    "date_range": {"earliest": None, "latest": None},
                    "document_types": {},
                    "coverage_assessment": "partial"
                }
                
                # Get document metadata from ChromaDB
                for doc_id in document_ids:
                    try:
                        # Query for document metadata
                        results = await self.chromadb_client.query_with_metadata_filters(
                            collection_name="financial_documents",
                            query_embeddings=[[0.0] * 384],  # Placeholder
                            metadata_filters={"document_id": doc_id},
                            n_results=1,
                            include=["metadatas"]
                        )
                        
                        if results.get("metadatas") and len(results["metadatas"]) > 0:
                            metadata = results["metadatas"][0][0] if results["metadatas"][0] else {}
                            
                            # Extract filing type
                            filing_type = metadata.get("filing_type")
                            if filing_type and filing_type not in context["filing_types"]:
                                context["filing_types"].append(filing_type)
                            
                            # Extract company
                            company = metadata.get("company_name")
                            if company and company not in context["companies"]:
                                context["companies"].append(company)
                            
                            # Track document types
                            doc_type = metadata.get("document_type", "unknown")
                            context["document_types"][doc_type] = context["document_types"].get(doc_type, 0) + 1
                            
                            # Update date range
                            filing_date = metadata.get("filing_date")
                            if filing_date:
                                if not context["date_range"]["earliest"] or filing_date < context["date_range"]["earliest"]:
                                    context["date_range"]["earliest"] = filing_date
                                if not context["date_range"]["latest"] or filing_date > context["date_range"]["latest"]:
                                    context["date_range"]["latest"] = filing_date
                    
                    except Exception as e:
                        logger.warning(f"Failed to get metadata for document {doc_id}: {str(e)}")
                        continue
                
                # Assess coverage
                if len(context["filing_types"]) >= 3:
                    context["coverage_assessment"] = "comprehensive"
                elif len(context["filing_types"]) >= 2:
                    context["coverage_assessment"] = "good"
                else:
                    context["coverage_assessment"] = "limited"
                
                return context
                
            except Exception as e:
                logger.error(f"Document context analysis failed: {str(e)}")
                return {"error": str(e)}
        
        return analyze_document_context
    
    async def execute(self, question: str, document_ids: Optional[List[str]] = None, 
                     user_id: Optional[str] = None, session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute Q&A processing for a given question
        
        Args:
            question: The question to answer
            document_ids: Optional list of specific documents to search
            user_id: Optional user identifier
            session_id: Optional session identifier
        
        Returns:
            Dictionary containing the QAAnswer and processing metadata
        """
        try:
            self.set_status(self.AgentStatus.RUNNING)
            start_time = datetime.utcnow()
            
            # Generate unique question ID
            question_id = str(uuid.uuid4())
            
            # Prepare dependencies for PydanticAI
            deps = {
                "question_id": question_id,
                "document_ids": document_ids or [],
                "user_id": user_id,
                "session_id": session_id,
                "timestamp": start_time
            }
            
            # Use PydanticAI for structured Q&A processing
            result = await self.pydantic_agent.run(
                user_prompt=f"Answer this question about financial documents: {question}",
                message_history=[],
                deps=deps
            )
            
            # Calculate processing time
            processing_time = (datetime.utcnow() - start_time).total_seconds()
            
            # Get the QAAnswer from result
            qa_answer = result.data
            
            # Update processing metadata
            qa_answer.processing_time_seconds = processing_time
            qa_answer.user_id = user_id
            qa_answer.session_id = session_id
            
            self.set_status(self.AgentStatus.COMPLETED)
            
            logger.info(f"Q&A processing completed for question: {question[:50]}...")
            
            return {
                "success": True,
                "qa_answer": qa_answer,
                "processing_time_seconds": processing_time,
                "question_id": question_id
            }
            
        except Exception as e:
            self.set_status(self.AgentStatus.FAILED)
            logger.error(f"Q&A processing failed: {str(e)}")
            
            return {
                "success": False,
                "error": str(e),
                "question_id": question_id if 'question_id' in locals() else None
            }
    
    async def answer_question(
        self, 
        question: str, 
        document_ids: Optional[List[str]] = None,
        collection_name: str = "financial_documents",
        user_context: Optional[Dict[str, Any]] = None
    ) -> QAAnswer:
        """
        Answer a question using vector search and structured generation
        
        Args:
            question: The question to answer
            document_ids: Optional list of specific documents to search
            collection_name: ChromaDB collection to search
            user_context: Optional user context information
        
        Returns:
            QAAnswer object with structured response
        """
        try:
            # Execute the full Q&A pipeline
            result = await self.execute(
                question=question,
                document_ids=document_ids,
                user_id=user_context.get("user_id") if user_context else None,
                session_id=user_context.get("session_id") if user_context else None
            )
            
            if result["success"]:
                return result["qa_answer"]
            else:
                # Return error answer
                return QAAnswer(
                    question_id=result.get("question_id", str(uuid.uuid4())),
                    question=question,
                    answer=f"I apologize, but I encountered an error while processing your question: {result['error']}",
                    confidence_score=0.0,
                    model_used="error_fallback",
                    limitations=["Processing error occurred", "Unable to search documents"],
                    timestamp=datetime.utcnow()
                )
                
        except Exception as e:
            logger.error(f"Question answering failed: {str(e)}")
            
            # Return error answer
            return QAAnswer(
                question_id=str(uuid.uuid4()),
                question=question,
                answer=f"I apologize, but I encountered an unexpected error: {str(e)}",
                confidence_score=0.0,
                model_used="error_fallback",
                limitations=["Unexpected error occurred"],
                timestamp=datetime.utcnow()
            )
    
    async def get_question_suggestions(
        self, 
        document_ids: List[str],
        context: Optional[str] = None
    ) -> List[str]:
        """
        Get suggested questions based on available documents
        
        Args:
            document_ids: List of document IDs to analyze
            context: Optional context for suggestions
        
        Returns:
            List of suggested questions
        """
        try:
            # Analyze document context
            doc_context = await self._create_document_context_tool()(document_ids)
            
            suggestions = []
            
            # Generate suggestions based on document types
            filing_types = doc_context.get("filing_types", [])
            
            if "10-K" in filing_types or "annual_report" in filing_types:
                suggestions.extend([
                    "What are the company's total assets and how have they changed?",
                    "What is the company's revenue and net income for the latest period?",
                    "What are the main risk factors mentioned in the filing?",
                    "How much debt does the company have and what are the terms?"
                ])
            
            if "10-Q" in filing_types or "quarterly_report" in filing_types:
                suggestions.extend([
                    "How did quarterly revenue compare to the same quarter last year?",
                    "What are the key changes in working capital this quarter?",
                    "Are there any significant events or transactions this quarter?"
                ])
            
            if len(doc_context.get("companies", [])) > 1:
                suggestions.extend([
                    "How do the financial metrics compare between these companies?",
                    "Which company has stronger profitability ratios?",
                    "How do the debt levels compare across companies?"
                ])
            
            # Add general financial analysis questions
            suggestions.extend([
                "What are the key financial trends over time?",
                "What is the company's cash position and cash flow?",
                "What are the main components of operating expenses?"
            ])
            
            # Return unique suggestions (limit to 8)
            unique_suggestions = list(dict.fromkeys(suggestions))[:8]
            
            return unique_suggestions
            
        except Exception as e:
            logger.error(f"Question suggestion generation failed: {str(e)}")
            return [
                "What are the company's total assets?",
                "What is the latest revenue figure?",
                "How much cash does the company have?",
                "What are the main business segments?"
            ]
    
    async def rate_answer(
        self, 
        question_id: str, 
        rating: int, 
        feedback: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> bool:
        """
        Rate an answer for quality improvement
        
        Args:
            question_id: ID of the question/answer to rate
            rating: Rating from 1-5
            feedback: Optional text feedback
            user_id: Optional user identifier
        
        Returns:
            True if rating was recorded successfully
        """
        try:
            # In a full implementation, this would update the answer in the database
            # For now, we'll log the feedback
            logger.info(f"Answer rating received - Question ID: {question_id}, Rating: {rating}, User: {user_id}")
            
            if feedback:
                logger.info(f"User feedback: {feedback}")
            
            # TODO: Implement database storage for ratings and feedback
            # This would be used for model improvement and quality monitoring
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to record answer rating: {str(e)}")
            return False