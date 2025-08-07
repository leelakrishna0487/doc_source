"""
Integration Tests for Enhanced API Endpoints

This module provides comprehensive integration tests for all enhanced API endpoints
including crawling with DocIQ integration, DocIQ workflows with multiple document
sources, unified search, and system health monitoring.
"""

import pytest
import asyncio
import uuid
from datetime import datetime
from typing import Dict, Any
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, MagicMock, patch

from app.api.main import app
from app.models.pydantic.integration_models import (
    CrawlJobConfig,
    DocIQIntegrationConfig,
    DocumentSource,
    DocumentSourceType,
    FinancialDocumentType,
    ExtractionSchema
)


class TestEnhancedCrawlAPI:
    """Test enhanced crawling API with DocIQ integration"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def sample_crawl_config(self):
        """Sample crawl job configuration"""
        return {
            "job_name": "test_crawl_job",
            "urls": ["https://example.com/investor-relations"],
            "crawl_depth": 2,
            "crawling_strategy": "best_first",
            "output_format": "json",
            "dociq_integration": {
                "enabled": True,
                "auto_process_financial_docs": True,
                "extraction_schemas": ["balance_sheet", "income_statement"],
                "document_type_filters": ["10-K", "10-Q"],
                "min_confidence_threshold": 0.8
            }
        }
    
    @patch('app.services.crawling_service.EnhancedCrawlingService')
    @patch('app.db.mongodb.get_database')
    def test_create_crawl_job_with_dociq_integration(
        self, 
        mock_get_db, 
        mock_crawling_service,
        client,
        sample_crawl_config
    ):
        """Test creating crawl job with DocIQ integration enabled"""
        
        # Mock database
        mock_db = AsyncMock()
        mock_get_db.return_value = mock_db
        mock_db.crawl_jobs.insert_one = AsyncMock()
        
        # Mock crawling service
        mock_service = AsyncMock()
        mock_crawling_service.return_value = mock_service
        
        # Make request
        response = client.post("/api/crawlmaster/jobs", json=sample_crawl_config)
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert "job_id" in data
        assert data["job_name"] == "test_crawl_job"
        assert data["status"] == "pending"
        assert data["dociq_integration_enabled"] is True
        assert "created_at" in data
    
    @patch('app.services.crawling_service.EnhancedCrawlingService')
    def test_create_crawl_job_without_dociq_integration(
        self, 
        mock_crawling_service,
        client
    ):
        """Test creating crawl job without DocIQ integration"""
        
        config = {
            "job_name": "simple_crawl_job",
            "urls": ["https://example.com"],
            "crawl_depth": 1,
            "crawling_strategy": "breadth_first",
            "output_format": "json"
        }
        
        # Mock service
        mock_service = AsyncMock()
        mock_crawling_service.return_value = mock_service
        
        with patch('app.db.mongodb.get_database') as mock_get_db:
            mock_db = AsyncMock()
            mock_get_db.return_value = mock_db
            mock_db.crawl_jobs.insert_one = AsyncMock()
            
            response = client.post("/api/crawlmaster/jobs", json=config)
            
            assert response.status_code == 200
            data = response.json()
            assert data["dociq_integration_enabled"] is False
    
    @patch('app.services.crawling_service.EnhancedCrawlingService')
    def test_get_crawl_job_status(self, mock_crawling_service, client):
        """Test getting crawl job status"""
        
        job_id = str(uuid.uuid4())
        mock_service = AsyncMock()
        mock_crawling_service.return_value = mock_service
        
        # Mock job status
        mock_job_status = {
            "job_id": job_id,
            "job_name": "test_job",
            "status": "completed",
            "documents_discovered": 10,
            "financial_documents_count": 3,
            "created_at": datetime.utcnow()
        }
        mock_service.get_job_status.return_value = mock_job_status
        
        response = client.get(f"/api/crawlmaster/jobs/{job_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["job_id"] == job_id
        assert data["status"] == "completed"
        assert "last_updated" in data
    
    @patch('app.db.mongodb.get_database')
    def test_list_crawl_jobs(self, mock_get_db, client):
        """Test listing crawl jobs with filtering"""
        
        # Mock database
        mock_db = AsyncMock()
        mock_get_db.return_value = mock_db
        
        mock_jobs = [
            {
                "job_id": str(uuid.uuid4()),
                "job_name": "job1",
                "status": "completed",
                "created_at": datetime.utcnow()
            },
            {
                "job_id": str(uuid.uuid4()),
                "job_name": "job2", 
                "status": "running",
                "created_at": datetime.utcnow()
            }
        ]
        
        mock_cursor = AsyncMock()
        mock_cursor.to_list.return_value = mock_jobs
        mock_db.crawl_jobs.find.return_value.skip.return_value.limit.return_value = mock_cursor
        
        response = client.get("/api/crawlmaster/jobs?status=completed&limit=10")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
    
    def test_create_crawl_job_validation_error(self, client):
        """Test crawl job creation with validation errors"""
        
        # Missing required URLs
        config = {
            "job_name": "invalid_job",
            "urls": [],  # Empty URLs should cause validation error
            "crawl_depth": 1
        }
        
        response = client.post("/api/crawlmaster/jobs", json=config)
        
        assert response.status_code == 400
        assert "At least one URL must be provided" in response.json()["detail"]


class TestEnhancedDocIQWorkflowAPI:
    """Test enhanced DocIQ workflow API with multiple document sources"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def sample_workflow_config(self):
        """Sample workflow configuration"""
        return {
            "workflow_name": "test_workflow",
            "workflow_type": "batch_extraction",
            "document_sources": [
                {
                    "source_type": "crawl_job",
                    "source_id": "test_crawl_job_123",
                    "filters": {
                        "document_types": ["10-K", "10-Q"],
                        "min_confidence_threshold": 0.8
                    }
                },
                {
                    "source_type": "direct_upload",
                    "source_id": "uploaded_doc_456"
                }
            ],
            "extraction_config": {
                "schemas": ["balance_sheet", "income_statement"],
                "enable_embeddings": True,
                "confidence_threshold": 0.8
            },
            "parallel_processing": True,
            "max_concurrent_documents": 3
        }
    
    @patch('app.services.dociq_job_service.get_dociq_job_service')
    @patch('app.db.mongodb.get_database')
    def test_create_dociq_workflow_multiple_sources(
        self,
        mock_get_db,
        mock_get_job_service,
        client,
        sample_workflow_config
    ):
        """Test creating DocIQ workflow with multiple document sources"""
        
        # Mock database
        mock_db = AsyncMock()
        mock_get_db.return_value = mock_db
        
        # Mock crawl job documents
        mock_crawl_job = {
            "job_id": "test_crawl_job_123",
            "financial_documents": [
                {
                    "document_id": "doc1",
                    "document_type": "10-K",
                    "confidence_score": 0.9,
                    "file_path": "/path/to/doc1.pdf"
                }
            ]
        }
        mock_db.crawl_jobs.find_one.return_value = mock_crawl_job
        
        # Mock uploaded document
        mock_uploaded_doc = {
            "document_id": "uploaded_doc_456",
            "upload_path": "/path/to/uploaded.pdf",
            "original_filename": "report.pdf"
        }
        mock_db.dociq_documents.find_one.return_value = mock_uploaded_doc
        mock_db.dociq_workflows.insert_one = AsyncMock()
        
        # Mock DocIQ job service
        mock_job_service = AsyncMock()
        mock_get_job_service.return_value = mock_job_service
        mock_job_service.create_job.return_value = "job_123"
        
        response = client.post("/api/dociq/workflow", json=sample_workflow_config)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "workflow_id" in data
        assert data["workflow_name"] == "test_workflow"
        assert data["workflow_type"] == "batch_extraction"
        assert data["status"] == "created"
        assert data["document_count"] == 2  # One from crawl job, one uploaded
    
    @patch('app.db.mongodb.get_database')
    def test_get_dociq_workflow_status(self, mock_get_db, client):
        """Test getting DocIQ workflow status"""
        
        workflow_id = str(uuid.uuid4())
        
        # Mock database
        mock_db = AsyncMock()
        mock_get_db.return_value = mock_db
        
        mock_workflow = {
            "workflow_id": workflow_id,
            "workflow_name": "test_workflow",
            "status": "running",
            "document_count": 5,
            "job_id": "job_123",
            "created_at": datetime.utcnow()
        }
        mock_db.dociq_workflows.find_one.return_value = mock_workflow
        
        with patch('app.services.dociq_job_service.get_dociq_job_service') as mock_get_service:
            mock_service = AsyncMock()
            mock_get_service.return_value = mock_service
            
            mock_job_status = MagicMock()
            mock_job_status.dict.return_value = {
                "job_id": "job_123",
                "status": "running",
                "progress": 0.6
            }
            mock_service.get_job_status.return_value = mock_job_status
            
            response = client.get(f"/api/dociq/workflow/{workflow_id}")
            
            assert response.status_code == 200
            data = response.json()
            assert data["workflow_id"] == workflow_id
            assert data["status"] == "running"
            assert "job_status" in data
            assert "last_updated" in data
    
    def test_create_workflow_no_document_sources(self, client):
        """Test workflow creation with no document sources"""
        
        config = {
            "workflow_name": "invalid_workflow",
            "workflow_type": "batch_extraction",
            "document_sources": [],  # Empty sources should cause error
            "extraction_config": {
                "schemas": ["balance_sheet"]
            }
        }
        
        response = client.post("/api/dociq/workflow", json=config)
        
        assert response.status_code == 400
        assert "At least one document source must be specified" in response.json()["detail"]


