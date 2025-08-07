"""
Unit tests for integration configuration models.

Tests the enhanced configuration models that support DocIQ-Crawling integration,
including validation rules, error handling, and model consistency.
"""

import pytest
from datetime import datetime, time
from pydantic import ValidationError
from typing import List

from app.models.pydantic.integration_models import (
    DocumentSourceType,
    DocIQWorkflowType,
    FinancialDocumentType,
    ExtractionSchema,
    DocumentFilters,
    DocumentSource,
    DocIQIntegrationConfig,
    CrawlJobConfig,
    DocIQWorkflowConfig,
    IntegrationJobConfig,
    ExtractionConfig,
    CrawlJobResponse,
    DocIQWorkflowResponse,
    IntegrationJobResponse,
    IntegrationJobStatus
)


class TestDocumentFilters:
    """Test DocumentFilters model validation and functionality"""
    
    def test_valid_document_filters(self):
        """Test creation of valid DocumentFilters"""
        filters = DocumentFilters(
            document_types=[FinancialDocumentType.SEC_10K, FinancialDocumentType.ANNUAL_REPORT],
            min_confidence_threshold=0.9,
            allowed_extensions=[".pdf", ".html"],
            max_file_size_mb=50.0,
            required_keywords=["financial", "statement"],
            exclude_keywords=["advertisement"]
        )
        
        assert len(filters.document_types) == 2
        assert filters.min_confidence_threshold == 0.9
        assert ".pdf" in filters.allowed_extensions
        assert "financial" in filters.required_keywords
        assert "advertisement" in filters.exclude_keywords
    
    def test_default_document_filters(self):
        """Test DocumentFilters with default values"""
        filters = DocumentFilters()
        
        assert FinancialDocumentType.ANNUAL_REPORT in filters.document_types
        assert FinancialDocumentType.SEC_10K in filters.document_types
        assert filters.min_confidence_threshold == 0.8
        assert ".pdf" in filters.allowed_extensions
        assert len(filters.required_keywords) > 0
        assert len(filters.exclude_keywords) > 0
    
    def test_invalid_confidence_threshold(self):
        """Test validation of confidence threshold bounds"""
        with pytest.raises(ValidationError) as exc_info:
            DocumentFilters(min_confidence_threshold=1.5)
        
        assert "less than or equal to 1" in str(exc_info.value)
        
        with pytest.raises(ValidationError) as exc_info:
            DocumentFilters(min_confidence_threshold=-0.1)
        
        assert "greater than or equal to 0" in str(exc_info.value)
    
    def test_invalid_file_extensions(self):
        """Test validation of file extensions format"""
        with pytest.raises(ValidationError) as exc_info:
            DocumentFilters(allowed_extensions=["pdf", ".html"])
        
        assert "must start with dot" in str(exc_info.value)
        
        with pytest.raises(ValidationError) as exc_info:
            DocumentFilters(allowed_extensions=["."])
        
        assert "Invalid file extension" in str(exc_info.value)
    
    def test_empty_keywords_validation(self):
        """Test validation of empty keywords"""
        with pytest.raises(ValidationError) as exc_info:
            DocumentFilters(required_keywords=["", "valid"])
        
        assert "cannot be empty" in str(exc_info.value)
    
    def test_long_keywords_validation(self):
        """Test validation of overly long keywords"""
        long_keyword = "a" * 101
        with pytest.raises(ValidationError) as exc_info:
            DocumentFilters(required_keywords=[long_keyword])
        
        assert "too long" in str(exc_info.value)
    
    def test_date_range_validation(self):
        """Test validation of date range consistency"""
        start_date = datetime(2024, 1, 1)
        end_date = datetime(2023, 12, 31)  # Before start date
        
        with pytest.raises(ValidationError) as exc_info:
            DocumentFilters(
                min_document_date=start_date,
                max_document_date=end_date
            )
        
        assert "must be before" in str(exc_info.value)
    
    def test_keyword_normalization(self):
        """Test that keywords are normalized to lowercase"""
        filters = DocumentFilters(
            required_keywords=["FINANCIAL", "Statement", "  balance sheet  "],
            exclude_keywords=["ADVERTISEMENT", "Marketing"]
        )
        
        assert "financial" in filters.required_keywords
        assert "statement" in filters.required_keywords
        assert "balance sheet" in filters.required_keywords
        assert "advertisement" in filters.exclude_keywords
        assert "marketing" in filters.exclude_keywords


