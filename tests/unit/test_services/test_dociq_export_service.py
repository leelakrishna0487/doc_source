"""
Tests for DocIQ™ Export Service

Tests for comprehensive export functionality with metadata inclusion.
"""

import pytest
import json
import io
from datetime import date, datetime
from decimal import Decimal
from unittest.mock import Mock, patch

from app.services.dociq_export_service import DocIQExportService, ExportFilter
from app.models.pydantic.financial_models import (
    DocIQExtractionResult,
    DocumentMetadata,
    BalanceSheetSchema,
    IncomeStatementSchema,
    CashFlowStatementSchema,
    BalanceSheetLineItem,
    FinancialAmount,
    FilingType,
    PeriodType,
    CurrencyCode
)


@pytest.fixture
def sample_metadata():
    """Sample document metadata for testing"""
    return DocumentMetadata(
        document_id="test-doc-123",
        document_title="Test Annual Report 2023",
        company_name="Test Corporation",
        company_ticker="TEST",
        filing_date=date(2024, 3, 15),
        filing_type=FilingType.FORM_10K,
        period_ended_on=date(2023, 12, 31),
        period_type=PeriodType.ANNUAL,
        language="en",
        currency_presentation=CurrencyCode.USD,
        preliminary_flag=False,
        amendment_flag=False,
        audit_report_indicator=True,
        confidence_score=0.95,
        quality_score=0.92,
        validation_errors=[],
        validation_warnings=["Minor formatting inconsistency"]
    )


@pytest.fixture
def sample_balance_sheet():
    """Sample balance sheet for testing"""
    return BalanceSheetSchema(
        cash_and_cash_equivalents=BalanceSheetLineItem(
            name="Cash and Cash Equivalents",
            current_period=FinancialAmount(value=Decimal("50000"), currency=CurrencyCode.USD, scale="thousands"),
            prior_period=FinancialAmount(value=Decimal("45000"), currency=CurrencyCode.USD, scale="thousands")
        ),
        total_assets=BalanceSheetLineItem(
            name="Total Assets",
            current_period=FinancialAmount(value=Decimal("500000"), currency=CurrencyCode.USD, scale="thousands"),
            prior_period=FinancialAmount(value=Decimal("480000"), currency=CurrencyCode.USD, scale="thousands")
        ),
        total_liabilities=BalanceSheetLineItem(
            name="Total Liabilities",
            current_period=FinancialAmount(value=Decimal("300000"), currency=CurrencyCode.USD, scale="thousands"),
            prior_period=FinancialAmount(value=Decimal("290000"), currency=CurrencyCode.USD, scale="thousands")
        ),
        total_stockholders_equity=BalanceSheetLineItem(
            name="Total Stockholders' Equity",
            current_period=FinancialAmount(value=Decimal("200000"), currency=CurrencyCode.USD, scale="thousands"),
            prior_period=FinancialAmount(value=Decimal("190000"), currency=CurrencyCode.USD, scale="thousands")
        )
    )


@pytest.fixture
def sample_extraction_result(sample_metadata, sample_balance_sheet):
    """Sample extraction result for testing"""
    return DocIQExtractionResult(
        document_id="test-doc-123",
        extraction_id="extract-456",
        document_metadata=sample_metadata,
        balance_sheet=sample_balance_sheet,
        extraction_metadata={
            "overall_confidence_score": 0.95,
            "validation_passed": True,
            "critical_issues_count": 0,
            "error_issues_count": 0,
            "warning_issues_count": 1,
            "extraction_duration_seconds": 45.2,
            "model_used": "gpt-4"
        },
        status="completed",
        created_at=datetime.now().isoformat()
    )


@pytest.fixture
def export_service():
    """Export service instance for testing"""
    return DocIQExportService()


