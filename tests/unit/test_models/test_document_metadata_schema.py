"""
Unit tests for DocumentMetadata schema validation and regulatory compliance.
Tests comprehensive validation including regulatory metadata and consistency checks.
"""

import pytest
from decimal import Decimal
from datetime import date, datetime
from app.models.pydantic.financial_models import (
    DocumentMetadata,
    FilingType,
    FilingSource,
    PeriodType,
    CurrencyCode,
    AuditOpinion
)


class TestDocumentMetadata:
    """Test DocumentMetadata model and validation"""
    
    def create_sample_document_metadata(self) -> DocumentMetadata:
        """Create a sample document metadata for testing"""
        return DocumentMetadata(
            document_id="DOC-12345",
            document_title="Annual Report 2023",
            document_url="https://sec.gov/edgar/data/123456/000012345623000001/doc.htm",
            file_name="annual_report_2023.pdf",
            file_size_bytes=2048000,
            file_hash="sha256:abc123def456",
            
            # Filing Information
            filing_date=date(2024, 3, 15),
            filing_date_source="SEC EDGAR",
            filing_type=FilingType.FORM_10K,
            filing_source=FilingSource.SEC_EDGAR,
            filing_source_details="EDGAR database direct download",
            
            # Company Information
            company_name="Example Corporation",
            company_ticker="EXMP",
            company_cik="0001234567",
            company_lei="123456789012345678XX",
            company_industry="Technology",
            company_sector="Software",
            
            # Document Language
            language="en",
            currency_presentation=CurrencyCode.USD,
            
            # Regulatory Flags
            preliminary_flag=False,
            amendment_flag=False,
            errata_amendment_flag=False,
            restatement_flag=False,
            going_concern_flag=False,
            material_weakness_flag=False,
            
            # Period Information
            period_ended_on=date(2023, 12, 31),
            period_start_date=date(2023, 1, 1),
            period_type=PeriodType.ANNUAL,
            fiscal_year=2023,
            fiscal_year_end_month=12,
            
            # Audit Information
            audit_report_indicator=True,
            audit_firm_name="Big Four Auditors LLP",
            audit_opinion=AuditOpinion.UNQUALIFIED,
            audit_report_date=date(2024, 3, 10),
            internal_control_opinion=AuditOpinion.UNQUALIFIED,
            
            # Notes and Disclosures
            notes_extraction_available=True,
            notes_count=25,
            significant_accounting_policies_present=True,
            subsequent_events_present=True,
            related_party_transactions_present=False,
            
            # Compliance
            sarbanes_oxley_certification=True,
            management_discussion_analysis=True,
            controls_procedures_disclosure=True,
            
            # Processing Metadata
            extraction_method="automated",
            extraction_version="2.1.0",
            confidence_score=0.95,
            quality_score=0.92,
            
            # Document Structure
            page_count=150,
            table_count=45,
            financial_statement_pages=[25, 26, 27, 28, 29, 30],
            notes_pages=[31, 32, 33, 34, 35, 36, 37, 38, 39, 40]
        )
    
    def test_create_document_metadata_minimal(self):
        """Test creating document metadata with minimal required data"""
        metadata = DocumentMetadata(document_id="DOC-001")
        assert metadata.document_id == "DOC-001"
        assert metadata.language == "en"
        assert metadata.preliminary_flag is False
        assert metadata.amendment_flag is False
        assert metadata.audit_report_indicator is False
        assert isinstance(metadata.extraction_timestamp, datetime)
    
    def test_create_document_metadata_comprehensive(self):
        """Test creating document metadata with comprehensive data"""
        metadata = self.create_sample_document_metadata()
        assert metadata.document_id == "DOC-12345"
        assert metadata.company_name == "Example Corporation"
        assert metadata.filing_type == FilingType.FORM_10K
        assert metadata.period_type == PeriodType.ANNUAL
        assert metadata.audit_opinion == AuditOpinion.UNQUALIFIED
        assert metadata.confidence_score == 0.95
    
    def test_date_validation_reasonable_range(self):
        """Test date validation for reasonable ranges"""
        # Valid dates should pass
        metadata = DocumentMetadata(
            document_id="DOC-001",
            filing_date=date(2023, 12, 31),
            period_ended_on=date(2023, 12, 31)
        )
        assert metadata.filing_date == date(2023, 12, 31)
        
        # Dates too far in past should fail
        with pytest.raises(ValueError, match="outside reasonable range"):
            DocumentMetadata(
                document_id="DOC-001",
                filing_date=date(1850, 1, 1)
            )
        
        # Dates too far in future should fail
        with pytest.raises(ValueError, match="outside reasonable range"):
            DocumentMetadata(
                document_id="DOC-001",
                filing_date=date(2050, 1, 1)
            )
    
    def test_period_date_consistency_validation(self):
        """Test that period start date is before end date"""
        # Valid period dates should pass
        metadata = DocumentMetadata(
            document_id="DOC-001",
            period_start_date=date(2023, 1, 1),
            period_ended_on=date(2023, 12, 31)
        )
        assert metadata.period_start_date == date(2023, 1, 1)
        
        # Invalid period dates should fail
        with pytest.raises(ValueError, match="Period start date must be before period end date"):
            DocumentMetadata(
                document_id="DOC-001",
                period_start_date=date(2023, 12, 31),
                period_ended_on=date(2023, 1, 1)
            )
    
    def test_amendment_number_validation(self):
        """Test amendment number validation with amendment flag"""
        # Amendment number with amendment flag should pass
        metadata = DocumentMetadata(
            document_id="DOC-001",
            amendment_flag=True,
            amendment_number=1
        )
        assert metadata.amendment_number == 1
        
        # Amendment number without amendment flag should fail
        with pytest.raises(ValueError, match="Amendment number provided but amendment_flag is False"):
            DocumentMetadata(
                document_id="DOC-001",
                amendment_flag=False,
                amendment_number=1
            )
    
    def test_fiscal_quarter_validation(self):
        """Test fiscal quarter validation with period type"""
        # Quarterly period with fiscal quarter should pass
        metadata = DocumentMetadata(
            document_id="DOC-001",
            period_type=PeriodType.QUARTERLY,
            fiscal_quarter=2
        )
        assert metadata.fiscal_quarter == 2
        
        # Annual period with fiscal quarter should fail
        with pytest.raises(ValueError, match="Fiscal quarter should not be specified for annual periods"):
            DocumentMetadata(
                document_id="DOC-001",
                period_type=PeriodType.ANNUAL,
                fiscal_quarter=1
            )
    
    def test_ticker_validation(self):
        """Test ticker symbol format validation"""
        # Valid tickers should pass
        valid_tickers = ["AAPL", "MSFT", "BRK.A", "BRK-B", "GOOGL"]
        for ticker in valid_tickers:
            metadata = DocumentMetadata(
                document_id="DOC-001",
                company_ticker=ticker
            )
            assert metadata.company_ticker == ticker
        
        # Invalid ticker should fail
        with pytest.raises(ValueError, match="Invalid ticker symbol format"):
            DocumentMetadata(
                document_id="DOC-001",
                company_ticker="INVALID_TICKER_TOO_LONG"
            )
    
    def test_cik_validation(self):
        """Test CIK format validation"""
        # Valid CIKs should pass
        valid_ciks = ["0001234567", "1234567", "0000012345"]
        for cik in valid_ciks:
            metadata = DocumentMetadata(
                document_id="DOC-001",
                company_cik=cik
            )
            assert metadata.company_cik == cik
        
        # Invalid CIK should fail
        with pytest.raises(ValueError, match="CIK must be numeric"):
            DocumentMetadata(
                document_id="DOC-001",
                company_cik="ABC1234567"
            )
    
    def test_regulatory_consistency_validation_success(self):
        """Test successful regulatory consistency validation"""
        metadata = self.create_sample_document_metadata()
        is_valid, errors = metadata.validate_regulatory_consistency()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_regulatory_consistency_amendment_errors(self):
        """Test regulatory consistency validation for amendment errors"""
        metadata = DocumentMetadata(
            document_id="DOC-001",
            amendment_flag=True,
            # Missing original_filing_date
        )
        
        is_valid, errors = metadata.validate_regulatory_consistency()
        assert is_valid is False
        assert "Amendment flag is True but original filing date is missing" in errors
    
    def test_regulatory_consistency_errata_amendment_error(self):
        """Test regulatory consistency validation for errata amendment error"""
        metadata = DocumentMetadata(
            document_id="DOC-001",
            errata_amendment_flag=True,
            amendment_flag=False  # Should be True if errata is True
        )
        
        is_valid, errors = metadata.validate_regulatory_consistency()
        assert is_valid is False
        assert "Errata amendment flag is True but amendment flag is False" in errors
    
    def test_regulatory_consistency_period_type_errors(self):
        """Test regulatory consistency validation for period type errors"""
        # Quarterly without fiscal quarter
        metadata = DocumentMetadata(
            document_id="DOC-001",
            period_type=PeriodType.QUARTERLY
            # Missing fiscal_quarter
        )
        
        is_valid, errors = metadata.validate_regulatory_consistency()
        assert is_valid is False
        assert "Period type is quarterly but fiscal quarter is not specified" in errors
    
    def test_regulatory_consistency_audit_errors(self):
        """Test regulatory consistency validation for audit errors"""
        metadata = DocumentMetadata(
            document_id="DOC-001",
            audit_opinion=AuditOpinion.UNQUALIFIED,
            audit_report_indicator=False  # Should be True if opinion is specified
        )
        
        is_valid, errors = metadata.validate_regulatory_consistency()
        assert is_valid is False
        assert "Audit opinion specified but audit report indicator is False" in errors
    
    def test_regulatory_consistency_filing_type_errors(self):
        """Test regulatory consistency validation for filing type errors"""
        metadata = DocumentMetadata(
            document_id="DOC-001",
            filing_type=FilingType.FORM_10K,
            period_type=PeriodType.QUARTERLY  # Should be ANNUAL for 10-K
        )
        
        is_valid, errors = metadata.validate_regulatory_consistency()
        assert is_valid is False
        # Check if any error mentions filing type and annual period type
        filing_type_error_found = any("Filing type" in error and "annual period type" in error for error in errors)
        assert filing_type_error_found
    
    def test_date_consistency_validation_success(self):
        """Test successful date consistency validation"""
        metadata = self.create_sample_document_metadata()
        is_valid, errors = metadata.validate_date_consistency()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_date_consistency_filing_before_period_end_error(self):
        """Test date consistency validation for filing before period end error"""
        metadata = DocumentMetadata(
            document_id="DOC-001",
            filing_date=date(2023, 6, 30),
            period_ended_on=date(2023, 12, 31)  # Filing should be after period end
        )
        
        is_valid, errors = metadata.validate_date_consistency()
        assert is_valid is False
        assert "Filing date should be after period end date" in errors
    
    def test_date_consistency_audit_date_too_far_error(self):
        """Test date consistency validation for audit date too far from filing"""
        metadata = DocumentMetadata(
            document_id="DOC-001",
            filing_date=date(2024, 3, 15),
            audit_report_date=date(2023, 12, 1)  # More than 90 days before filing
        )
        
        is_valid, errors = metadata.validate_date_consistency()
        assert is_valid is False
        assert "Audit report date is more than 90 days from filing date" in errors
    
    def test_date_consistency_amendment_before_original_error(self):
        """Test date consistency validation for amendment before original filing"""
        metadata = DocumentMetadata(
            document_id="DOC-001",
            amendment_flag=True,
            filing_date=date(2024, 1, 15),
            original_filing_date=date(2024, 3, 15)  # Amendment should be after original
        )
        
        is_valid, errors = metadata.validate_date_consistency()
        assert is_valid is False
        assert "Amendment filing date should be after original filing date" in errors
    
    def test_validate_all_metadata_success(self):
        """Test comprehensive metadata validation success"""
        metadata = self.create_sample_document_metadata()
        is_valid, errors = metadata.validate_all_metadata()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_all_metadata_multiple_errors(self):
        """Test comprehensive metadata validation with multiple errors"""
        metadata = DocumentMetadata(
            document_id="DOC-001",
            amendment_flag=True,  # Missing original_filing_date
            errata_amendment_flag=True,
            filing_date=date(2023, 6, 30),
            period_ended_on=date(2023, 12, 31),  # Filing before period end
            audit_opinion=AuditOpinion.QUALIFIED,
            audit_report_indicator=False  # Inconsistent audit info
        )
        
        is_valid, errors = metadata.validate_all_metadata()
        assert is_valid is False
        assert len(errors) >= 3  # Should have multiple validation errors
    
    def test_different_filing_types(self):
        """Test document metadata with different filing types"""
        filing_types = [
            FilingType.FORM_10K,
            FilingType.FORM_10Q,
            FilingType.FORM_6K,
            FilingType.EARNINGS_RELEASE,
            FilingType.ANNUAL_REPORT
        ]
        
        for filing_type in filing_types:
            metadata = DocumentMetadata(
                document_id=f"DOC-{filing_type.value}",
                filing_type=filing_type
            )
            assert metadata.filing_type == filing_type
    
    def test_different_filing_sources(self):
        """Test document metadata with different filing sources"""
        sources = [
            FilingSource.SEC_EDGAR,
            FilingSource.COMPANY_WEBSITE,
            FilingSource.INVESTOR_RELATIONS,
            FilingSource.THIRD_PARTY_PROVIDER,
            FilingSource.MANUAL_UPLOAD
        ]
        
        for source in sources:
            metadata = DocumentMetadata(
                document_id=f"DOC-{source.value}",
                filing_source=source
            )
            assert metadata.filing_source == source
    
    def test_different_audit_opinions(self):
        """Test document metadata with different audit opinions"""
        opinions = [
            AuditOpinion.UNQUALIFIED,
            AuditOpinion.QUALIFIED,
            AuditOpinion.ADVERSE,
            AuditOpinion.DISCLAIMER,
            AuditOpinion.NOT_APPLICABLE
        ]
        
        for opinion in opinions:
            metadata = DocumentMetadata(
                document_id=f"DOC-{opinion.value}",
                audit_report_indicator=True,
                audit_opinion=opinion
            )
            assert metadata.audit_opinion == opinion
    
    def test_amendment_metadata(self):
        """Test document metadata for amendments"""
        metadata = DocumentMetadata(
            document_id="DOC-AMEND-001",
            amendment_flag=True,
            amendment_number=2,
            original_filing_date=date(2024, 1, 15),
            filing_date=date(2024, 2, 15),
            amendment_reason="Correction of financial statement error",
            parent_document_id="DOC-ORIG-001"
        )
        
        assert metadata.amendment_flag is True
        assert metadata.amendment_number == 2
        assert metadata.amendment_reason == "Correction of financial statement error"
        assert metadata.parent_document_id == "DOC-ORIG-001"
        
        # Should pass validation
        is_valid, errors = metadata.validate_all_metadata()
        assert is_valid is True
    
    def test_quarterly_filing_metadata(self):
        """Test document metadata for quarterly filings"""
        metadata = DocumentMetadata(
            document_id="DOC-Q2-2023",
            filing_type=FilingType.FORM_10Q,
            period_type=PeriodType.QUARTERLY,
            fiscal_quarter=2,
            fiscal_year=2023,
            period_start_date=date(2023, 4, 1),
            period_ended_on=date(2023, 6, 30),
            filing_date=date(2023, 8, 10)
        )
        
        assert metadata.period_type == PeriodType.QUARTERLY
        assert metadata.fiscal_quarter == 2
        
        # Should pass validation
        is_valid, errors = metadata.validate_all_metadata()
        assert is_valid is True
    
    def test_international_filing_metadata(self):
        """Test document metadata for international filings"""
        metadata = DocumentMetadata(
            document_id="DOC-INTL-001",
            language="de",
            secondary_languages=["en"],
            currency_presentation=CurrencyCode.EUR,
            filing_source=FilingSource.COMPANY_WEBSITE,
            company_name="Deutsche Beispiel AG",
            company_lei="529900T8BM49AURSDO55"
        )
        
        assert metadata.language == "de"
        assert "en" in metadata.secondary_languages
        assert metadata.currency_presentation == CurrencyCode.EUR
    
    def test_edge_cases_and_boundary_values(self):
        """Test edge cases and boundary values"""
        # Minimum values
        metadata = DocumentMetadata(
            document_id="DOC-MIN",
            fiscal_year=1900,
            fiscal_quarter=1,
            fiscal_year_end_month=1,
            page_count=1,
            table_count=0,
            notes_count=0,
            confidence_score=0.0,
            quality_score=0.0
        )
        assert metadata.fiscal_year == 1900
        assert metadata.confidence_score == 0.0
        
        # Maximum values
        metadata = DocumentMetadata(
            document_id="DOC-MAX",
            fiscal_year=2100,
            fiscal_quarter=4,
            fiscal_year_end_month=12,
            confidence_score=1.0,
            quality_score=1.0
        )
        assert metadata.fiscal_year == 2100
        assert metadata.confidence_score == 1.0
    
    def test_validation_errors_and_warnings_tracking(self):
        """Test tracking of validation errors and warnings"""
        metadata = DocumentMetadata(
            document_id="DOC-VALIDATION",
            validation_errors=["Missing required field X", "Invalid format for field Y"],
            validation_warnings=["Field Z has unusual value", "Consider reviewing field W"]
        )
        
        assert len(metadata.validation_errors) == 2
        assert len(metadata.validation_warnings) == 2
        assert "Missing required field X" in metadata.validation_errors
        assert "Field Z has unusual value" in metadata.validation_warnings