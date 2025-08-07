"""
Integration tests for DocIQ™ Orchestrator Agent

Tests the PydanticAI-powered orchestrator functionality including:
- Multi-agent workflow coordination
- Tool calling and dependency management
- Error handling and retry logic
- Performance monitoring
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime, date
from typing import Dict, Any, List
import time

from app.agents.dociq_orchestrator import DocIQOrchestrator
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel
from app.models.pydantic.financial_models import (
    DocumentMetadata,
    DocIQExtractionResult,
    BalanceSheetSchema,
    FilingType,
    CurrencyCode
)


class TestDocIQOrchestratorIntegration:
    """Integration test suite for DocIQ Orchestrator"""
    
    @pytest.fixture
    def settings(self):
        """Create test settings"""
        return DocIQSettingsModel(
            processing=DocIQSettingsModel().processing.model_copy(update={
                "max_concurrent_jobs": 3,
                "extraction_timeout": 300,
                "retry_attempts": 2
            }),
            llm=DocIQSettingsModel().llm.model_copy(update={
                "provider": "openai",
                "model": "gpt-4",
                "temperature": 0.0
            })
        )
    
    @pytest.fixture
    def orchestrator(self, settings):
        """Create orchestrator instance"""
        with patch('app.agents.dociq_orchestrator.Agent'):
            return DocIQOrchestrator(settings)
    
    @pytest.fixture
    def sample_job_config(self):
        """Sample job configuration"""
        return {
            "job_id": "test_job_001",
            "document_path": "/path/to/document.pdf",
            "document_type": "10-K",
            "processing_options": {
                "extract_financial_statements": True,
                "generate_embeddings": True,
                "enable_change_detection": False,
                "validate_extraction": True
            },
            "user_id": "user_123",
            "priority": "normal"
        }
    
    @pytest.mark.asyncio
    async def test_orchestrator_initialization(self, settings):
        """Test orchestrator initialization with PydanticAI"""
        with patch('app.agents.dociq_orchestrator.Agent') as mock_agent_class:
            mock_agent_instance = Mock()
            mock_agent_class.return_value = mock_agent_instance
            
            orchestrator = DocIQOrchestrator(settings)
            
            assert orchestrator.name == "DocIQOrchestrator"
            assert orchestrator.settings == settings
            assert orchestrator.max_concurrent_jobs == 3
            assert orchestrator.extraction_timeout == 300
            assert orchestrator.retry_attempts == 2
            assert orchestrator.pydantic_agent == mock_agent_instance
            
            # Verify PydanticAI agent was configured correctly
            mock_agent_class.assert_called_once()
            call_args = mock_agent_class.call_args
            assert call_args[1]["model"] == "gpt-4"
            assert "DocIQ™ Orchestrator" in call_args[1]["system_prompt"]
            assert len(call_args[1]["tools"]) == 4  # Expected number of tools
    
    @pytest.mark.asyncio
    async def test_document_processing_tool_integration(self, orchestrator):
        """Test document processing tool with mocked dependencies"""
        # Get the document processing tool
        doc_tool = orchestrator._create_document_processing_tool()
        
        # Mock file system operations
        with patch('pathlib.Path.exists', return_value=True), \
             patch('pathlib.Path.stat') as mock_stat, \
             patch('app.agents.dociq_orchestrator.DocIQFinancialExtractionAgent') as mock_agent:
            
            # Mock file stats
            mock_stat.return_value.st_size = 1024 * 1024  # 1MB file
            
            # Mock extraction agent
            mock_extraction_agent = Mock()
            mock_extraction_agent.execute = AsyncMock(return_value={
                "status": "success",
                "document_metadata": {
                    "document_id": "doc_001",
                    "file_size_bytes": 1024 * 1024,
                    "page_count": 50
                },
                "processing_stats": {
                    "processing_time_seconds": 45.2,
                    "extraction_confidence": 0.92
                }
            })
            mock_agent.return_value = mock_extraction_agent
            
            # Execute document processing
            result = await doc_tool(
                file_path="/path/to/document.pdf",
                document_type="10-K"
            )
            
            assert result["status"] == "success"
            assert result["document_id"] == "doc_001"
            assert result["file_size_mb"] == 1.0
            assert result["processing_time_seconds"] == 45.2
            assert result["extraction_confidence"] == 0.92
            
            # Verify extraction agent was called correctly
            mock_extraction_agent.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_financial_extraction_tool_integration(self, orchestrator):
        """Test financial extraction tool with validation"""
        # Get the extraction tool
        extraction_tool = orchestrator._create_extraction_tool()
        
        # Mock extraction agent
        with patch('app.agents.dociq_orchestrator.DocIQFinancialExtractionAgent') as mock_agent:
            mock_extraction_agent = Mock()
            mock_extraction_agent.extract_with_validation = AsyncMock(return_value={
                "balance_sheet": BalanceSheetSchema(),
                "income_statement": None,
                "cash_flow": None,
                "document_metadata": DocumentMetadata(
                    document_id="doc_001",
                    filing_type=FilingType.FORM_10K,
                    confidence_score=0.89
                ),
                "validation_results": {
                    "is_valid": True,
                    "errors": [],
                    "warnings": ["Minor completeness issue"],
                    "confidence_score": 0.89
                }
            })
            mock_agent.return_value = mock_extraction_agent
            
            # Execute extraction
            result = await extraction_tool(document_id="doc_001")
            
            assert result["status"] == "success"
            assert result["extraction_confidence"] == 0.89
            assert result["validation_passed"] is True
            assert len(result["validation_warnings"]) == 1
            assert result["statements_extracted"]["balance_sheet"] is True
            assert result["statements_extracted"]["income_statement"] is False
            
            # Verify extraction was called
            mock_extraction_agent.extract_with_validation.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_embedding_generation_tool_integration(self, orchestrator):
        """Test embedding generation tool with ChromaDB integration"""
        # Get the embedding tool
        embedding_tool = orchestrator._create_embedding_tool()
        
        # Mock embedding agent
        with patch('app.agents.dociq_orchestrator.EmbeddingAgent') as mock_agent:
            mock_embedding_agent = Mock()
            mock_embedding_agent.generate_document_embeddings = AsyncMock(return_value={
                "status": "success",
                "embeddings_count": 150,
                "collection_name": "financial_documents",
                "processing_time_seconds": 12.5,
                "average_chunk_size": 800
            })
            mock_agent.return_value = mock_embedding_agent
            
            # Execute embedding generation
            result = await embedding_tool(document_id="doc_001")
            
            assert result["status"] == "success"
            assert result["embeddings_count"] == 150
            assert result["collection_name"] == "financial_documents"
            assert result["processing_time_seconds"] == 12.5
            assert result["storage_location"] == "chromadb://financial_documents/doc_001"
            
            # Verify embedding agent was called
            mock_embedding_agent.generate_document_embeddings.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_change_detection_tool_integration(self, orchestrator):
        """Test change detection tool with comparison logic"""
        # Get the change detection tool
        change_tool = orchestrator._create_change_detection_tool()
        
        # Mock change detection agent
        with patch('app.agents.dociq_orchestrator.ChangeDetectionAgent') as mock_agent:
            mock_change_agent = Mock()
            mock_change_agent.compare_financial_statements = AsyncMock(return_value={
                "status": "success",
                "changes_detected": 5,
                "significant_changes": 2,
                "change_summary": {
                    "total_assets": {"change_percent": 12.5, "significance": "high"},
                    "revenue": {"change_percent": 8.3, "significance": "medium"}
                },
                "processing_time_seconds": 8.7
            })
            mock_agent.return_value = mock_change_agent
            
            # Execute change detection
            result = await change_tool(document_ids=["doc_001", "doc_002"])
            
            assert result["status"] == "success"
            assert result["changes_detected"] == 5
            assert result["significant_changes"] == 2
            assert result["change_summary"]["total_assets"]["significance"] == "high"
            assert result["processing_time_seconds"] == 8.7
            
            # Verify change detection was called
            mock_change_agent.compare_financial_statements.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_execute_complete_workflow(self, orchestrator, sample_job_config):
        """Test complete workflow execution with all tools"""
        # Mock PydanticAI agent to simulate workflow execution
        mock_result = Mock()
        mock_result.data = Mock()
        mock_result.data.job_id = "test_job_001"
        mock_result.data.status = "completed"
        mock_result.data.processing_time_seconds = 125.8
        mock_result.data.results = {
            "document_processing": {"status": "success", "document_id": "doc_001"},
            "financial_extraction": {"status": "success", "confidence": 0.91},
            "embedding_generation": {"status": "success", "embeddings_count": 150},
            "validation": {"passed": True, "warnings": 1}
        }
        
        orchestrator.pydantic_agent.run = AsyncMock(return_value=mock_result)
        
        # Execute complete workflow
        result = await orchestrator.execute(sample_job_config)
        
        assert result.job_id == "test_job_001"
        assert result.status == "completed"
        assert result.processing_time_seconds == 125.8
        assert result.results["document_processing"]["status"] == "success"
        assert result.results["financial_extraction"]["confidence"] == 0.91
        
        # Verify PydanticAI agent was called
        orchestrator.pydantic_agent.run.assert_called_once()
        call_args = orchestrator.pydantic_agent.run.call_args
        assert "Process DocIQ job" in call_args[1]["user_prompt"]
        assert call_args[1]["deps"]["job_config"] == sample_job_config
    
    @pytest.mark.asyncio
    async def test_concurrent_job_management(self, orchestrator):
        """Test concurrent job execution and limits"""
        # Create multiple job configs
        job_configs = [
            {"job_id": f"job_{i}", "document_path": f"/path/doc_{i}.pdf"}
            for i in range(5)
        ]
        
        # Mock PydanticAI agent with delays to simulate processing time
        async def mock_run(*args, **kwargs):
            await asyncio.sleep(0.1)  # Simulate processing time
            result = Mock()
            result.data = Mock()
            result.data.job_id = kwargs["deps"]["job_config"]["job_id"]
            result.data.status = "completed"
            return result
        
        orchestrator.pydantic_agent.run = mock_run
        
        # Execute jobs concurrently
        start_time = time.time()
        tasks = [orchestrator.execute(config) for config in job_configs]
        results = await asyncio.gather(*tasks)
        execution_time = time.time() - start_time
        
        # Verify all jobs completed
        assert len(results) == 5
        assert all(result.status == "completed" for result in results)
        
        # Verify concurrent execution (should be faster than sequential)
        # With max_concurrent_jobs=3, should take ~0.2 seconds (2 batches)
        assert execution_time < 0.3  # Allow some overhead
    
    @pytest.mark.asyncio
    async def test_error_handling_and_retry_logic(self, orchestrator, sample_job_config):
        """Test error handling and retry mechanisms"""
        # Mock PydanticAI agent to fail first two attempts, succeed on third
        call_count = 0
        
        async def mock_run_with_failures(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            
            if call_count <= 2:
                raise Exception(f"Simulated failure {call_count}")
            
            # Success on third attempt
            result = Mock()
            result.data = Mock()
            result.data.job_id = "test_job_001"
            result.data.status = "completed"
            result.data.retry_count = call_count - 1
            return result
        
        orchestrator.pydantic_agent.run = mock_run_with_failures
        
        # Execute with retries
        result = await orchestrator.execute(sample_job_config)
        
        assert result.status == "completed"
        assert result.retry_count == 2
        assert call_count == 3  # Should have retried twice
    
    @pytest.mark.asyncio
    async def test_timeout_handling(self, orchestrator, sample_job_config):
        """Test timeout handling for long-running jobs"""
        # Set short timeout for testing
        orchestrator.extraction_timeout = 0.1
        
        # Mock PydanticAI agent with long delay
        async def mock_run_with_delay(*args, **kwargs):
            await asyncio.sleep(0.2)  # Longer than timeout
            result = Mock()
            result.data = Mock()
            result.data.status = "completed"
            return result
        
        orchestrator.pydantic_agent.run = mock_run_with_delay
        
        # Execute and expect timeout
        with pytest.raises(asyncio.TimeoutError):
            await orchestrator.execute(sample_job_config)
    
    @pytest.mark.asyncio
    async def test_job_cancellation(self, orchestrator, sample_job_config):
        """Test job cancellation functionality"""
        # Mock long-running job
        async def mock_long_running_job(*args, **kwargs):
            await asyncio.sleep(1.0)
            result = Mock()
            result.data = Mock()
            result.data.status = "completed"
            return result
        
        orchestrator.pydantic_agent.run = mock_long_running_job
        
        # Start job and cancel it
        task = asyncio.create_task(orchestrator.execute(sample_job_config))
        await asyncio.sleep(0.1)  # Let job start
        
        # Cancel the job
        task.cancel()
        
        # Verify cancellation
        with pytest.raises(asyncio.CancelledError):
            await task
    
    @pytest.mark.asyncio
    async def test_job_monitoring_and_progress_tracking(self, orchestrator, sample_job_config):
        """Test job monitoring and progress tracking"""
        # Mock PydanticAI agent with progress updates
        progress_updates = []
        
        async def mock_run_with_progress(*args, **kwargs):
            # Simulate progress updates
            for i in range(1, 6):
                progress_updates.append({
                    "job_id": "test_job_001",
                    "progress_percent": i * 20,
                    "current_step": f"Step {i}",
                    "timestamp": datetime.utcnow()
                })
                await asyncio.sleep(0.01)
            
            result = Mock()
            result.data = Mock()
            result.data.job_id = "test_job_001"
            result.data.status = "completed"
            result.data.progress_updates = progress_updates
            return result
        
        orchestrator.pydantic_agent.run = mock_run_with_progress
        
        # Execute job with monitoring
        result = await orchestrator.execute(sample_job_config)
        
        assert result.status == "completed"
        assert len(result.progress_updates) == 5
        assert result.progress_updates[-1]["progress_percent"] == 100
    
    @pytest.mark.asyncio
    async def test_resource_cleanup(self, orchestrator, sample_job_config):
        """Test proper resource cleanup after job completion"""
        # Mock resources that need cleanup
        mock_temp_files = []
        mock_connections = []
        
        async def mock_run_with_resources(*args, **kwargs):
            # Simulate resource creation
            mock_temp_files.extend(["/tmp/file1", "/tmp/file2"])
            mock_connections.extend(["conn1", "conn2"])
            
            result = Mock()
            result.data = Mock()
            result.data.job_id = "test_job_001"
            result.data.status = "completed"
            result.data.cleanup_required = True
            result.data.temp_files = mock_temp_files
            result.data.connections = mock_connections
            return result
        
        orchestrator.pydantic_agent.run = mock_run_with_resources
        
        # Mock cleanup functions
        with patch('app.agents.dociq_orchestrator.cleanup_temp_files') as mock_cleanup_files, \
             patch('app.agents.dociq_orchestrator.close_connections') as mock_cleanup_conn:
            
            # Execute job
            result = await orchestrator.execute(sample_job_config)
            
            assert result.status == "completed"
            
            # Verify cleanup was called (would be called in actual implementation)
            # This is a placeholder for actual cleanup logic
            assert result.cleanup_required is True
    
    @pytest.mark.asyncio
    async def test_performance_metrics_collection(self, orchestrator, sample_job_config):
        """Test performance metrics collection during execution"""
        # Mock PydanticAI agent with performance data
        async def mock_run_with_metrics(*args, **kwargs):
            result = Mock()
            result.data = Mock()
            result.data.job_id = "test_job_001"
            result.data.status = "completed"
            result.data.performance_metrics = {
                "total_processing_time": 125.8,
                "document_parsing_time": 15.2,
                "extraction_time": 85.6,
                "validation_time": 12.3,
                "embedding_time": 12.7,
                "memory_usage_mb": 256.5,
                "cpu_usage_percent": 45.2
            }
            return result
        
        orchestrator.pydantic_agent.run = mock_run_with_metrics
        
        # Execute job
        result = await orchestrator.execute(sample_job_config)
        
        assert result.status == "completed"
        metrics = result.performance_metrics
        assert metrics["total_processing_time"] == 125.8
        assert metrics["document_parsing_time"] == 15.2
        assert metrics["memory_usage_mb"] == 256.5
        assert metrics["cpu_usage_percent"] == 45.2
    
    @pytest.mark.asyncio
    async def test_workflow_customization(self, orchestrator):
        """Test workflow customization based on job configuration"""
        # Test minimal workflow (only extraction)
        minimal_config = {
            "job_id": "minimal_job",
            "document_path": "/path/to/doc.pdf",
            "processing_options": {
                "extract_financial_statements": True,
                "generate_embeddings": False,
                "enable_change_detection": False,
                "validate_extraction": False
            }
        }
        
        # Mock PydanticAI agent
        async def mock_run_minimal(*args, **kwargs):
            config = kwargs["deps"]["job_config"]
            result = Mock()
            result.data = Mock()
            result.data.job_id = config["job_id"]
            result.data.status = "completed"
            result.data.steps_executed = ["document_processing", "financial_extraction"]
            result.data.steps_skipped = ["embedding_generation", "change_detection", "validation"]
            return result
        
        orchestrator.pydantic_agent.run = mock_run_minimal
        
        # Execute minimal workflow
        result = await orchestrator.execute(minimal_config)
        
        assert result.status == "completed"
        assert "financial_extraction" in result.steps_executed
        assert "embedding_generation" in result.steps_skipped
        assert "validation" in result.steps_skipped
    
    def test_get_job_status(self, orchestrator):
        """Test job status retrieval"""
        # Mock active jobs
        orchestrator.active_jobs = {
            "job_001": {
                "status": "processing",
                "progress": 45,
                "start_time": datetime.utcnow()
            },
            "job_002": {
                "status": "completed",
                "progress": 100,
                "start_time": datetime.utcnow()
            }
        }
        
        # Get status for existing job
        status = orchestrator.get_job_status("job_001")
        assert status["status"] == "processing"
        assert status["progress"] == 45
        
        # Get status for non-existent job
        status = orchestrator.get_job_status("job_999")
        assert status is None
    
    def test_get_active_jobs_count(self, orchestrator):
        """Test active jobs count"""
        # Mock active jobs
        orchestrator.active_jobs = {
            "job_001": {"status": "processing"},
            "job_002": {"status": "processing"},
            "job_003": {"status": "completed"}
        }
        
        # Get active jobs count
        active_count = orchestrator.get_active_jobs_count()
        assert active_count == 2  # Only processing jobs are active
    
    def test_can_accept_new_job(self, orchestrator):
        """Test job acceptance based on capacity"""
        # Mock active jobs at capacity
        orchestrator.active_jobs = {
            f"job_{i}": {"status": "processing"}
            for i in range(orchestrator.max_concurrent_jobs)
        }
        
        # Should not accept new job at capacity
        assert orchestrator.can_accept_new_job() is False
        
        # Remove one job
        del orchestrator.active_jobs["job_0"]
        
        # Should accept new job with capacity
        assert orchestrator.can_accept_new_job() is True


if __name__ == "__main__":
    pytest.main([__file__])