class TestDocumentSource:
    """Test DocumentSource model validation and functionality"""
    
    def test_valid_document_source_crawl_job(self):
        """Test creation of valid DocumentSource for crawl job"""
        source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="crawl_job_123",
            filters=DocumentFilters(),
            metadata={"priority": "high"}
        )
        
        assert source.source_type == DocumentSourceType.CRAWL_JOB
        assert source.source_id == "crawl_job_123"
        assert source.filters is not None
        assert source.metadata["priority"] == "high"
    
    def test_valid_document_source_url(self):
        """Test creation of valid DocumentSource for URL"""
        source = DocumentSource(
            source_type=DocumentSourceType.URL,
            source_id="https://example.com/report.pdf"
        )
        
        assert source.source_type == DocumentSourceType.URL
        assert source.source_id == "https://example.com/report.pdf"
    
    def test_valid_document_source_file_path(self):
        """Test creation of valid DocumentSource for file path"""
        source = DocumentSource(
            source_type=DocumentSourceType.FILE_PATH,
            source_id="/path/to/document.pdf"
        )
        
        assert source.source_type == DocumentSourceType.FILE_PATH
        assert source.source_id == "/path/to/document.pdf"
    
    def test_empty_source_id_validation(self):
        """Test validation of empty source_id"""
        with pytest.raises(ValidationError) as exc_info:
            DocumentSource(
                source_type=DocumentSourceType.CRAWL_JOB,
                source_id=""
            )
        
        assert "cannot be empty" in str(exc_info.value)
    
    def test_invalid_url_validation(self):
        """Test validation of invalid URL format"""
        with pytest.raises(ValidationError) as exc_info:
            DocumentSource(
                source_type=DocumentSourceType.URL,
                source_id="not-a-valid-url"
            )
        
        assert "Invalid URL format" in str(exc_info.value)
    
    def test_invalid_file_path_validation(self):
        """Test validation of invalid file path format"""
        with pytest.raises(ValidationError) as exc_info:
            DocumentSource(
                source_type=DocumentSourceType.FILE_PATH,
                source_id="relative/path"
            )
        
        assert "Invalid file path format" in str(exc_info.value)


class TestDocIQIntegrationConfig:
    """Test DocIQIntegrationConfig model validation and functionality"""
    
    def test_valid_integration_config(self):
        """Test creation of valid DocIQIntegrationConfig"""
        config = DocIQIntegrationConfig(
            enabled=True,
            auto_process_financial_docs=True,
            extraction_schemas=[ExtractionSchema.BALANCE_SHEET, ExtractionSchema.INCOME_STATEMENT],
            enable_embeddings=True,
            document_type_filters=[FinancialDocumentType.SEC_10K],
            min_confidence_threshold=0.9,
            max_concurrent_extractions=5
        )
        
        assert config.enabled is True
        assert config.auto_process_financial_docs is True
        assert len(config.extraction_schemas) == 2
        assert config.min_confidence_threshold == 0.9
        assert config.max_concurrent_extractions == 5
    
    def test_default_integration_config(self):
        """Test DocIQIntegrationConfig with default values"""
        config = DocIQIntegrationConfig()
        
        assert config.enabled is True
        assert config.auto_process_financial_docs is True
        assert ExtractionSchema.BALANCE_SHEET in config.extraction_schemas
        assert ExtractionSchema.INCOME_STATEMENT in config.extraction_schemas
        assert ExtractionSchema.CASH_FLOW_STATEMENT in config.extraction_schemas
        assert config.enable_embeddings is True
        assert config.enable_change_detection is True
        assert config.enable_qa is True
        assert config.min_confidence_threshold == 0.8
        assert config.max_concurrent_extractions == 3
    
    def test_invalid_confidence_threshold(self):
        """Test validation of confidence threshold bounds"""
        with pytest.raises(ValidationError) as exc_info:
            DocIQIntegrationConfig(min_confidence_threshold=1.5)
        
        assert "less than or equal to 1" in str(exc_info.value)
    
    def test_invalid_concurrent_extractions(self):
        """Test validation of concurrent extractions limits"""
        with pytest.raises(ValidationError) as exc_info:
            DocIQIntegrationConfig(max_concurrent_extractions=0)
        
        assert "greater than 0" in str(exc_info.value)
        
        with pytest.raises(ValidationError) as exc_info:
            DocIQIntegrationConfig(max_concurrent_extractions=15)
        
        assert "less than or equal to 10" in str(exc_info.value)
    
    def test_integration_config_validation_enabled(self):
        """Test validation when integration is enabled"""
        with pytest.raises(ValidationError) as exc_info:
            DocIQIntegrationConfig(
                enabled=True,
                extraction_schemas=[],
                document_type_filters=[]
            )
        
        error_str = str(exc_info.value)
        assert "at least one extraction schema" in error_str.lower()
    
    def test_integration_config_validation_disabled(self):
        """Test that validation is skipped when integration is disabled"""
        config = DocIQIntegrationConfig(
            enabled=False,
            extraction_schemas=[],
            document_type_filters=[]
        )
        
        # Should not raise validation error when disabled
        assert config.enabled is False