class TestUnifiedSearchAPI:
    """Test unified search API"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def sample_search_query(self):
        """Sample search query"""
        return {
            "query": "financial statements revenue",
            "search_type": "hybrid",
            "document_types": ["10-K", "annual_report"],
            "companies": ["Apple Inc", "Microsoft"],
            "min_confidence": 0.7,
            "limit": 20,
            "offset": 0,
            "similarity_threshold": 0.8
        }
    
    @patch('app.services.vector_search_service.get_vector_search_service')
    @patch('app.db.mongodb.get_database')
    def test_unified_search_hybrid(
        self,
        mock_get_db,
        mock_get_vector_service,
        client,
        sample_search_query
    ):
        """Test unified hybrid search"""
        
        # Mock vector search service
        mock_vector_service = AsyncMock()
        mock_get_vector_service.return_value = mock_vector_service
        
        # Mock semantic search results
        mock_semantic_results = [
            {
                "document_id": "doc1",
                "document_type": "10-K",
                "title": "Apple Inc Annual Report",
                "company": "Apple Inc",
                "similarity_score": 0.9,
                "confidence_score": 0.85
            }
        ]
        mock_vector_service.search.return_value = mock_semantic_results
        
        # Mock database for metadata search
        mock_db = AsyncMock()
        mock_get_db.return_value = mock_db
        
        mock_metadata_results = [
            {
                "job_id": "job1",
                "job_name": "Microsoft Crawl",
                "document_type": "crawl_job",
                "company": "Microsoft",
                "created_at": datetime.utcnow()
            }
        ]
        
        mock_cursor = AsyncMock()
        mock_cursor.__aiter__.return_value = iter(mock_metadata_results)
        mock_db.crawl_jobs.find.return_value = mock_cursor
        
        response = client.post("/api/search/", json=sample_search_query)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "results" in data
        assert "total_count" in data
        assert data["query"] == "financial statements revenue"
        assert data["search_type"] == "hybrid"
        assert "search_time_ms" in data
        assert "document_type_counts" in data
        assert "company_counts" in data
    
    @patch('app.db.mongodb.get_database')
    def test_search_suggestions(self, mock_get_db, client):
        """Test search suggestions endpoint"""
        
        # Mock database
        mock_db = AsyncMock()
        mock_get_db.return_value = mock_db
        
        # Mock title suggestions
        mock_title_cursor = AsyncMock()
        mock_title_cursor.__aiter__.return_value = iter([
            {"_id": "Apple Inc Annual Report 2023"},
            {"_id": "Microsoft Financial Results Q4"}
        ])
        mock_db.crawl_jobs.aggregate.return_value = mock_title_cursor
        
        # Mock company suggestions
        mock_company_cursor = AsyncMock()
        mock_company_cursor.__aiter__.return_value = iter([
            {"_id": "Apple Inc"},
            {"_id": "Microsoft Corporation"}
        ])
        mock_db.dociq_extractions.aggregate.return_value = mock_company_cursor
        
        response = client.get("/api/search/suggestions?q=apple&limit=5")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["query"] == "apple"
        assert "suggestions" in data
        assert len(data["suggestions"]) <= 5
    
    @patch('app.db.mongodb.get_database')
    def test_search_filters(self, mock_get_db, client):
        """Test search filters endpoint"""
        
        # Mock database
        mock_db = AsyncMock()
        mock_get_db.return_value = mock_db
        
        # Mock document types
        mock_doc_types_cursor = AsyncMock()
        mock_doc_types_cursor.__aiter__.return_value = iter([
            {"_id": "10-K", "count": 50},
            {"_id": "10-Q", "count": 30}
        ])
        mock_db.crawl_jobs.aggregate.return_value = mock_doc_types_cursor
        
        # Mock companies
        mock_companies_cursor = AsyncMock()
        mock_companies_cursor.__aiter__.return_value = iter([
            {"_id": "Apple Inc", "count": 25},
            {"_id": "Microsoft", "count": 20}
        ])
        mock_db.dociq_extractions.aggregate.return_value = mock_companies_cursor
        
        response = client.get("/api/search/filters")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "document_types" in data
        assert "companies" in data
        assert "financial_metrics" in data
        assert "date_range" in data
    
    def test_search_validation_error(self, client):
        """Test search with validation errors"""
        
        # Invalid search query (empty)
        query = {
            "query": "",  # Empty query should cause validation error
            "search_type": "hybrid"
        }
        
        response = client.post("/api/search/", json=query)
        
        # Should return validation error
        assert response.status_code == 422


class TestSystemHealthAPI:
    """Test comprehensive system health API"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @patch('app.config.integrated_validation.validate_system_configuration')
    @patch('app.db.database_manager.get_database_manager')
    def test_comprehensive_system_health(
        self,
        mock_get_db_manager,
        mock_validate_config,
        client
    ):
        """Test comprehensive system health check"""
        
        # Mock database manager
        mock_db_manager = AsyncMock()
        mock_get_db_manager.return_value = mock_db_manager
        mock_db_manager.health_check.return_value = {
            "overall_status": "healthy",
            "mongodb": {"status": "connected"},
            "chromadb": {"status": "connected"}
        }
        
        # Mock configuration validation
        mock_validation = MagicMock()
        mock_validation.is_valid = True
        mock_validation.to_dict.return_value = {
            "summary": {"valid": True, "errors": 0, "warnings": 0}
        }
        mock_validation.get_errors.return_value = []
        mock_validation.get_warnings.return_value = []
        mock_validation.missing_required = []
        mock_validate_config.return_value = mock_validation
        
        with patch('app.api.health._check_service_health') as mock_service_health, \
             patch('app.api.health._check_integration_health') as mock_integration_health, \
             patch('app.api.health._get_system_metrics') as mock_metrics:
            
            mock_service_health.return_value = None
            mock_integration_health.return_value = None
            mock_metrics.return_value = {
                "system": {"cpu_percent": 25.0, "memory_percent": 60.0},
                "database": {"mongodb": {"collections": 5}}
            }
            
            response = client.get("/api/health/")
            
            assert response.status_code == 200
            data = response.json()
            
            assert "overall_status" in data
            assert "timestamp" in data
            assert "system_info" in data
            assert "components" in data
            assert "services" in data
            assert "integrations" in data
            assert "summary" in data
            assert "performance" in data
            assert "metrics" in data
    
    def test_database_health_endpoint(self, client):
        """Test database health endpoint"""
        
        with patch('app.db.database_manager.get_database_manager') as mock_get_manager:
            mock_manager = AsyncMock()
            mock_get_manager.return_value = mock_manager
            mock_manager.health_check.return_value = {
                "overall_status": "healthy",
                "mongodb": {"status": "connected", "response_time_ms": 15},
                "chromadb": {"status": "connected", "collections": 4}
            }
            
            response = client.get("/api/health/databases")
            
            assert response.status_code == 200
            data = response.json()
            assert "mongodb" in data
            assert "chromadb" in data
    
    def test_readiness_check(self, client):
        """Test Kubernetes-style readiness check"""
        
        with patch('app.db.database_manager.get_database_manager') as mock_get_manager, \
             patch('app.config.integrated_validation.validate_system_configuration') as mock_validate:
            
            # Mock healthy database
            mock_manager = AsyncMock()
            mock_get_manager.return_value = mock_manager
            mock_manager.is_initialized = True
            mock_manager.is_healthy = True
            
            # Mock valid configuration
            mock_validation = MagicMock()
            mock_validation.is_valid = True
            mock_validate.return_value = mock_validation
            
            response = client.get("/api/health/ready")
            
            assert response.status_code == 200
            data = response.json()
            assert data["ready"] is True
            assert "components" in data
    
    def test_liveness_check(self, client):
        """Test Kubernetes-style liveness check"""
        
        response = client.get("/api/health/live")
        
        assert response.status_code == 200
        data = response.json()
        assert data["alive"] is True
        assert "timestamp" in data
        assert "uptime_info" in data


