"""
Unit tests for DocIQ Financial Extraction Agent with PydanticAI integration.

Tests the enhanced financial extraction agent functionality including:
- PydanticAI integration
- Document processing and parsing
- Metadata extraction
- Validation and error handling
- Tool calling functionality
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime, date
from pathlib import Path

from app.agents.dociq_financial_extraction_agent import (
    DocIQFinancialExtractionAgent,
    ExtractionContext,
    DocumentStructure,
    DocumentChunk
)
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel
from app.models.pydantic.financial_models import (
    DocumentMetadata,
    BalanceSheetSchema,
    IncomeStatementSchema,
    CashFlowStatementSchema,
    FilingType,
    CurrencyCode,
    AccountingStandard
)


class TestDocIQFinancialExtractionAgent:
    """Test suite for DocIQ Financial Extraction Agent"""
    
    @pytest.fixture
    def settings(self):
        """Create test settings"""
        return DocIQSettingsModel()
    
    @pytest.fixture
    def agent(self, settings):
        """Create test agent instance"""
        return DocIQFinancialExtractionAgent(settings)
    
    @pytest.fixture
    def sample_document_content(self):
        """Sample financial document content for testing"""
        return """
        APPLE INC.
        CONSOLIDATED BALANCE SHEETS
        (In millions, except number of shares which are reflected in thousands and par value)
        
        ASSETS:
        Current assets:
        Cash and cash equivalents                    $29,965    $20,484
        Short-term marketable securities             40,388     31,368
        Accounts receivable, net                     28,184     23,186
        Inventories                                   4,061      4,106
        Vendor non-trade receivables                 25,228     22,878
        Other current assets                         14,111     11,264
        Total current assets                        141,937    113,286
        
        Non-current assets:
        Marketable securities                       100,887    105,341
        Property, plant and equipment, net           42,117     39,440
        Other non-current assets                     48,849     33,952
        Total non-current assets                    191,853    178,733
        Total assets                               $333,790   $292,019
        
        LIABILITIES AND SHAREHOLDERS' EQUITY:
        Current liabilities:
        Accounts payable                            $54,763    $42,296
        Other current liabilities                    47,493     43,190
        Total current liabilities                   102,256     85,486
        
        Non-current liabilities:
        Long-term debt                               98,667    107,049
        Other non-current liabilities                54,490     50,503
        Total non-current liabilities               153,157    157,552
        Total liabilities                           255,413    243,038
        
        Shareholders' equity:
        Common stock and additional paid-in capital   64,849     57,365
        Retained earnings                             14,966      5,562
        Accumulated other comprehensive income          (538)    (13,946)
        Total shareholders' equity                    78,377     48,981
        Total liabilities and shareholders' equity  $333,790   $292,019
        """
    
    def test_agent_initialization(self, settings):
        """Test agent initialization with settings"""
        agent = DocIQFinancialExtractionAgent(settings)
        
        assert agent.name == "DocIQFinancialExtractionAgent"
        assert agent.settings == settings
        assert agent.llm_provider == settings.llm.provider
        assert agent.llm_model == settings.llm.model
        assert agent.pydantic_agent is not None
    
    def test_agent_initialization_without_settings(self):
        """Test agent initialization without settings (uses defaults)"""
        agent = DocIQFinancialExtractionAgent()
        
        assert agent.name == "DocIQFinancialExtractionAgent"
        assert agent.settings is not None
        assert isinstance(agent.settings, DocIQSettingsModel)
    
    def test_create_chunks_from_text(self, agent):
        """Test text chunking functionality"""
        text = "This is a test sentence. This is another sentence. And a third one."
        chunks = agent._create_chunks_from_text(text)
        
        assert len(chunks) > 0
        assert all(isinstance(chunk, DocumentChunk) for chunk in chunks)
        assert all(chunk.content for chunk in chunks)
    
    def test_classify_chunk_type(self, agent):
        """Test chunk type classification"""
        # Test financial statement detection
        balance_sheet_text = "CONSOLIDATED BALANCE SHEET Assets Current assets"
        assert agent._classify_chunk_type(balance_sheet_text) == "financial_statement"
        
        # Test notes detection
        notes_text = "Notes to consolidated financial statements"
        assert agent._classify_chunk_type(notes_text) == "notes"
        
        # Test regular text
        regular_text = "This is regular text content"
        assert agent._classify_chunk_type(regular_text) == "text"
    
    def test_detect_document_type(self, agent, sample_document_content):
        """Test document type detection"""
        # Create mock document structure
        structure = DocumentStructure(
            total_pages=1,
            chunks=[],
            tables=[]
        )
        
        # Test with 10-K content
        content_10k = "FORM 10-K ANNUAL REPORT " + sample_document_content
        doc_type = agent.detect_document_type(content_10k, structure)
        assert doc_type == FilingType.FORM_10K
        
        # Test with annual report content
        content_annual = "ANNUAL REPORT " + sample_document_content
        doc_type = agent.detect_document_type(content_annual, structure)
        assert doc_type == FilingType.ANNUAL_REPORT
    
    def test_detect_language(self, agent, sample_document_content):
        """Test language detection"""
        # Test English content
        language = agent.detect_language(sample_document_content)
        assert language == "en"
        
        # Test with Spanish indicators
        spanish_content = "el la de que y en un es se no"
        language = agent.detect_language(spanish_content)
        assert language == "es"
    
    def test_extract_filing_date(self, agent):
        """Test filing date extraction"""
        content_with_date = "Filed on March 15, 2024 with the SEC"
        filing_date, source = agent.extract_filing_date(content_with_date)
        
        assert filing_date is not None
        assert isinstance(filing_date, date)
        assert source == "Document Header"
    
    def test_extract_period_ended_on(self, agent):
        """Test period end date extraction"""
        content_with_peo = "For the year ended December 31, 2023"
        period_end = agent.extract_period_ended_on(content_with_peo)
        
        assert period_end is not None
        assert isinstance(period_end, date)
        assert period_end.month == 12
        assert period_end.day == 31
        assert period_end.year == 2023
    
    def test_detect_regulatory_flags(self, agent):
        """Test regulatory flags detection"""
        # Test preliminary flag
        content_preliminary = "These are preliminary unaudited results"
        flags = agent.detect_regulatory_flags(content_preliminary)
        assert flags['preliminary_flag'] is True
        
        # Test amendment flag
        content_amendment = "This is an amendment to the original filing"
        flags = agent.detect_regulatory_flags(content_amendment)
        assert flags['amendment_flag'] is True
        
        # Test going concern flag
        content_going_concern = "There is substantial doubt about the company's ability to continue"
        flags = agent.detect_regulatory_flags(content_going_concern)
        assert flags['going_concern_flag'] is True
    
    def test_detect_audit_information(self, agent):
        """Test audit information detection"""
        content_with_audit = """
        Report of Independent Auditor
        Deloitte & Touche LLP
        We have audited the accompanying consolidated balance sheets
        In our opinion, the financial statements present fairly
        """
        
        audit_info = agent.detect_audit_information(content_with_audit)
        
        assert audit_info['audit_report_indicator'] is True
        assert audit_info['audit_firm_name'] == "Deloitte"
    
    def test_extract_company_name(self, agent):
        """Test company name extraction"""
        content_with_company = "APPLE INC. CONSOLIDATED BALANCE SHEET"
        company_name = agent._extract_company_name(content_with_company)
        
        assert company_name is not None
        assert "APPLE" in company_name.upper()
    
    def test_get_supported_document_types(self, agent):
        """Test getting supported document types"""
        supported_types = agent.get_supported_document_types()
        
        assert isinstance(supported_types, list)
        assert FilingType.FORM_10K in supported_types
        assert FilingType.FORM_10Q in supported_types
        assert FilingType.ANNUAL_REPORT in supported_types
    
    def test_get_extraction_capabilities(self, agent):
        """Test getting extraction capabilities"""
        capabilities = agent.get_extraction_capabilities()
        
        assert isinstance(capabilities, dict)
        assert "financial_statements" in capabilities
        assert "balance_sheet" in capabilities["financial_statements"]
        assert "income_statement" in capabilities["financial_statements"]
        assert "cash_flow" in capabilities["financial_statements"]
    
    def test_update_settings(self, agent):
        """Test updating agent settings"""
        new_settings = DocIQSettingsModel()
        new_settings.llm.model = "gpt-4-turbo"
        new_settings.llm.temperature = 0.1
        
        agent.update_settings(new_settings)
        
        assert agent.settings == new_settings
        assert agent.llm_model == "gpt-4-turbo"
        assert agent.temperature == 0.1
    
    @pytest.mark.asyncio
    async def test_parse_text_document(self, agent, tmp_path):
        """Test parsing text document"""
        # Create temporary text file
        text_file = tmp_path / "test.txt"
        text_file.write_text("This is test content for parsing.")
        
        content, structure = await agent._parse_text(str(text_file))
        
        assert content == "This is test content for parsing."
        assert isinstance(structure, DocumentStructure)
        assert structure.total_pages == 1
        assert len(structure.chunks) > 0
    
    def test_assess_balance_sheet_completeness(self, agent):
        """Test balance sheet completeness assessment"""
        # Create mock balance sheet with some data
        balance_sheet = BalanceSheetSchema()
        
        # Mock some fields as filled
        from app.models.pydantic.financial_models import BalanceSheetLineItem, FinancialAmount
        from decimal import Decimal
        
        balance_sheet.total_assets = BalanceSheetLineItem(
            name="Total Assets",
            current_period=FinancialAmount(value=Decimal("1000000"))
        )
        
        completeness = agent._assess_balance_sheet_completeness(balance_sheet)
        
        assert isinstance(completeness, float)
        assert 0.0 <= completeness <= 1.0
    
    def test_calculate_confidence_score(self, agent):
        """Test confidence score calculation"""
        # Test with no errors or warnings
        validation_results = {
            "errors": [],
            "warnings": []
        }
        score = agent._calculate_confidence_score(validation_results)
        assert score == 1.0
        
        # Test with errors
        validation_results = {
            "errors": ["Error 1", "Error 2"],
            "warnings": []
        }
        score = agent._calculate_confidence_score(validation_results)
        assert score < 1.0
        
        # Test with warnings
        validation_results = {
            "errors": [],
            "warnings": ["Warning 1"]
        }
        score = agent._calculate_confidence_score(validation_results)
        assert score < 1.0
    
    def test_meets_minimum_quality_requirements(self, agent):
        """Test minimum quality requirements check"""
        # Test with high quality validation result
        high_quality_result = {
            "confidence_score": 0.9,
            "errors": [],
            "quality_assessment": {
                "completeness_score": 0.8
            }
        }
        assert agent._meets_minimum_quality_requirements(high_quality_result) is True
        
        # Test with low quality validation result
        low_quality_result = {
            "confidence_score": 0.3,
            "errors": ["Balance equation validation failed"],
            "quality_assessment": {
                "completeness_score": 0.2
            }
        }
        assert agent._meets_minimum_quality_requirements(low_quality_result) is False
    
    def test_get_validation_summary(self, agent):
        """Test validation summary generation"""
        validation_result = {
            "is_valid": True,
            "errors": ["Error 1"],
            "warnings": ["Warning 1", "Warning 2"],
            "confidence_score": 0.85,
            "quality_assessment": {
                "overall_quality": "high",
                "completeness_score": 0.9
            }
        }
        
        summary = agent.get_validation_summary(validation_result)
        
        assert isinstance(summary, str)
        assert "PASSED" in summary
        assert "85%" in summary
        assert "Error 1" in summary
        assert "Warning 1" in summary
        assert "HIGH" in summary
    
    def test_improve_prompt_based_on_errors(self, agent):
        """Test prompt improvement based on validation errors"""
        original_prompt = "Extract financial data from this document."
        
        validation_result = {
            "errors": ["Balance equation validation failed"],
            "warnings": ["Low data completeness"]
        }
        
        improved_prompt = agent._improve_prompt_based_on_errors(original_prompt, validation_result)
        
        assert len(improved_prompt) > len(original_prompt)
        assert "balance sheet equation" in improved_prompt.lower()
        assert "completeness" in improved_prompt.lower()
    
    @pytest.mark.asyncio
    async def test_execute_with_mock_content(self, agent, sample_document_content):
        """Test execute method with mocked content (no actual LLM call)"""
        document_path = "test_document.txt"
        
        # Mock the PydanticAI agent to avoid actual LLM calls
        with patch.object(agent, 'pydantic_agent') as mock_agent:
            # Mock the result
            mock_result = Mock()
            mock_result.data = Mock()
            mock_result.data.confidence_score = 0.9
            mock_agent.run = AsyncMock(return_value=mock_result)
            
            # Mock validation
            with patch.object(agent, '_perform_post_extraction_validation') as mock_validation:
                mock_validation.return_value = {
                    "is_valid": True,
                    "errors": [],
                    "warnings": [],
                    "confidence_score": 0.9,
                    "quality_assessment": {"completeness_score": 0.8}
                }
                
                result = await agent.execute(document_path, sample_document_content)
                
                assert result["status"] == "success"
                assert result["document_path"] == document_path
                assert "extraction_timestamp" in result
                assert "processing_stats" in result


if __name__ == "__main__":
    pytest.main([__file__])