class TestExtractionConfig:
    """Test ExtractionConfig model validation and functionality"""
    
    def test_valid_extraction_config(self):
        """Test creation of valid ExtractionConfig"""
        config = ExtractionConfig(
            schemas=[ExtractionSchema.BALANCE_SHEET, ExtractionSchema.INCOME_STATEMENT],
            enable_embeddings=True,
            confidence_threshold=0.9,
            timeout_seconds=600,
            max_retries=5
        )
        
        assert len(config.schemas) == 2
        assert config.enable_embeddings is True
        assert config.confidence_threshold == 0.9
        assert config.timeout_seconds == 600
        assert config.max_retries == 5
    
    def test_default_extraction_config(self):
        """Test ExtractionConfig with default values"""
        config = ExtractionConfig()
        
        assert ExtractionSchema.COMPREHENSIVE_FINANCIAL in config.schemas
        assert config.enable_embeddings is True
        assert config.enable_change_detection is True
        assert config.enable_qa is True
        assert config.confidence_threshold == 0.8
        assert config.timeout_seconds == 300
        assert config.max_retries == 3
    
    def test_from_integration_config(self):
        """Test creation from DocIQIntegrationConfig"""
        integration_config = DocIQIntegrationConfig(
            extraction_schemas=[ExtractionSchema.BALANCE_SHEET],
            enable_embeddings=False,
            min_confidence_threshold=0.9,
            extraction_timeout=600,
            retry_failed_extractions=True,
            max_retry_attempts=5
        )
        
        extraction_config = ExtractionConfig.from_integration_config(integration_config)
        
        assert ExtractionSchema.BALANCE_SHEET in extraction_config.schemas
        assert extraction_config.enable_embeddings is False
        assert extraction_config.confidence_threshold == 0.9
        assert extraction_config.timeout_seconds == 600
        assert extraction_config.max_retries == 5


class TestCrawlJobConfig:
    """Test enhanced CrawlJobConfig model validation and functionality"""
    
    def test_valid_crawl_job_config_with_integration(self):
        """Test creation of valid CrawlJobConfig with DocIQ integration"""
        integration_config = DocIQIntegrationConfig(enabled=True)
        
        config = CrawlJobConfig(
            job_name="Test Crawl Job",
            urls=["https://example.com"],
            dociq_integration=integration_config
        )
        
        assert config.job_name == "Test Crawl Job"
        assert config.dociq_integration is not None
        assert config.dociq_integration.enabled is True
    
    def test_crawl_job_config_without_integration(self):
        """Test creation of CrawlJobConfig without DocIQ integration"""
        config = CrawlJobConfig(
            job_name="Test Crawl Job",
            urls=["https://example.com"]
        )
        
        assert config.job_name == "Test Crawl Job"
        assert config.dociq_integration is None


