"""
Unit tests for DocIQ™ Q&A Agent

Tests the PydanticAI-powered Q&A agent functionality including vector search,
citation generation, and structured answer generation.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
from typing import List, Dict, Any

from app.agents.qa_agent import QAAgent
from app.models.pydantic.financial_models import QAAnswer, CitationSource
from app.db.chromadb_client import DocIQChromaDBClient
from app.services.dociq_settings_service import DocIQSettingsService
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel


class TestQAAgent:
    """Test suite for QAAgent"""
    
    @pytest.fixture
    def mock_chromadb_client(self):
        """Mock ChromaDB client"""
        client = Mock(spec=DocIQChromaDBClient)
        client.query_with_metadata_filters = AsyncMock()
        return client
    
    @pytest.fixture
    def mock_settings_service(self):
        """Mock settings service"""
        service = Mock(spec=DocIQSettingsService)
        settings = DocIQSettingsModel(
            llm_provider="openai",
            llm_model="gpt-4",
            qa_similarity_threshold=0.7,
            qa_max_results=10,
            qa_enable_follow_ups=True
        )
        service.get_settings = AsyncMock(return_value=settings)
        return service
    
    @pytest.fixture
    def qa_agent(self, mock_chromadb_client, mock_settings_service):
        """Create QAAgent instance for testing"""
        with patch('app.agents.qa_agent.Agent'):
            agent = QAAgent(mock_chromadb_client, mock_settings_service)
            return agent
    
    @pytest.fixture
    def sample_search_results(self):
        """Sample vector search results"""
        return {
            "documents": [[
                "The company reported total assets of $1.2 billion as of December 31, 2023.",
                "Revenue for the fiscal year 2023 was $500 million, an increase of 15% from 2022.",
                "Cash and cash equivalents totaled $150 million at year end."
            ]],
            "metadatas": [[
                {
                    "document_id": "doc_001",
                    "document_title": "Annual Report 2023",
                    "page_number": 45,
                    "section": "Balance Sheet",
                    "filing_type": "10-K",
                    "filing_date": "2024-03-15",
                    "company_name": "Test Company Inc."
                },
                {
                    "document_id": "doc_001", 
                    "document_title": "Annual Report 2023",
                    "page_number": 32,
                    "section": "Income Statement",
                    "filing_type": "10-K",
                    "filing_date": "2024-03-15",
                    "company_name": "Test Company Inc."
                },
                {
                    "document_id": "doc_001",
                    "document_title": "Annual Report 2023", 
                    "page_number": 45,
                    "section": "Balance Sheet",
                    "filing_type": "10-K",
                    "filing_date": "2024-03-15",
                    "company_name": "Test Company Inc."
                }
            ]],
            "distances": [[0.2, 0.3, 0.25]]
        }
    
    @pytest.mark.asyncio
    async def test_agent_initialization(self, mock_chromadb_client, mock_settings_service):
        """Test QAAgent initialization"""
        with patch('app.agents.qa_agent.Agent') as mock_agent_class:
            mock_agent_instance = Mock()
            mock_agent_class.return_value = mock_agent_instance
            
            agent = QAAgent(mock_chromadb_client, mock_settings_service)
            
            assert agent.name == "QAAgent"
            assert agent.chromadb_client == mock_chromadb_client
            assert agent.settings_service == mock_settings_service
            assert agent.pydantic_agent == mock_agent_instance
            
            # Verify agent was initialized with correct parameters
            mock_agent_class.assert_called_once()
            call_args = mock_agent_class.call_args
            assert call_args[1]["result_type"] == QAAnswer
            assert "DocIQ™" in call_args[1]["system_prompt"]
            assert len(call_args[1]["tools"]) == 4  # 4 tools expected
    
    @pytest.mark.asyncio
    async def test_vector_search_tool(self, qa_agent, sample_search_results):
        """Test vector search tool functionality"""
        # Mock ChromaDB response
        qa_agent.chromadb_client.query_with_metadata_filters.return_value = sample_search_results
        
        # Get the vector search tool
        search_tool = qa_agent._create_vector_search_tool()
        
        # Test search
        results = await search_tool(
            query="What are the total assets?",
            document_ids=["doc_001"],
            max_results=5
        )
        
        assert len(results) == 3
        assert results[0]["content"] == "The company reported total assets of $1.2 billion as of December 31, 2023."
        assert results[0]["document_id"] == "doc_001"
        assert results[0]["page_number"] == 45
        assert results[0]["section"] == "Balance Sheet"
        assert results[0]["similarity_score"] == 0.8  # 1.0 - 0.2
        
        # Verify ChromaDB was called correctly
        qa_agent.chromadb_client.query_with_metadata_filters.assert_called_once()
        call_args = qa_agent.chromadb_client.query_with_metadata_filters.call_args
        assert call_args[1]["collection_name"] == "financial_documents"
        assert call_args[1]["metadata_filters"] == {"document_id": {"$in": ["doc_001"]}}
        assert call_args[1]["n_results"] == 5
    
    @pytest.mark.asyncio
    async def test_citation_generation_tool(self, qa_agent):
        """Test citation generation tool"""
        # Get the citation tool
        citation_tool = qa_agent._create_citation_tool()
        
        # Sample content sources
        content_sources = [
            {
                "content": "The company reported total assets of $1.2 billion as of December 31, 2023. This represents a 10% increase from the previous year.",
                "document_id": "doc_001",
                "page_number": 45,
                "section": "Balance Sheet",
                "similarity_score": 0.9,
                "metadata": {
                    "document_title": "Annual Report 2023",
                    "table_number": 1
                }
            },
            {
                "content": "Revenue for fiscal 2023 was $500 million.",
                "document_id": "doc_001", 
                "page_number": 32,
                "section": "Income Statement",
                "similarity_score": 0.7,
                "metadata": {
                    "document_title": "Annual Report 2023"
                }
            }
        ]
        
        # Generate citations
        citations = await citation_tool(content_sources, "Test answer")
        
        assert len(citations) == 2
        
        # Check first citation (should be highest confidence)
        assert citations[0].document_id == "doc_001"
        assert citations[0].document_title == "Annual Report 2023"
        assert citations[0].page_number == 45
        assert citations[0].section == "Balance Sheet"
        assert citations[0].table_number == 1
        assert citations[0].confidence_score == 0.9
        assert "The company reported total assets" in citations[0].text_excerpt
        
        # Check second citation
        assert citations[1].document_id == "doc_001"
        assert citations[1].page_number == 32
        assert citations[1].section == "Income Statement"
        assert citations[1].confidence_score == 0.7
    
    @pytest.mark.asyncio
    async def test_follow_up_suggestions_tool(self, qa_agent):
        """Test follow-up question suggestions"""
        # Get the follow-up tool
        follow_up_tool = qa_agent._create_follow_up_tool()
        
        # Sample document context
        document_context = [
            {
                "metadata": {
                    "filing_type": "10-K",
                    "company_name": "Test Company Inc.",
                    "period_ended_on": "2023-12-31"
                }
            },
            {
                "metadata": {
                    "filing_type": "10-K", 
                    "company_name": "Test Company Inc.",
                    "period_ended_on": "2022-12-31"
                }
            }
        ]
        
        # Test follow-up suggestions for revenue question
        follow_ups = await follow_up_tool(
            question="What was the company's revenue in 2023?",
            answer="The company's revenue was $500 million in 2023.",
            document_context=document_context
        )
        
        assert len(follow_ups) <= 3
        assert any("compare" in q.lower() for q in follow_ups)  # Should suggest comparison
        assert any("revenue" in q.lower() or "income" in q.lower() for q in follow_ups)
    
    @pytest.mark.asyncio
    async def test_document_context_analysis_tool(self, qa_agent):
        """Test document context analysis"""
        # Mock ChromaDB responses for document metadata
        qa_agent.chromadb_client.query_with_metadata_filters.return_value = {
            "metadatas": [[{
                "document_id": "doc_001",
                "filing_type": "10-K",
                "company_name": "Test Company Inc.",
                "filing_date": "2024-03-15",
                "document_type": "annual_report"
            }]]
        }
        
        # Get the context analysis tool
        context_tool = qa_agent._create_document_context_tool()
        
        # Analyze context
        context = await context_tool(["doc_001", "doc_002"])
        
        assert context["total_documents"] == 2
        assert "10-K" in context["filing_types"]
        assert "Test Company Inc." in context["companies"]
        assert context["document_types"]["annual_report"] == 1
        assert context["coverage_assessment"] in ["limited", "good", "comprehensive"]
    
    @pytest.mark.asyncio
    async def test_execute_success(self, qa_agent):
        """Test successful Q&A execution"""
        # Mock PydanticAI agent response
        mock_result = Mock()
        mock_result.data = QAAnswer(
            question_id="test_id",
            question="What are the total assets?",
            answer="The company's total assets are $1.2 billion.",
            confidence_score=0.9,
            model_used="gpt-4"
        )
        qa_agent.pydantic_agent.run = AsyncMock(return_value=mock_result)
        
        # Execute Q&A
        result = await qa_agent.execute(
            question="What are the total assets?",
            document_ids=["doc_001"],
            user_id="user_123",
            session_id="session_456"
        )
        
        assert result["success"] is True
        assert "qa_answer" in result
        assert "processing_time_seconds" in result
        assert "question_id" in result
        
        qa_answer = result["qa_answer"]
        assert qa_answer.question == "What are the total assets?"
        assert qa_answer.answer == "The company's total assets are $1.2 billion."
        assert qa_answer.confidence_score == 0.9
        assert qa_answer.user_id == "user_123"
        assert qa_answer.session_id == "session_456"
        assert qa_answer.processing_time_seconds is not None
    
    @pytest.mark.asyncio
    async def test_execute_failure(self, qa_agent):
        """Test Q&A execution failure handling"""
        # Mock PydanticAI agent to raise exception
        qa_agent.pydantic_agent.run = AsyncMock(side_effect=Exception("Test error"))
        
        # Execute Q&A
        result = await qa_agent.execute(
            question="What are the total assets?",
            document_ids=["doc_001"]
        )
        
        assert result["success"] is False
        assert "error" in result
        assert result["error"] == "Test error"
        assert result["question_id"] is not None
    
    @pytest.mark.asyncio
    async def test_answer_question_success(self, qa_agent):
        """Test answer_question method success"""
        # Mock execute method
        qa_agent.execute = AsyncMock(return_value={
            "success": True,
            "qa_answer": QAAnswer(
                question_id="test_id",
                question="Test question",
                answer="Test answer",
                confidence_score=0.8,
                model_used="gpt-4"
            )
        })
        
        # Answer question
        answer = await qa_agent.answer_question(
            question="Test question",
            document_ids=["doc_001"],
            user_context={"user_id": "user_123", "session_id": "session_456"}
        )
        
        assert isinstance(answer, QAAnswer)
        assert answer.question == "Test question"
        assert answer.answer == "Test answer"
        assert answer.confidence_score == 0.8
    
    @pytest.mark.asyncio
    async def test_answer_question_error(self, qa_agent):
        """Test answer_question error handling"""
        # Mock execute method to return error
        qa_agent.execute = AsyncMock(return_value={
            "success": False,
            "error": "Test error",
            "question_id": "test_id"
        })
        
        # Answer question
        answer = await qa_agent.answer_question(
            question="Test question",
            document_ids=["doc_001"]
        )
        
        assert isinstance(answer, QAAnswer)
        assert answer.question == "Test question"
        assert "error while processing" in answer.answer
        assert answer.confidence_score == 0.0
        assert "Processing error occurred" in answer.limitations
    
    @pytest.mark.asyncio
    async def test_get_question_suggestions(self, qa_agent):
        """Test question suggestions generation"""
        # Mock document context analysis
        mock_context = {
            "filing_types": ["10-K", "10-Q"],
            "companies": ["Test Company Inc."],
            "document_types": {"annual_report": 1, "quarterly_report": 1},
            "coverage_assessment": "good"
        }
        
        with patch.object(qa_agent, '_create_document_context_tool') as mock_tool:
            mock_tool.return_value = AsyncMock(return_value=mock_context)
            
            suggestions = await qa_agent.get_question_suggestions(
                document_ids=["doc_001", "doc_002"]
            )
            
            assert len(suggestions) <= 8
            assert any("assets" in s.lower() for s in suggestions)
            assert any("revenue" in s.lower() for s in suggestions)
            assert any("quarterly" in s.lower() for s in suggestions)  # Should include quarterly questions
    
    @pytest.mark.asyncio
    async def test_rate_answer(self, qa_agent):
        """Test answer rating functionality"""
        # Rate an answer
        result = await qa_agent.rate_answer(
            question_id="test_id",
            rating=4,
            feedback="Good answer but could be more detailed",
            user_id="user_123"
        )
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_similarity_threshold_filtering(self, qa_agent):
        """Test that results below similarity threshold are filtered out"""
        # Set low similarity threshold
        qa_agent.similarity_threshold = 0.8
        
        # Mock search results with varying similarity scores
        search_results = {
            "documents": [["High similarity content", "Low similarity content"]],
            "metadatas": [[
                {"document_id": "doc_001", "page_number": 1},
                {"document_id": "doc_002", "page_number": 2}
            ]],
            "distances": [[0.1, 0.5]]  # 0.9 and 0.5 similarity scores
        }
        
        qa_agent.chromadb_client.query_with_metadata_filters.return_value = search_results
        
        # Get search tool and execute
        search_tool = qa_agent._create_vector_search_tool()
        results = await search_tool("test query")
        
        # Should only return high similarity result
        assert len(results) == 1
        assert results[0]["content"] == "High similarity content"
        assert results[0]["similarity_score"] == 0.9
    
    @pytest.mark.asyncio
    async def test_max_results_limit(self, qa_agent):
        """Test that results are limited by max_results setting"""
        # Set low max results
        qa_agent.max_results = 2
        
        # Mock search results with more items than limit
        search_results = {
            "documents": [["Content 1", "Content 2", "Content 3", "Content 4"]],
            "metadatas": [[
                {"document_id": "doc_001"},
                {"document_id": "doc_002"}, 
                {"document_id": "doc_003"},
                {"document_id": "doc_004"}
            ]],
            "distances": [[0.1, 0.2, 0.3, 0.4]]
        }
        
        qa_agent.chromadb_client.query_with_metadata_filters.return_value = search_results
        
        # Get search tool and execute
        search_tool = qa_agent._create_vector_search_tool()
        results = await search_tool("test query", max_results=5)  # Request more than agent limit
        
        # Should be limited by agent's max_results setting
        assert len(results) == 2
    
    @pytest.mark.asyncio
    async def test_follow_ups_disabled(self, qa_agent):
        """Test follow-up suggestions when disabled"""
        # Disable follow-ups
        qa_agent.enable_follow_ups = False
        
        # Get follow-up tool
        follow_up_tool = qa_agent._create_follow_up_tool()
        
        # Should return empty list when disabled
        follow_ups = await follow_up_tool(
            question="Test question",
            answer="Test answer", 
            document_context=[]
        )
        
        assert follow_ups == []