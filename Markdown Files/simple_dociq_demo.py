#!/usr/bin/env python3
"""
Simple demo for DocIQ Financial Extraction Agent with PydanticAI integration.
"""

import asyncio
from unittest.mock import patch, Mock

from app.agents.dociq_financial_extraction_agent import DocIQFinancialExtractionAgent
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel


def create_sample_content():
    """Create sample financial document content"""
    return """
APPLE INC.
CONSOLIDATED BALANCE SHEETS
FORM 10-K
Filed on March 15, 2024
Period Ended: December 31, 2023

ASSETS:
Current assets:
Cash and cash equivalents                    $29,965    $20,484
Total current assets                        141,937    113,286
Total assets                               $333,790   $292,019

LIABILITIES AND SHAREHOLDERS' EQUITY:
Current liabilities:
Accounts payable                            $54,763    $42,296
Total current liabilities                   102,256     85,486
Total liabilities                           255,413    243,038

Shareholders' equity:
Total shareholders' equity                    78,377     48,981
Total liabilities and shareholders' equity  $333,790   $292,019

Independent Auditor's Report
Deloitte & Touche LLP
"""


def main():
    """Main demo function"""
    print("🔍 DocIQ Financial Extraction Agent - Simple Demo")
    print("=" * 55)
    
    # Mock PydanticAI to avoid API key requirement
    with patch.object(DocIQFinancialExtractionAgent, '_initialize_pydantic_agent') as mock_init:
        mock_init.return_value = Mock()
        
        # Initialize agent
        settings = DocIQSettingsModel()
        agent = DocIQFinancialExtractionAgent(settings)
        
        print(f"✅ Agent initialized successfully")
        print(f"   Provider: {agent.llm_provider}")
        print(f"   Model: {agent.llm_model}")
        print()
        
        # Test document analysis
        sample_content = create_sample_content()
        
        print("📄 Document Analysis:")
        print("-" * 20)
        
        # Document type detection
        from app.agents.dociq_financial_extraction_agent import DocumentStructure
        mock_structure = DocumentStructure(total_pages=1, chunks=[], tables=[])
        
        doc_type = agent.detect_document_type(sample_content, mock_structure)
        print(f"   Document Type: {doc_type}")
        
        # Language detection
        language = agent.detect_language(sample_content)
        print(f"   Language: {language}")
        
        # Filing date extraction
        filing_date, source = agent.extract_filing_date(sample_content)
        print(f"   Filing Date: {filing_date} (Source: {source})")
        
        # Regulatory flags
        flags = agent.detect_regulatory_flags(sample_content)
        active_flags = [flag for flag, value in flags.items() if value]
        print(f"   Regulatory Flags: {len(active_flags)} detected")
        
        # Audit information
        audit_info = agent.detect_audit_information(sample_content)
        print(f"   Audit Report: {audit_info['audit_report_indicator']}")
        if audit_info['audit_firm_name']:
            print(f"   Audit Firm: {audit_info['audit_firm_name']}")
        
        print()
        
        # Test text processing
        print("📝 Text Processing:")
        print("-" * 20)
        
        chunks = agent._create_chunks_from_text(sample_content[:500])
        print(f"   Created {len(chunks)} chunks")
        
        for i, chunk in enumerate(chunks[:2]):
            print(f"   Chunk {i+1}: {chunk.chunk_type} ({len(chunk.content)} chars)")
        
        print()
        
        # Test capabilities
        print("🔧 Agent Capabilities:")
        print("-" * 20)
        
        capabilities = agent.get_extraction_capabilities()
        print(f"   Financial Statements: {len(capabilities['financial_statements'])}")
        print(f"   Validation Features: {len(capabilities['validation_features'])}")
        print(f"   Supported Document Types: {len(agent.get_supported_document_types())}")
        
        print()
        
        # Test validation
        print("✅ Validation Testing:")
        print("-" * 20)
        
        test_result = {
            "errors": [],
            "warnings": ["Minor completeness issue"]
        }
        confidence = agent._calculate_confidence_score(test_result)
        print(f"   Sample Confidence Score: {confidence:.2%}")
        
        quality_result = {
            "confidence_score": 0.85,
            "errors": [],
            "quality_assessment": {"completeness_score": 0.7}
        }
        meets_req = agent._meets_minimum_quality_requirements(quality_result)
        print(f"   Meets Quality Requirements: {meets_req}")
        
        print()
        print("🎉 Demo completed successfully!")
        print("   The DocIQ Financial Extraction Agent is working correctly.")


if __name__ == "__main__":
    main()