class TestDocIQWorkflowConfig:
    """Test DocIQWorkflowConfig model validation and functionality"""
    
    def test_valid_workflow_config(self):
        """Test creation of valid DocIQWorkflowConfig"""
        document_source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="crawl_job_123"
        )
        extraction_config = ExtractionConfig()
        
        config = DocIQWorkflowConfig(
            workflow_name="Test Workflow",
            document_sources=[document_source],
            extraction_config=extraction_config
        )
        
        assert config.workflow_name == "Test Workflow"
        assert config.workflow_type == DocIQWorkflowType.BATCH_EXTRACTION
        assert len(config.document_sources) == 1
        assert config.extraction_config is not None
    
    def test_empty_workflow_name_validation(self):
        """Test validation of empty workflow name"""
        document_source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="crawl_job_123"
        )
        extraction_config = ExtractionConfig()
        
        with pytest.raises(ValidationError) as exc_info:
            DocIQWorkflowConfig(
                workflow_name="",
                document_sources=[document_source],
                extraction_config=extraction_config
            )
        
        assert "cannot be empty" in str(exc_info.value)
    
    def test_long_workflow_name_validation(self):
        """Test validation of overly long workflow name"""
        document_source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="crawl_job_123"
        )
        extraction_config = ExtractionConfig()
        
        long_name = "a" * 201
        with pytest.raises(ValidationError) as exc_info:
            DocIQWorkflowConfig(
                workflow_name=long_name,
                document_sources=[document_source],
                extraction_config=extraction_config
            )
        
        assert "too long" in str(exc_info.value)
    
    def test_empty_document_sources_validation(self):
        """Test validation of empty document sources"""
        extraction_config = ExtractionConfig()
        
        with pytest.raises(ValidationError) as exc_info:
            DocIQWorkflowConfig(
                workflow_name="Test Workflow",
                document_sources=[],
                extraction_config=extraction_config
            )
        
        assert "At least one document source must be specified" in str(exc_info.value)
    
    def test_too_many_document_sources_validation(self):
        """Test validation of too many document sources"""
        document_sources = [
            DocumentSource(
                source_type=DocumentSourceType.CRAWL_JOB,
                source_id=f"crawl_job_{i}"
            )
            for i in range(51)  # More than the limit of 50
        ]
        extraction_config = ExtractionConfig()
        
        with pytest.raises(ValidationError) as exc_info:
            DocIQWorkflowConfig(
                workflow_name="Test Workflow",
                document_sources=document_sources,
                extraction_config=extraction_config
            )
        
        assert "too many document sources" in str(exc_info.value).lower()
    
    def test_scheduled_workflow_validation(self):
        """Test validation for scheduled workflows"""
        from app.models.pydantic.crawl_models import ScheduleConfig, ScheduleFrequency
        
        document_source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="crawl_job_123"
        )
        extraction_config = ExtractionConfig()
        
        # Should fail without schedule config
        with pytest.raises(ValidationError) as exc_info:
            DocIQWorkflowConfig(
                workflow_name="Scheduled Workflow",
                workflow_type=DocIQWorkflowType.SCHEDULED_EXTRACTION,
                document_sources=[document_source],
                extraction_config=extraction_config
            )
        
        assert "schedule configuration required" in str(exc_info.value).lower()
        
        # Should succeed with schedule config
        schedule_config = ScheduleConfig(
            enabled=True,
            frequency=ScheduleFrequency.DAILY
        )
        
        config = DocIQWorkflowConfig(
            workflow_name="Scheduled Workflow",
            workflow_type=DocIQWorkflowType.SCHEDULED_EXTRACTION,
            document_sources=[document_source],
            extraction_config=extraction_config,
            schedule_config=schedule_config
        )
        
        assert config.workflow_type == DocIQWorkflowType.SCHEDULED_EXTRACTION
        assert config.schedule_config is not None
    
    def test_comparative_analysis_validation(self):
        """Test validation for comparative analysis workflows"""
        document_source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="crawl_job_123"
        )
        extraction_config = ExtractionConfig()
        
        # Should fail with only one document source
        with pytest.raises(ValidationError) as exc_info:
            DocIQWorkflowConfig(
                workflow_name="Comparative Analysis",
                workflow_type=DocIQWorkflowType.COMPARATIVE_ANALYSIS,
                document_sources=[document_source],
                extraction_config=extraction_config
            )
        
        assert "at least 2 document sources" in str(exc_info.value)
        
        # Should succeed with multiple document sources
        document_sources = [
            DocumentSource(
                source_type=DocumentSourceType.CRAWL_JOB,
                source_id="crawl_job_123"
            ),
            DocumentSource(
                source_type=DocumentSourceType.CRAWL_JOB,
                source_id="crawl_job_456"
            )
        ]
        
        config = DocIQWorkflowConfig(
            workflow_name="Comparative Analysis",
            workflow_type=DocIQWorkflowType.COMPARATIVE_ANALYSIS,
            document_sources=document_sources,
            extraction_config=extraction_config
        )
        
        assert config.workflow_type == DocIQWorkflowType.COMPARATIVE_ANALYSIS
        assert len(config.document_sources) == 2
    
    def test_from_crawl_job(self):
        """Test creation from CrawlJobConfig"""
        integration_config = DocIQIntegrationConfig(
            enabled=True,
            extraction_schemas=[ExtractionSchema.BALANCE_SHEET],
            document_type_filters=[FinancialDocumentType.SEC_10K]
        )
        
        crawl_config = CrawlJobConfig(
            job_name="Test Crawl Job",
            urls=["https://example.com"],
            dociq_integration=integration_config
        )
        
        workflow_config = DocIQWorkflowConfig.from_crawl_job(crawl_config)
        
        assert "Auto-processing for Test Crawl Job" in workflow_config.workflow_name
        assert workflow_config.workflow_type == DocIQWorkflowType.BATCH_EXTRACTION
        assert len(workflow_config.document_sources) == 1
        assert workflow_config.source_crawl_job_id == "Test Crawl Job"
        assert workflow_config.metadata["auto_generated"] is True
    
    def test_from_crawl_job_without_integration(self):
        """Test creation from CrawlJobConfig without integration"""
        crawl_config = CrawlJobConfig(
            job_name="Test Crawl Job",
            urls=["https://example.com"]
        )
        
        with pytest.raises(ValueError) as exc_info:
            DocIQWorkflowConfig.from_crawl_job(crawl_config)
        
        assert "DocIQ integration enabled" in str(exc_info.value)


