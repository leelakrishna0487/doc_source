#!/usr/bin/env python3
"""
Demo script for DocIQ Financial Extraction Agent with PydanticAI integration.

This script demonstrates the key capabilities of the enhanced financial extraction agent:
- Document processing and parsing
- Metadata extraction with regulatory information
- Financial statement detection and classification
- Validation and error handling
"""

import asyncio
import os
from pathlib import Path

from app.agents.dociq_financial_extraction_agent import DocIQFinancialExtractionAgent
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel
from app.models.pydantic.financial_models import FilingType, CurrencyCode, AccountingStandard


def create_sample_financial_document():
    """Create a sample financial document for testing"""
    return """
APPLE INC.
CONSOLIDATED BALANCE SHEETS
(In millions, except number of shares which are reflected in thousands and par value)

FORM 10-K
Filed on March 15, 2024
Period Ended: December 31, 2023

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

CONSOLIDATED STATEMENTS OF OPERATIONS
(In millions, except number of shares which are reflected in thousands and per share amounts)

                                            2023       2022       2021
Net sales:
Product                                   $298,085   $316,199   $297,392
Services                                    85,200     78,129     68,425
Total net sales                           383,285    394,328    365,817

Cost of sales:
Product                                   189,282    201,471    192,266
Services                                   24,855     22,075     20,715
Total cost of sales                       214,137    223,546    212,981

Gross margin                              169,148    170,782    152,836

Operating expenses:
Research and development                    29,915     26,251     21,914
Selling, general and administrative        24,932     25,094     21,973
Total operating expenses                    54,847     51,345     43,887

Operating income                          114,301    119,437    108,949
Other income/(expense), net                   269      (334)     1,807
Income before provision for income taxes  114,570    119,103    110,756
Provision for income taxes                 16,741     19,300     14,527
Net income                               $ 97,829   $ 99,803   $ 96,229

Notes to Consolidated Financial Statements

Note 1 - Summary of Significant Accounting Policies
The Company follows accounting principles generally accepted in the United States (US GAAP).

Note 2 - Revenue Recognition
The Company recognizes revenue when control of goods or services is transferred to customers.

Independent Auditor's Report
Deloitte & Touche LLP
We have audited the accompanying consolidated balance sheets of Apple Inc.
In our opinion, the financial statements present fairly, in all material respects.
"""