class TestDocIQExportService:
    """Test cases for DocIQ™ Export Service"""
    
    def test_export_single_document_csv(self, export_service, sample_extraction_result):
        """Test exporting single document to CSV format"""
        # Test CSV export
        csv_data = export_service.export_single_document(
            data=sample_extraction_result,
            format='csv',
            include_metadata=True,
            include_validation_details=True
        )
        
        # Verify CSV data
        assert isinstance(csv_data, bytes)
        csv_content = csv_data.decode('utf-8')
        
        # Check for metadata section
        assert 'DOCUMENT METADATA' in csv_content
        assert 'Test Corporation' in csv_content
        assert 'TEST' in csv_content
        assert '2024-03-15' in csv_content
        
        # Check for balance sheet section
        assert 'BALANCE SHEET' in csv_content
        assert 'Cash and Cash Equivalents' in csv_content
        assert '50000' in csv_content
        assert '45000' in csv_content
    
    def test_export_single_document_excel(self, export_service, sample_extraction_result):
        """Test exporting single document to Excel format"""
        # Test Excel export
        excel_data = export_service.export_single_document(
            data=sample_extraction_result,
            format='excel',
            include_metadata=True,
            include_validation_details=True
        )
        
        # Verify Excel data
        assert isinstance(excel_data, bytes)
        assert len(excel_data) > 0
        
        # Excel files start with PK (ZIP signature)
        assert excel_data[:2] == b'PK'
    
    def test_export_single_document_json(self, export_service, sample_extraction_result):
        """Test exporting single document to JSON format"""
        # Test JSON export
        json_data = export_service.export_single_document(
            data=sample_extraction_result,
            format='json',
            include_metadata=True,
            include_validation_details=True
        )
        
        # Verify JSON data
        assert isinstance(json_data, bytes)
        json_content = json.loads(json_data.decode('utf-8'))
        
        # Check structure
        assert 'document_metadata' in json_content
        assert 'balance_sheet' in json_content
        assert 'export_metadata' in json_content
        
        # Check metadata content
        metadata = json_content['document_metadata']
        assert metadata['company_name'] == 'Test Corporation'
        assert metadata['company_ticker'] == 'TEST'
        assert metadata['filing_date'] == '2024-03-15'
    
    def test_export_filter_application(self, export_service, sample_extraction_result):
        """Test export filter application"""
        documents = [sample_extraction_result]
        
        # Test filing type filter
        filing_filter = ExportFilter(filing_types=[FilingType.FORM_10K])
        filtered = export_service._apply_export_filter(documents, filing_filter)
        assert len(filtered) == 1
        
        # Test filing type filter that excludes document
        filing_filter = ExportFilter(filing_types=[FilingType.FORM_10Q])
        filtered = export_service._apply_export_filter(documents, filing_filter)
        assert len(filtered) == 0
        
        # Test confidence threshold filter
        confidence_filter = ExportFilter(confidence_threshold=0.9)
        filtered = export_service._apply_export_filter(documents, confidence_filter)
        assert len(filtered) == 1
        
        # Test confidence threshold filter that excludes document
        confidence_filter = ExportFilter(confidence_threshold=0.98)
        filtered = export_service._apply_export_filter(documents, confidence_filter)
        assert len(filtered) == 0
        
        # Test date range filter
        date_filter = ExportFilter(date_range=(date(2024, 1, 1), date(2024, 12, 31)))
        filtered = export_service._apply_export_filter(documents, date_filter)
        assert len(filtered) == 1
        
        # Test date range filter that excludes document
        date_filter = ExportFilter(date_range=(date(2025, 1, 1), date(2025, 12, 31)))
        filtered = export_service._apply_export_filter(documents, date_filter)
        assert len(filtered) == 0
    
    def test_export_batch_documents_csv(self, export_service, sample_extraction_result):
        """Test batch export to CSV format"""
        documents = [sample_extraction_result, sample_extraction_result]
        
        # Test batch CSV export
        csv_data = export_service.export_batch_documents(
            documents=documents,
            format='csv',
            include_metadata=True,
            aggregate_metadata=True
        )
        
        # Verify ZIP data (batch CSV creates ZIP)
        assert isinstance(csv_data, bytes)
        assert len(csv_data) > 0
        
        # ZIP files start with PK
        assert csv_data[:2] == b'PK'
    
    def test_export_batch_documents_excel(self, export_service, sample_extraction_result):
        """Test batch export to Excel format"""
        documents = [sample_extraction_result, sample_extraction_result]
        
        # Test batch Excel export
        excel_data = export_service.export_batch_documents(
            documents=documents,
            format='excel',
            include_metadata=True,
            aggregate_metadata=True
        )
        
        # Verify Excel data
        assert isinstance(excel_data, bytes)
        assert len(excel_data) > 0
        
        # Excel files start with PK (ZIP signature)
        assert excel_data[:2] == b'PK'
    
    def test_export_batch_documents_json(self, export_service, sample_extraction_result):
        """Test batch export to JSON format"""
        documents = [sample_extraction_result, sample_extraction_result]
        
        # Test batch JSON export
        json_data = export_service.export_batch_documents(
            documents=documents,
            format='json',
            include_metadata=True,
            aggregate_metadata=True
        )
        
        # Verify JSON data
        assert isinstance(json_data, bytes)
        json_content = json.loads(json_data.decode('utf-8'))
        
        # Check structure
        assert 'batch_metadata' in json_content
        assert 'documents' in json_content
        assert 'aggregated_metadata' in json_content
        
        # Check batch metadata
        batch_meta = json_content['batch_metadata']
        assert batch_meta['document_count'] == 2
        assert batch_meta['export_type'] == 'batch'
        
        # Check documents
        assert len(json_content['documents']) == 2
        
        # Check aggregated metadata
        agg_meta = json_content['aggregated_metadata']
        assert agg_meta['total_documents'] == 2
        assert 'filing_types' in agg_meta
        assert 'companies' in agg_meta
    
    def test_json_serializer(self, export_service):
        """Test custom JSON serializer for special types"""
        # Test date serialization
        test_date = date(2024, 3, 15)
        result = export_service._json_serializer(test_date)
        assert result == '2024-03-15'
        
        # Test datetime serialization
        test_datetime = datetime(2024, 3, 15, 10, 30, 45)
        result = export_service._json_serializer(test_datetime)
        assert result == '2024-03-15T10:30:45'
        
        # Test Decimal serialization
        test_decimal = Decimal('123.45')
        result = export_service._json_serializer(test_decimal)
        assert result == 123.45
        
        # Test unsupported type
        with pytest.raises(TypeError):
            export_service._json_serializer(object())
    
    def test_metadata_serialization(self, export_service, sample_metadata):
        """Test metadata serialization"""
        # Test with validation details
        serialized = export_service._serialize_metadata(sample_metadata, True)
        
        assert serialized['document_id'] == 'test-doc-123'
        assert serialized['company_name'] == 'Test Corporation'
        assert serialized['filing_date'] == '2024-03-15'
        assert 'validation_errors' in serialized
        assert 'validation_warnings' in serialized
        
        # Test without validation details
        serialized = export_service._serialize_metadata(sample_metadata, False)
        
        assert 'validation_errors' not in serialized
        assert 'validation_warnings' not in serialized
    
    def test_unsupported_format_error(self, export_service, sample_extraction_result):
        """Test error handling for unsupported format"""
        with pytest.raises(ValueError, match="Unsupported export format"):
            export_service.export_single_document(
                data=sample_extraction_result,
                format='unsupported',
                include_metadata=True,
                include_validation_details=True
            )
    
    def test_empty_documents_batch_error(self, export_service):
        """Test error handling for empty document list"""
        with pytest.raises(ValueError, match="No documents match the specified filter criteria"):
            export_service.export_batch_documents(
                documents=[],
                format='csv',
                include_metadata=True,
                aggregate_metadata=True
            )
    
    def test_complex_filter_combinations(self, export_service, sample_extraction_result):
        """Test complex filter combinations"""
        documents = [sample_extraction_result]
        
        # Test multiple filters that should match
        complex_filter = ExportFilter(
            filing_types=[FilingType.FORM_10K],
            period_types=[PeriodType.ANNUAL],
            languages=['en'],
            currencies=[CurrencyCode.USD],
            amendment_status=False,
            preliminary_status=False,
            audit_status=True,
            confidence_threshold=0.9
        )
        
        filtered = export_service._apply_export_filter(documents, complex_filter)
        assert len(filtered) == 1
        
        # Test multiple filters where one doesn't match
        complex_filter = ExportFilter(
            filing_types=[FilingType.FORM_10K],
            period_types=[PeriodType.QUARTERLY],  # This won't match
            languages=['en'],
            currencies=[CurrencyCode.USD]
        )
        
        filtered = export_service._apply_export_filter(documents, complex_filter)
        assert len(filtered) == 0


if __name__ == '__main__':
    pytest.main([__file__])