class TestIntegrationJobConfig:
    """Test IntegrationJobConfig model validation and functionality"""
    
    def test_valid_integration_job_config(self):
        """Test creation of valid IntegrationJobConfig"""
        integration_config = DocIQIntegrationConfig(enabled=True)
        crawl_config = CrawlJobConfig(
            job_name="Test Crawl Job",
            urls=["https://example.com"],
            dociq_integration=integration_config
        )
        
        document_source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="Test Crawl Job"
        )
        extraction_config = ExtractionConfig()
        dociq_config = DocIQWorkflowConfig(
            workflow_name="Test Workflow",
            document_sources=[document_source],
            extraction_config=extraction_config,
            source_crawl_job_id="Test Crawl Job"
        )
        
        config = IntegrationJobConfig(
            job_id="integration_job_123",
            job_name="Test Integration Job",
            crawl_config=crawl_config,
            dociq_config=dociq_config
        )
        
        assert config.job_id == "integration_job_123"
        assert config.job_name == "Test Integration Job"
        assert config.crawl_config is not None
        assert config.dociq_config is not None
        assert config.auto_trigger_dociq is True
    
    def test_invalid_job_id_validation(self):
        """Test validation of job ID format"""
        integration_config = DocIQIntegrationConfig(enabled=True)
        crawl_config = CrawlJobConfig(
            job_name="Test Crawl Job",
            urls=["https://example.com"],
            dociq_integration=integration_config
        )
        
        document_source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="Test Crawl Job"
        )
        extraction_config = ExtractionConfig()
        dociq_config = DocIQWorkflowConfig(
            workflow_name="Test Workflow",
            document_sources=[document_source],
            extraction_config=extraction_config
        )
        
        # Test empty job ID
        with pytest.raises(ValidationError) as exc_info:
            IntegrationJobConfig(
                job_id="",
                job_name="Test Integration Job",
                crawl_config=crawl_config,
                dociq_config=dociq_config
            )
        
        assert "cannot be empty" in str(exc_info.value)
        
        # Test invalid characters in job ID
        with pytest.raises(ValidationError) as exc_info:
            IntegrationJobConfig(
                job_id="invalid@job#id",
                job_name="Test Integration Job",
                crawl_config=crawl_config,
                dociq_config=dociq_config
            )
        
        assert "can only contain" in str(exc_info.value)
    
    def test_integration_consistency_validation(self):
        """Test validation of integration job consistency"""
        # Create crawl config without DocIQ integration
        crawl_config = CrawlJobConfig(
            job_name="Test Crawl Job",
            urls=["https://example.com"]
        )
        
        document_source = DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="Test Crawl Job"
        )
        extraction_config = ExtractionConfig()
        dociq_config = DocIQWorkflowConfig(
            workflow_name="Test Workflow",
            document_sources=[document_source],
            extraction_config=extraction_config
        )
        
        with pytest.raises(ValidationError) as exc_info:
            IntegrationJobConfig(
                job_id="integration_job_123",
                job_name="Test Integration Job",
                crawl_config=crawl_config,
                dociq_config=dociq_config
            )
        
        assert "DocIQ integration enabled" in str(exc_info.value)