async def demo_document_processing():
    """Demonstrate document processing capabilities"""
    print("🔍 DocIQ Financial Extraction Agent Demo")
    print("=" * 50)
    
    # Initialize agent with default settings (mock PydanticAI to avoid API key requirement)
    settings = DocIQSettingsModel()
    
    # Mock the PydanticAI initialization to avoid API key requirement
    from unittest.mock import patch, Mock
    
    with patch.object(DocIQFinancialExtractionAgent, '_initialize_pydantic_agent') as mock_init:
        mock_init.return_value = Mock()
        agent = DocIQFinancialExtractionAgent(settings)
    
    print(f"✅ Agent initialized with:")
    print(f"   - Provider: {agent.llm_provider}")
    print(f"   - Model: {agent.llm_model}")
    print(f"   - Supported document types: {len(agent.get_supported_document_types())}")
    print()
    
    # Create sample document content
    sample_content = create_sample_financial_document()
    
    # Test document type detection
    print("📄 Document Analysis:")
    print("-" * 20)
    
    # Create mock document structure for testing
    from app.agents.dociq_financial_extraction_agent import DocumentStructure
    mock_structure = DocumentStructure(
        total_pages=1,
        chunks=[],
        tables=[]
    )
    
    detected_type = agent.detect_document_type(sample_content, mock_structure)
    print(f"   Document Type: {detected_type}")
    
    detected_language = agent.detect_language(sample_content)
    print(f"   Language: {detected_language}")
    
    filing_date, filing_source = agent.extract_filing_date(sample_content)
    print(f"   Filing Date: {filing_date} (Source: {filing_source})")
    
    period_end = agent.extract_period_ended_on(sample_content)
    print(f"   Period End: {period_end}")
    
    # Test regulatory flags detection
    regulatory_flags = agent.detect_regulatory_flags(sample_content)
    print(f"   Regulatory Flags: {sum(regulatory_flags.values())} detected")
    
    # Test audit information detection
    audit_info = agent.detect_audit_information(sample_content)
    print(f"   Audit Report: {audit_info['audit_report_indicator']}")
    if audit_info['audit_firm_name']:
        print(f"   Audit Firm: {audit_info['audit_firm_name']}")
    
    print()
    
    # Test text chunking
    print("📝 Text Processing:")
    print("-" * 20)
    
    chunks = agent._create_chunks_from_text(sample_content[:1000])  # First 1000 chars
    print(f"   Created {len(chunks)} chunks from sample text")
    
    for i, chunk in enumerate(chunks[:3]):  # Show first 3 chunks
        print(f"   Chunk {i+1}: {chunk.chunk_type} ({len(chunk.content)} chars)")
    
    print()
    
    # Test extraction capabilities
    print("🔧 Agent Capabilities:")
    print("-" * 20)
    
    capabilities = agent.get_extraction_capabilities()
    print(f"   Financial Statements: {', '.join(capabilities['financial_statements'])}")
    print(f"   Supported Periods: {', '.join(capabilities['supported_periods'])}")
    print(f"   Validation Features: {len(capabilities['validation_features'])}")
    print(f"   Metadata Extraction: {len(capabilities['metadata_extraction'])}")
    
    print()
    
    # Test validation functionality
    print("✅ Validation Testing:")
    print("-" * 20)
    
    # Test confidence score calculation
    test_validation_result = {
        "errors": [],
        "warnings": ["Minor data completeness issue"]
    }
    confidence_score = agent._calculate_confidence_score(test_validation_result)
    print(f"   Sample Confidence Score: {confidence_score:.2%}")
    
    # Test quality requirements check
    test_quality_result = {
        "confidence_score": 0.85,
        "errors": [],
        "quality_assessment": {"completeness_score": 0.7}
    }
        meets_requirements = agent._meets_minimum_quality_requirements(test_quality_result)
        print(f"   Meets Quality Requirements: {meets_requirements}")
        
        # Test validation summary
        validation_summary = agent.get_validation_summary(test_quality_result)
        print(f"   Validation Summary Preview:")
        print("   " + validation_summary.split('\n')[0])  # First line only
        
        print()
        
        # Test settings update
        print("⚙️  Settings Management:")
        print("-" * 20)
        
        original_model = agent.llm_model
        new_settings = DocIQSettingsModel()
        new_settings.llm.model = "gpt-4-turbo"
        new_settings.llm.temperature = 0.1
        
        # Mock the update_settings to avoid PydanticAI re-initialization
        with patch.object(agent, '_initialize_pydantic_agent') as mock_reinit:
            mock_reinit.return_value = Mock()
            agent.update_settings(new_settings)
            print(f"   Model updated: {original_model} → {agent.llm_model}")
            print(f"   Temperature updated: → {agent.temperature}")
        
        print()
        print("🎉 Demo completed successfully!")
        print("   The DocIQ Financial Extraction Agent is ready for use.")


async def demo_error_handling():
    """Demonstrate error handling capabilities"""
    print("\n🚨 Error Handling Demo:")
    print("-" * 25)
    
    # Mock the PydanticAI initialization to avoid API key requirement
    from unittest.mock import patch, Mock
    
    with patch.object(DocIQFinancialExtractionAgent, '_initialize_pydantic_agent') as mock_init:
        mock_init.return_value = Mock()
        agent = DocIQFinancialExtractionAgent()
    
    # Test with invalid file path
    try:
        await agent.parse_document("nonexistent_file.pdf")
    except FileNotFoundError as e:
        print(f"   ✅ Correctly handled missing file: {type(e).__name__}")
    
    # Test with unsupported file type
    try:
        await agent.parse_document("test.xyz")
    except ValueError as e:
        print(f"   ✅ Correctly handled unsupported file: {type(e).__name__}")
    
    # Test prompt improvement
    validation_with_errors = {
        "errors": ["Balance equation validation failed", "Net income inconsistency"],
        "warnings": ["Low data completeness"]
    }
    
    original_prompt = "Extract financial data."
    improved_prompt = agent._improve_prompt_based_on_errors(original_prompt, validation_with_errors)
    
    print(f"   ✅ Prompt improvement: {len(improved_prompt)} chars (vs {len(original_prompt)} original)")
    print(f"   ✅ Added balance equation guidance: {'balance sheet equation' in improved_prompt.lower()}")


if __name__ == "__main__":
    print("Starting DocIQ Financial Extraction Agent Demo...")
    print()
    
    # Run the main demo
    asyncio.run(demo_document_processing())
    
    # Run error handling demo
    asyncio.run(demo_error_handling())
    
    print("\n" + "=" * 50)
    print("Demo completed! The agent is ready for production use.")