class TestAPIErrorHandling:
    """Test API error handling and validation"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    def test_invalid_json_request(self, client):
        """Test handling of invalid JSON requests"""
        
        response = client.post(
            "/api/crawlmaster/jobs",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 422
    
    def test_missing_required_fields(self, client):
        """Test handling of missing required fields"""
        
        # Missing required 'urls' field
        config = {
            "job_name": "test_job",
            "crawl_depth": 2
            # Missing 'urls' field
        }
        
        response = client.post("/api/crawlmaster/jobs", json=config)
        
        assert response.status_code == 422
        assert "field required" in response.text.lower()
    
    def test_nonexistent_endpoint(self, client):
        """Test handling of nonexistent endpoints"""
        
        response = client.get("/api/nonexistent/endpoint")
        
        assert response.status_code == 404
    
    def test_method_not_allowed(self, client):
        """Test handling of incorrect HTTP methods"""
        
        response = client.delete("/api/crawlmaster/jobs")  # DELETE not allowed on collection
        
        assert response.status_code == 405


@pytest.mark.asyncio
class TestAPIIntegrationFlow:
    """Test complete integration flow across multiple APIs"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @patch('app.services.crawling_service.EnhancedCrawlingService')
    @patch('app.services.dociq_job_service.get_dociq_job_service')
    @patch('app.db.mongodb.get_database')
    async def test_complete_integration_flow(
        self,
        mock_get_db,
        mock_get_job_service,
        mock_crawling_service,
        client
    ):
        """Test complete flow: crawl job -> DocIQ workflow -> search"""
        
        # Mock database
        mock_db = AsyncMock()
        mock_get_db.return_value = mock_db
        mock_db.crawl_jobs.insert_one = AsyncMock()
        mock_db.dociq_workflows.insert_one = AsyncMock()
        
        # Step 1: Create crawl job with DocIQ integration
        crawl_config = {
            "job_name": "integration_test_crawl",
            "urls": ["https://example.com/investor"],
            "crawl_depth": 2,
            "dociq_integration": {
                "enabled": True,
                "auto_process_financial_docs": True,
                "extraction_schemas": ["balance_sheet"],
                "document_type_filters": ["10-K"]
            }
        }
        
        mock_service = AsyncMock()
        mock_crawling_service.return_value = mock_service
        
        crawl_response = client.post("/api/crawlmaster/jobs", json=crawl_config)
        assert crawl_response.status_code == 200
        crawl_data = crawl_response.json()
        crawl_job_id = crawl_data["job_id"]
        
        # Step 2: Create DocIQ workflow using crawl job results
        workflow_config = {
            "workflow_name": "integration_test_workflow",
            "workflow_type": "batch_extraction",
            "document_sources": [
                {
                    "source_type": "crawl_job",
                    "source_id": crawl_job_id
                }
            ],
            "extraction_config": {
                "schemas": ["balance_sheet"],
                "enable_embeddings": True
            }
        }
        
        # Mock crawl job results for workflow
        mock_crawl_job = {
            "job_id": crawl_job_id,
            "financial_documents": [
                {
                    "document_id": "doc1",
                    "document_type": "10-K",
                    "confidence_score": 0.9,
                    "file_path": "/path/to/doc.pdf"
                }
            ]
        }
        mock_db.crawl_jobs.find_one.return_value = mock_crawl_job
        
        # Mock DocIQ job service
        mock_job_service = AsyncMock()
        mock_get_job_service.return_value = mock_job_service
        mock_job_service.create_job.return_value = "dociq_job_123"
        
        workflow_response = client.post("/api/dociq/workflow", json=workflow_config)
        assert workflow_response.status_code == 200
        workflow_data = workflow_response.json()
        
        # Step 3: Search for processed documents
        search_query = {
            "query": "balance sheet assets",
            "search_type": "hybrid",
            "limit": 10
        }
        
        with patch('app.services.vector_search_service.get_vector_search_service') as mock_vector:
            mock_vector_service = AsyncMock()
            mock_vector.return_value = mock_vector_service
            mock_vector_service.search.return_value = [
                {
                    "document_id": "doc1",
                    "document_type": "10-K",
                    "similarity_score": 0.9,
                    "company": "Test Company"
                }
            ]
            
            # Mock metadata search
            mock_cursor = AsyncMock()
            mock_cursor.__aiter__.return_value = iter([])
            mock_db.crawl_jobs.find.return_value = mock_cursor
            
            search_response = client.post("/api/search/", json=search_query)
            assert search_response.status_code == 200
            search_data = search_response.json()
            
            assert len(search_data["results"]) > 0
            assert search_data["query"] == "balance sheet assets"
        
        # Step 4: Check system health
        with patch('app.api.health._check_service_health'), \
             patch('app.api.health._check_integration_health'), \
             patch('app.api.health._get_system_metrics') as mock_metrics, \
             patch('app.config.integrated_validation.validate_system_configuration') as mock_validate, \
             patch('app.db.database_manager.get_database_manager') as mock_db_manager:
            
            mock_metrics.return_value = {"system": {"cpu_percent": 20}}
            
            mock_validation = MagicMock()
            mock_validation.is_valid = True
            mock_validation.to_dict.return_value = {"summary": {"valid": True}}
            mock_validation.get_errors.return_value = []
            mock_validation.get_warnings.return_value = []
            mock_validation.missing_required = []
            mock_validate.return_value = mock_validation
            
            mock_manager = AsyncMock()
            mock_db_manager.return_value = mock_manager
            mock_manager.health_check.return_value = {"overall_status": "healthy"}
            
            health_response = client.get("/api/health/")
            assert health_response.status_code == 200
            health_data = health_response.json()
            
            assert "overall_status" in health_data
            assert "services" in health_data
            assert "integrations" in health_data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])