class TestResponseModels:
    """Test response models for API endpoints"""
    
    def test_crawl_job_response(self):
        """Test CrawlJobResponse model"""
        response = CrawlJobResponse(
            job_id="crawl_job_123",
            job_name="Test Crawl Job",
            status="pending",
            dociq_integration_enabled=True,
            created_at=datetime.utcnow()
        )
        
        assert response.job_id == "crawl_job_123"
        assert response.dociq_integration_enabled is True
    
    def test_dociq_workflow_response(self):
        """Test DocIQWorkflowResponse model"""
        response = DocIQWorkflowResponse(
            workflow_id="workflow_123",
            workflow_name="Test Workflow",
            workflow_type=DocIQWorkflowType.BATCH_EXTRACTION,
            status="pending",
            document_count=5,
            created_at=datetime.utcnow()
        )
        
        assert response.workflow_id == "workflow_123"
        assert response.workflow_type == DocIQWorkflowType.BATCH_EXTRACTION
        assert response.document_count == 5
    
    def test_integration_job_response(self):
        """Test IntegrationJobResponse model"""
        response = IntegrationJobResponse(
            integration_job_id="integration_123",
            crawl_job_id="crawl_123",
            dociq_workflow_id="workflow_123",
            status="pending",
            created_at=datetime.utcnow()
        )
        
        assert response.integration_job_id == "integration_123"
        assert response.crawl_job_id == "crawl_123"
        assert response.dociq_workflow_id == "workflow_123"
    
    def test_integration_job_status(self):
        """Test IntegrationJobStatus model"""
        status = IntegrationJobStatus(
            integration_job_id="integration_123",
            overall_status="running",
            crawl_job_status="completed",
            dociq_workflow_status="running",
            progress_percentage=75.0,
            documents_discovered=10,
            documents_processed=7,
            documents_failed=1
        )
        
        assert status.integration_job_id == "integration_123"
        assert status.progress_percentage == 75.0
        assert status.documents_discovered == 10
        assert status.documents_processed == 7
        assert status.documents_failed == 1


class TestEnumValues:
    """Test enum values and their string representations"""
    
    def test_document_source_type_enum(self):
        """Test DocumentSourceType enum values"""
        assert DocumentSourceType.CRAWL_JOB == "crawl_job"
        assert DocumentSourceType.DIRECT_UPLOAD == "direct_upload"
        assert DocumentSourceType.URL == "url"
        assert DocumentSourceType.FILE_PATH == "file_path"
    
    def test_dociq_workflow_type_enum(self):
        """Test DocIQWorkflowType enum values"""
        assert DocIQWorkflowType.BATCH_EXTRACTION == "batch_extraction"
        assert DocIQWorkflowType.REAL_TIME_EXTRACTION == "real_time_extraction"
        assert DocIQWorkflowType.SCHEDULED_EXTRACTION == "scheduled_extraction"
        assert DocIQWorkflowType.COMPARATIVE_ANALYSIS == "comparative_analysis"
    
    def test_financial_document_type_enum(self):
        """Test FinancialDocumentType enum values"""
        assert FinancialDocumentType.ANNUAL_REPORT == "annual_report"
        assert FinancialDocumentType.SEC_10K == "10-K"
        assert FinancialDocumentType.SEC_10Q == "10-Q"
        assert FinancialDocumentType.BALANCE_SHEET == "balance_sheet"
    
    def test_extraction_schema_enum(self):
        """Test ExtractionSchema enum values"""
        assert ExtractionSchema.BALANCE_SHEET == "balance_sheet"
        assert ExtractionSchema.INCOME_STATEMENT == "income_statement"
        assert ExtractionSchema.CASH_FLOW_STATEMENT == "cash_flow"
        assert ExtractionSchema.COMPREHENSIVE_FINANCIAL == "comprehensive_financial"


if __name__ == "__main__":
    pytest.main([__file__])