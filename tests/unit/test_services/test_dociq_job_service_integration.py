"""
Integration tests for DocIQ™ Job Service

Tests the complete job management workflow including:
- Job creation and scheduling
- Status tracking and updates
- Database integration
- Error handling and recovery
- Performance monitoring
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime, timedelta
from typing import Dict, Any, List
import uuid

from app.services.dociq_job_service import DocIQJobService
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel
from app.models.pydantic.financial_models import DocumentMetadata, FilingType
from app.db.mongodb import MongoDBClient
from app.agents.dociq_orchestrator import DocIQOrchestrator


class TestDocIQJobServiceIntegration:
    """Integration test suite for DocIQ Job Service"""
    
    @pytest.fixture
    def mock_mongodb_client(self):
        """Mock MongoDB client"""
        client = Mock(spec=MongoDBClient)
        client.insert_document = AsyncMock()
        client.update_document = AsyncMock()
        client.find_document = AsyncMock()
        client.find_documents = AsyncMock()
        client.delete_document = AsyncMock()
        return client
    
    @pytest.fixture
    def mock_orchestrator(self):
        """Mock DocIQ orchestrator"""
        orchestrator = Mock(spec=DocIQOrchestrator)
        orchestrator.execute = AsyncMock()
        orchestrator.get_job_status = Mock()
        orchestrator.can_accept_new_job = Mock(return_value=True)
        return orchestrator
    
    @pytest.fixture
    def settings(self):
        """Test settings"""
        return DocIQSettingsModel(
            processing=DocIQSettingsModel().processing.model_copy(update={
                "max_concurrent_jobs": 5,
                "extraction_timeout": 300
            })
        )
    
    @pytest.fixture
    def job_service(self, mock_mongodb_client, mock_orchestrator, settings):
        """Create job service instance"""
        return DocIQJobService(
            mongodb_client=mock_mongodb_client,
            orchestrator=mock_orchestrator,
            settings=settings
        )
    
    @pytest.fixture
    def sample_job_request(self):
        """Sample job creation request"""
        return {
            "document_path": "/uploads/annual_report_2023.pdf",
            "document_type": "10-K",
            "processing_options": {
                "extract_financial_statements": True,
                "generate_embeddings": True,
                "enable_change_detection": False,
                "validate_extraction": True
            },
            "user_id": "user_123",
            "priority": "normal",
            "metadata": {
                "company_name": "Test Company Inc.",
                "filing_year": 2023
            }
        }
    
    @pytest.mark.asyncio
    async def test_create_job_success(self, job_service, sample_job_request):
        """Test successful job creation"""
        # Mock database insert
        job_service.mongodb_client.insert_document.return_value = "job_id_123"
        
        # Create job
        job_id = await job_service.create_job(sample_job_request)
        
        assert job_id is not None
        assert isinstance(job_id, str)
        
        # Verify database insert was called
        job_service.mongodb_client.insert_document.assert_called_once()
        call_args = job_service.mongodb_client.insert_document.call_args
        assert call_args[1]["collection"] == "dociq_jobs"
        
        # Verify job document structure
        job_doc = call_args[1]["document"]
        assert job_doc["document_path"] == sample_job_request["document_path"]
        assert job_doc["status"] == "pending"
        assert job_doc["user_id"] == "user_123"
        assert job_doc["priority"] == "normal"
        assert "created_at" in job_doc
        assert "updated_at" in job_doc
    
    @pytest.mark.asyncio
    async def test_create_job_validation_error(self, job_service):
        """Test job creation with validation errors"""
        # Invalid job request (missing required fields)
        invalid_request = {
            "document_type": "10-K"
            # Missing document_path
        }
        
        # Should raise validation error
        with pytest.raises(ValueError, match="document_path is required"):
            await job_service.create_job(invalid_request)
    
    @pytest.mark.asyncio
    async def test_create_job_capacity_limit(self, job_service, sample_job_request):
        """Test job creation when at capacity limit"""
        # Mock orchestrator at capacity
        job_service.orchestrator.can_accept_new_job.return_value = False
        
        # Should raise capacity error
        with pytest.raises(Exception, match="Maximum concurrent jobs reached"):
            await job_service.create_job(sample_job_request)
    
    @pytest.mark.asyncio
    async def test_start_job_success(self, job_service):
        """Test successful job start"""
        job_id = "job_123"
        
        # Mock database operations
        job_service.mongodb_client.find_document.return_value = {
            "_id": job_id,
            "status": "pending",
            "document_path": "/path/to/doc.pdf",
            "processing_options": {"extract_financial_statements": True}
        }
        job_service.mongodb_client.update_document.return_value = True
        
        # Mock orchestrator execution
        mock_result = Mock()
        mock_result.status = "completed"
        mock_result.processing_time_seconds = 125.5
        job_service.orchestrator.execute.return_value = mock_result
        
        # Start job
        result = await job_service.start_job(job_id)
        
        assert result["success"] is True
        assert result["job_id"] == job_id
        
        # Verify job status was updated to running
        update_calls = job_service.mongodb_client.update_document.call_args_list
        assert len(update_calls) >= 1
        
        # Verify orchestrator was called
        job_service.orchestrator.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_start_job_not_found(self, job_service):
        """Test starting non-existent job"""
        job_id = "nonexistent_job"
        
        # Mock database to return None
        job_service.mongodb_client.find_document.return_value = None
        
        # Should raise not found error
        with pytest.raises(ValueError, match="Job not found"):
            await job_service.start_job(job_id)
    
    @pytest.mark.asyncio
    async def test_start_job_invalid_status(self, job_service):
        """Test starting job with invalid status"""
        job_id = "job_123"
        
        # Mock job with invalid status
        job_service.mongodb_client.find_document.return_value = {
            "_id": job_id,
            "status": "completed"  # Already completed
        }
        
        # Should raise status error
        with pytest.raises(ValueError, match="Job cannot be started"):
            await job_service.start_job(job_id)
    
    @pytest.mark.asyncio
    async def test_get_job_status_success(self, job_service):
        """Test successful job status retrieval"""
        job_id = "job_123"
        
        # Mock database response
        job_service.mongodb_client.find_document.return_value = {
            "_id": job_id,
            "status": "running",
            "progress": 45,
            "created_at": datetime.utcnow(),
            "started_at": datetime.utcnow(),
            "processing_stats": {
                "steps_completed": 2,
                "total_steps": 4
            }
        }
        
        # Mock orchestrator status
        job_service.orchestrator.get_job_status.return_value = {
            "status": "running",
            "progress": 45,
            "current_step": "financial_extraction"
        }
        
        # Get job status
        status = await job_service.get_job_status(job_id)
        
        assert status["job_id"] == job_id
        assert status["status"] == "running"
        assert status["progress"] == 45
        assert status["current_step"] == "financial_extraction"
        assert "created_at" in status
        assert "processing_stats" in status
    
    @pytest.mark.asyncio
    async def test_update_job_progress(self, job_service):
        """Test job progress updates"""
        job_id = "job_123"
        progress_data = {
            "progress": 75,
            "current_step": "validation",
            "steps_completed": 3,
            "estimated_completion": datetime.utcnow() + timedelta(minutes=5)
        }
        
        # Mock database update
        job_service.mongodb_client.update_document.return_value = True
        
        # Update progress
        result = await job_service.update_job_progress(job_id, progress_data)
        
        assert result is True
        
        # Verify database update
        job_service.mongodb_client.update_document.assert_called_once()
        call_args = job_service.mongodb_client.update_document.call_args
        assert call_args[1]["collection"] == "dociq_jobs"
        assert call_args[1]["filter"] == {"_id": job_id}
        
        update_doc = call_args[1]["update"]["$set"]
        assert update_doc["progress"] == 75
        assert update_doc["current_step"] == "validation"
        assert "updated_at" in update_doc
    
    @pytest.mark.asyncio
    async def test_complete_job_success(self, job_service):
        """Test successful job completion"""
        job_id = "job_123"
        completion_data = {
            "status": "completed",
            "results": {
                "extraction_confidence": 0.92,
                "statements_extracted": ["balance_sheet", "income_statement"],
                "validation_passed": True
            },
            "processing_time_seconds": 145.8,
            "performance_metrics": {
                "memory_usage_mb": 256,
                "cpu_usage_percent": 45
            }
        }
        
        # Mock database update
        job_service.mongodb_client.update_document.return_value = True
        
        # Complete job
        result = await job_service.complete_job(job_id, completion_data)
        
        assert result is True
        
        # Verify database update
        job_service.mongodb_client.update_document.assert_called_once()
        call_args = job_service.mongodb_client.update_document.call_args
        
        update_doc = call_args[1]["update"]["$set"]
        assert update_doc["status"] == "completed"
        assert update_doc["results"] == completion_data["results"]
        assert update_doc["processing_time_seconds"] == 145.8
        assert "completed_at" in update_doc
    
    @pytest.mark.asyncio
    async def test_fail_job(self, job_service):
        """Test job failure handling"""
        job_id = "job_123"
        error_data = {
            "error_type": "ValidationError",
            "error_message": "Balance sheet validation failed",
            "error_details": {
                "validation_errors": ["Assets != Liabilities + Equity"],
                "confidence_score": 0.45
            },
            "retry_count": 2
        }
        
        # Mock database update
        job_service.mongodb_client.update_document.return_value = True
        
        # Fail job
        result = await job_service.fail_job(job_id, error_data)
        
        assert result is True
        
        # Verify database update
        call_args = job_service.mongodb_client.update_document.call_args
        update_doc = call_args[1]["update"]["$set"]
        assert update_doc["status"] == "failed"
        assert update_doc["error_type"] == "ValidationError"
        assert update_doc["error_message"] == "Balance sheet validation failed"
        assert update_doc["retry_count"] == 2
        assert "failed_at" in update_doc
    
    @pytest.mark.asyncio
    async def test_cancel_job(self, job_service):
        """Test job cancellation"""
        job_id = "job_123"
        
        # Mock database operations
        job_service.mongodb_client.find_document.return_value = {
            "_id": job_id,
            "status": "running"
        }
        job_service.mongodb_client.update_document.return_value = True
        
        # Cancel job
        result = await job_service.cancel_job(job_id, "user_123")
        
        assert result is True
        
        # Verify status update
        call_args = job_service.mongodb_client.update_document.call_args
        update_doc = call_args[1]["update"]["$set"]
        assert update_doc["status"] == "cancelled"
        assert update_doc["cancelled_by"] == "user_123"
        assert "cancelled_at" in update_doc
    
    @pytest.mark.asyncio
    async def test_list_jobs_with_filters(self, job_service):
        """Test job listing with various filters"""
        # Mock database response
        job_service.mongodb_client.find_documents.return_value = [
            {
                "_id": "job_001",
                "status": "completed",
                "user_id": "user_123",
                "created_at": datetime.utcnow(),
                "document_type": "10-K"
            },
            {
                "_id": "job_002", 
                "status": "running",
                "user_id": "user_123",
                "created_at": datetime.utcnow(),
                "document_type": "10-Q"
            }
        ]
        
        # Test with user filter
        jobs = await job_service.list_jobs(
            user_id="user_123",
            status="completed",
            limit=10,
            offset=0
        )
        
        assert len(jobs) == 2
        assert jobs[0]["job_id"] == "job_001"
        assert jobs[0]["status"] == "completed"
        
        # Verify database query
        job_service.mongodb_client.find_documents.assert_called_once()
        call_args = job_service.mongodb_client.find_documents.call_args
        assert call_args[1]["collection"] == "dociq_jobs"
        
        # Verify filter construction
        filters = call_args[1]["filter"]
        assert filters["user_id"] == "user_123"
        assert filters["status"] == "completed"
    
    @pytest.mark.asyncio
    async def test_get_job_statistics(self, job_service):
        """Test job statistics retrieval"""
        # Mock aggregation results
        job_service.mongodb_client.aggregate = AsyncMock(return_value=[
            {
                "_id": "completed",
                "count": 25,
                "avg_processing_time": 120.5
            },
            {
                "_id": "failed",
                "count": 3,
                "avg_processing_time": 85.2
            },
            {
                "_id": "running",
                "count": 2,
                "avg_processing_time": None
            }
        ])
        
        # Get statistics
        stats = await job_service.get_job_statistics(
            user_id="user_123",
            date_range={"start": datetime.utcnow() - timedelta(days=30)}
        )
        
        assert stats["total_jobs"] == 30
        assert stats["completed_jobs"] == 25
        assert stats["failed_jobs"] == 3
        assert stats["running_jobs"] == 2
        assert stats["success_rate"] == 25/28  # (completed / (completed + failed))
        assert stats["avg_processing_time"] == 120.5
        
        # Verify aggregation was called
        job_service.mongodb_client.aggregate.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_retry_failed_job(self, job_service):
        """Test retrying a failed job"""
        job_id = "job_123"
        
        # Mock failed job
        job_service.mongodb_client.find_document.return_value = {
            "_id": job_id,
            "status": "failed",
            "retry_count": 1,
            "document_path": "/path/to/doc.pdf",
            "processing_options": {"extract_financial_statements": True}
        }
        job_service.mongodb_client.update_document.return_value = True
        
        # Mock orchestrator execution
        mock_result = Mock()
        mock_result.status = "completed"
        job_service.orchestrator.execute.return_value = mock_result
        
        # Retry job
        result = await job_service.retry_job(job_id)
        
        assert result["success"] is True
        assert result["job_id"] == job_id
        
        # Verify retry count was incremented
        update_calls = job_service.mongodb_client.update_document.call_args_list
        retry_update = next(call for call in update_calls 
                          if "$inc" in call[1]["update"])
        assert retry_update[1]["update"]["$inc"]["retry_count"] == 1
    
    @pytest.mark.asyncio
    async def test_cleanup_old_jobs(self, job_service):
        """Test cleanup of old completed jobs"""
        # Mock old jobs
        old_jobs = [
            {"_id": "old_job_1", "status": "completed"},
            {"_id": "old_job_2", "status": "failed"},
            {"_id": "old_job_3", "status": "cancelled"}
        ]
        
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        
        job_service.mongodb_client.find_documents.return_value = old_jobs
        job_service.mongodb_client.delete_document.return_value = True
        
        # Cleanup old jobs
        result = await job_service.cleanup_old_jobs(cutoff_date)
        
        assert result["cleaned_up"] == 3
        assert result["success"] is True
        
        # Verify deletion calls
        assert job_service.mongodb_client.delete_document.call_count == 3
    
    @pytest.mark.asyncio
    async def test_job_queue_management(self, job_service):
        """Test job queue management and prioritization"""
        # Mock pending jobs with different priorities
        pending_jobs = [
            {"_id": "job_1", "priority": "low", "created_at": datetime.utcnow()},
            {"_id": "job_2", "priority": "high", "created_at": datetime.utcnow()},
            {"_id": "job_3", "priority": "normal", "created_at": datetime.utcnow()}
        ]
        
        job_service.mongodb_client.find_documents.return_value = pending_jobs
        
        # Get next jobs to process
        next_jobs = await job_service.get_next_jobs_to_process(limit=2)
        
        assert len(next_jobs) == 2
        # High priority should come first
        assert next_jobs[0]["job_id"] == "job_2"
        assert next_jobs[0]["priority"] == "high"
        
        # Verify query included proper sorting
        call_args = job_service.mongodb_client.find_documents.call_args
        assert "sort" in call_args[1]
    
    @pytest.mark.asyncio
    async def test_concurrent_job_processing(self, job_service):
        """Test concurrent processing of multiple jobs"""
        # Create multiple jobs
        job_requests = [
            {**job_service.sample_job_request, "document_path": f"/path/doc_{i}.pdf"}
            for i in range(3)
        ]
        
        # Mock database operations
        job_service.mongodb_client.insert_document.side_effect = [
            f"job_{i}" for i in range(3)
        ]
        job_service.mongodb_client.find_document.side_effect = [
            {
                "_id": f"job_{i}",
                "status": "pending",
                "document_path": f"/path/doc_{i}.pdf",
                "processing_options": {"extract_financial_statements": True}
            }
            for i in range(3)
        ]
        job_service.mongodb_client.update_document.return_value = True
        
        # Mock orchestrator
        async def mock_execute(config):
            await asyncio.sleep(0.1)  # Simulate processing time
            result = Mock()
            result.status = "completed"
            return result
        
        job_service.orchestrator.execute.side_effect = mock_execute
        
        # Create and start jobs concurrently
        job_ids = await asyncio.gather(*[
            job_service.create_job(req) for req in job_requests
        ])
        
        start_results = await asyncio.gather(*[
            job_service.start_job(job_id) for job_id in job_ids
        ])
        
        # Verify all jobs were processed
        assert len(job_ids) == 3
        assert all(result["success"] for result in start_results)
        assert job_service.orchestrator.execute.call_count == 3
    
    @pytest.mark.asyncio
    async def test_job_dependency_management(self, job_service):
        """Test job dependency management"""
        # Create parent job
        parent_request = {
            **job_service.sample_job_request,
            "job_type": "document_extraction"
        }
        parent_job_id = await job_service.create_job(parent_request)
        
        # Create dependent job
        dependent_request = {
            **job_service.sample_job_request,
            "job_type": "change_detection",
            "dependencies": [parent_job_id]
        }
        
        # Mock parent job as completed
        job_service.mongodb_client.find_document.side_effect = [
            {"_id": parent_job_id, "status": "completed"},  # Parent job
            {"_id": "dependent_job", "status": "pending", "dependencies": [parent_job_id]}  # Dependent job
        ]
        
        # Check if dependent job can start
        can_start = await job_service.can_start_job("dependent_job")
        
        assert can_start is True
        
        # Test with incomplete parent
        job_service.mongodb_client.find_document.side_effect = [
            {"_id": parent_job_id, "status": "running"},  # Parent still running
            {"_id": "dependent_job", "status": "pending", "dependencies": [parent_job_id]}
        ]
        
        can_start = await job_service.can_start_job("dependent_job")
        assert can_start is False
    
    @pytest.mark.asyncio
    async def test_job_resource_tracking(self, job_service):
        """Test job resource usage tracking"""
        job_id = "job_123"
        
        # Mock resource usage data
        resource_data = {
            "memory_usage_mb": 512,
            "cpu_usage_percent": 75,
            "disk_usage_mb": 1024,
            "processing_time_seconds": 180,
            "network_io_mb": 50
        }
        
        # Update job resources
        await job_service.update_job_resources(job_id, resource_data)
        
        # Verify database update
        call_args = job_service.mongodb_client.update_document.call_args
        update_doc = call_args[1]["update"]["$set"]
        assert update_doc["resource_usage"] == resource_data
        assert "updated_at" in update_doc
    
    def test_validate_job_request(self, job_service):
        """Test job request validation"""
        # Valid request
        valid_request = {
            "document_path": "/path/to/doc.pdf",
            "document_type": "10-K",
            "processing_options": {"extract_financial_statements": True},
            "user_id": "user_123"
        }
        
        # Should not raise exception
        job_service._validate_job_request(valid_request)
        
        # Invalid request - missing document_path
        invalid_request = {
            "document_type": "10-K",
            "user_id": "user_123"
        }
        
        with pytest.raises(ValueError, match="document_path is required"):
            job_service._validate_job_request(invalid_request)
        
        # Invalid request - invalid document_type
        invalid_request = {
            "document_path": "/path/to/doc.pdf",
            "document_type": "INVALID",
            "user_id": "user_123"
        }
        
        with pytest.raises(ValueError, match="Invalid document_type"):
            job_service._validate_job_request(invalid_request)


if __name__ == "__main__":
    pytest.main([__file__])