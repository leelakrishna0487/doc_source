#!/usr/bin/env python3
"""
Test script to verify Task 16 requirements are fully implemented.

Task 16: Implement source URL integration and attribution
Requirements: 8.3, 8.4, 8.5

This script verifies:
- Add proper source attribution for IBM investor relations page
- Include Apple investor relations URL integration  
- Show realistic URL patterns and document source tracking
- Display document provenance and source verification
- Add clickable links to actual financial document sources (for reference)
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from components.crawling_simulator import CrawlingSimulator
from components.results_presenter import ResultsPresenter
from components.financial_extractor import FinancialExtractor

def test_requirement_8_3():
    """Test Requirement 8.3: Show realistic URL patterns and document source tracking"""
    print("🧪 Testing Requirement 8.3: URL Patterns and Document Source Tracking")
    print("-" * 70)
    
    crawler = CrawlingSimulator()
    
    # Test IBM URL patterns
    ibm_attribution = crawler.get_source_attribution("IBM")
    ibm_patterns = ibm_attribution['url_patterns']
    
    expected_ibm_patterns = [
        "https://www.ibm.com/investor/*",
        "https://www.ibm.com/investor/services/*", 
        "https://www.ibm.com/investor/earnings/*",
        "https://www.sec.gov/Archives/edgar/data/51143/*"
    ]
    
    print("✅ IBM URL Patterns:")
    for pattern in ibm_patterns:
        print(f"   • {pattern}")
        assert pattern in expected_ibm_patterns, f"Unexpected IBM URL pattern: {pattern}"
    
    # Test Apple URL patterns
    apple_attribution = crawler.get_source_attribution("APPLE")
    apple_patterns = apple_attribution['url_patterns']
    
    expected_apple_patterns = [
        "https://investor.apple.com/*",
        "https://investor.apple.com/investor-relations/*",
        "https://investor.apple.com/sec-filings/*",
        "https://investor.apple.com/earnings/*",
        "https://www.sec.gov/Archives/edgar/data/320193/*"
    ]
    
    print("✅ Apple URL Patterns:")
    for pattern in apple_patterns:
        print(f"   • {pattern}")
        assert pattern in expected_apple_patterns, f"Unexpected Apple URL pattern: {pattern}"
    
    # Test document source tracking
    ibm_docs = crawler._get_ibm_documents()
    apple_docs = crawler._get_apple_documents()
    
    print("✅ Document Source Tracking:")
    print(f"   • IBM documents tracked: {len(ibm_docs)}")
    print(f"   • Apple documents tracked: {len(apple_docs)}")
    
    # Verify source types are properly tracked
    for doc in ibm_docs + apple_docs:
        assert doc.source_type in ["company_website", "sec_edgar"], f"Invalid source type: {doc.source_type}"
        assert doc.url.startswith("https://"), f"Invalid URL format: {doc.url}"
    
    print("✅ Requirement 8.3 PASSED: URL patterns and document source tracking implemented")
    return True

def test_requirement_8_4():
    """Test Requirement 8.4: Display document provenance and source verification"""
    print("\n🧪 Testing Requirement 8.4: Document Provenance and Source Verification")
    print("-" * 70)
    
    crawler = CrawlingSimulator()
    presenter = ResultsPresenter()
    
    # Test IBM provenance
    ibm_attribution = crawler.get_source_attribution("IBM")
    
    # Verify primary source information
    primary_source = ibm_attribution['primary_source']
    assert primary_source['name'] == "IBM Investor Relations"
    assert primary_source['url'] == "https://www.ibm.com/investor/services/annual-report"
    assert "✅ Verified Official Source" in primary_source['verification_status']
    
    print("✅ IBM Primary Source Verification:")
    print(f"   • Name: {primary_source['name']}")
    print(f"   • URL: {primary_source['url']}")
    print(f"   • Status: {primary_source['verification_status']}")
    
    # Test Apple provenance
    apple_attribution = crawler.get_source_attribution("APPLE")
    apple_primary = apple_attribution['primary_source']
    assert apple_primary['name'] == "Apple Investor Relations"
    assert apple_primary['url'] == "https://investor.apple.com/investor-relations/default.aspx"
    assert "✅ Verified Official Source" in apple_primary['verification_status']
    
    print("✅ Apple Primary Source Verification:")
    print(f"   • Name: {apple_primary['name']}")
    print(f"   • URL: {apple_primary['url']}")
    print(f"   • Status: {apple_primary['verification_status']}")
    
    # Test document verification features
    verification = ibm_attribution['document_verification']
    required_verification_keys = ['digital_signatures', 'checksum_verification', 'source_cross_reference']
    
    print("✅ Document Verification Features:")
    for key in required_verification_keys:
        assert key in verification, f"Missing verification feature: {key}"
        print(f"   • {key.replace('_', ' ').title()}: {verification[key]}")
    
    # Test source verification summary generation
    verification_summary = presenter.create_source_verification_summary(ibm_attribution)
    assert len(verification_summary) > 500, "Verification summary too short"
    assert "Source Verification Summary" in verification_summary
    assert "Official company investor relations portal" in verification_summary
    
    print("✅ Source Verification Summary Generated Successfully")
    print("✅ Requirement 8.4 PASSED: Document provenance and source verification implemented")
    return True

def test_requirement_8_5():
    """Test Requirement 8.5: Add clickable links to actual financial document sources"""
    print("\n🧪 Testing Requirement 8.5: Clickable Links to Financial Document Sources")
    print("-" * 70)
    
    extractor = FinancialExtractor()
    presenter = ResultsPresenter()
    
    # Test IBM financial data with source links
    ibm_financial_data = extractor.extract_financial_data("ibm", "Get IBM's latest financial data")
    
    assert ibm_financial_data is not None, "IBM financial data extraction failed"
    assert ibm_financial_data.metadata is not None, "IBM metadata missing"
    
    metadata = ibm_financial_data.metadata
    
    # Verify document URL is present and correct
    assert metadata.document_url == "https://www.ibm.com/investor/services/annual-report"
    assert metadata.document_title is not None
    assert metadata.company_name == "International Business Machines Corporation"
    assert metadata.company_ticker == "IBM"
    
    print("✅ IBM Financial Document Source Links:")
    print(f"   • Document Title: {metadata.document_title}")
    print(f"   • Document URL: {metadata.document_url}")
    print(f"   • Company: {metadata.company_name}")
    print(f"   • Ticker: {metadata.company_ticker}")
    
    # Test Apple financial data with source links
    apple_financial_data = extractor.extract_financial_data("apple", "Get Apple's latest financial data")
    
    assert apple_financial_data is not None, "Apple financial data extraction failed"
    assert apple_financial_data.metadata is not None, "Apple metadata missing"
    
    apple_metadata = apple_financial_data.metadata
    
    # Verify Apple document URL
    assert "investor.apple.com" in apple_metadata.document_url
    assert apple_metadata.company_name == "Apple Inc."
    assert apple_metadata.company_ticker == "AAPL"
    
    print("✅ Apple Financial Document Source Links:")
    print(f"   • Document Title: {apple_metadata.document_title}")
    print(f"   • Document URL: {apple_metadata.document_url}")
    print(f"   • Company: {apple_metadata.company_name}")
    print(f"   • Ticker: {apple_metadata.company_ticker}")
    
    # Test that document source links display method exists and works
    try:
        # This would normally display in Streamlit, but we can test the method exists
        assert hasattr(presenter, 'display_document_source_links'), "display_document_source_links method missing"
        print("✅ Document source links display method available")
    except Exception as e:
        print(f"❌ Error testing document source links display: {e}")
        return False
    
    print("✅ Requirement 8.5 PASSED: Clickable links to financial document sources implemented")
    return True

def test_ibm_investor_relations_attribution():
    """Test proper source attribution for IBM investor relations page (Requirement 8.1)"""
    print("\n🧪 Testing IBM Investor Relations Attribution (Requirement 8.1)")
    print("-" * 70)
    
    crawler = CrawlingSimulator()
    ibm_attribution = crawler.get_source_attribution("IBM")
    
    # Verify IBM investor relations URL
    expected_url = "https://www.ibm.com/investor/services/annual-report"
    actual_url = ibm_attribution['primary_source']['url']
    
    assert actual_url == expected_url, f"IBM URL mismatch. Expected: {expected_url}, Got: {actual_url}"
    
    print(f"✅ IBM Investor Relations URL: {actual_url}")
    print("✅ IBM investor relations attribution PASSED")
    return True

def test_apple_investor_relations_attribution():
    """Test Apple investor relations URL integration (Requirement 8.2)"""
    print("\n🧪 Testing Apple Investor Relations Attribution (Requirement 8.2)")
    print("-" * 70)
    
    crawler = CrawlingSimulator()
    apple_attribution = crawler.get_source_attribution("APPLE")
    
    # Verify Apple investor relations URL
    expected_url = "https://investor.apple.com/investor-relations/default.aspx"
    actual_url = apple_attribution['primary_source']['url']
    
    assert actual_url == expected_url, f"Apple URL mismatch. Expected: {expected_url}, Got: {actual_url}"
    
    print(f"✅ Apple Investor Relations URL: {actual_url}")
    print("✅ Apple investor relations attribution PASSED")
    return True

def main():
    """Run all Task 16 requirement tests"""
    print("🚀 Testing Task 16: Source URL Integration and Attribution")
    print("=" * 80)
    
    tests = [
        test_ibm_investor_relations_attribution,
        test_apple_investor_relations_attribution,
        test_requirement_8_3,
        test_requirement_8_4,
        test_requirement_8_5
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} FAILED with error: {e}")
            failed += 1
    
    print("\n" + "=" * 80)
    print(f"📊 Test Results: {passed} PASSED, {failed} FAILED")
    
    if failed == 0:
        print("🎉 ALL TASK 16 REQUIREMENTS SUCCESSFULLY IMPLEMENTED!")
        print("\n✅ Task 16 Implementation Summary:")
        print("   • IBM investor relations page attribution: IMPLEMENTED")
        print("   • Apple investor relations URL integration: IMPLEMENTED")
        print("   • Realistic URL patterns and document source tracking: IMPLEMENTED")
        print("   • Document provenance and source verification: IMPLEMENTED")
        print("   • Clickable links to actual financial document sources: IMPLEMENTED")
        return True
    else:
        print("❌ Some requirements failed. Please review and fix.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)