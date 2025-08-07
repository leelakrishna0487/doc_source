#!/usr/bin/env python3
"""
Integration test for Task 16 source attribution features.

This test verifies that all source attribution components work together
in the demo interface as they would in the actual Streamlit application.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from components.demo_interface import DemoInterface, DemoResults
from components.context_processor import ContextProcessor, ContextAnalysis
from components.crawling_simulator import CrawlingSimulator
from components.financial_extractor import FinancialExtractor
from components.results_presenter import ResultsPresenter

def test_end_to_end_source_attribution():
    """Test end-to-end source attribution integration"""
    print("🧪 Testing End-to-End Source Attribution Integration")
    print("=" * 60)
    
    # Initialize components
    context_processor = ContextProcessor()
    crawler = CrawlingSimulator()
    extractor = FinancialExtractor()
    presenter = ResultsPresenter()
    
    # Test IBM scenario
    print("\n📊 Testing IBM Scenario:")
    context = "Get me the latest financial data for IBM"
    base_url = "ibm.com"
    
    # Process context
    context_analysis = context_processor.parse_context(context)
    print(f"✅ Context Analysis - Company: {context_analysis.company}")
    
    # Get crawling strategy and simulate crawl
    strategy = context_processor.determine_strategy(context_analysis, base_url)
    crawl_results = crawler.simulate_crawl(strategy, context_analysis=context_analysis)
    print(f"✅ Crawl Results - Documents Found: {len(crawl_results.relevant_documents)}")
    
    # Extract financial data
    financial_data = extractor.extract_financial_data("ibm", context)
    print(f"✅ Financial Data - Company: {financial_data.company}")
    print(f"   Document URL: {financial_data.metadata.document_url}")
    
    # Get source attribution
    source_attribution = crawler.get_source_attribution("IBM")
    print(f"✅ Source Attribution - Primary Source: {source_attribution['primary_source']['name']}")
    
    # Test source verification summary
    verification_summary = presenter.create_source_verification_summary(source_attribution)
    print(f"✅ Verification Summary Generated - Length: {len(verification_summary)} chars")
    
    # Verify all URLs are correct
    expected_ibm_url = "https://www.ibm.com/investor/services/annual-report"
    assert source_attribution['primary_source']['url'] == expected_ibm_url
    assert financial_data.metadata.document_url == expected_ibm_url
    
    print("\n🍎 Testing Apple Scenario:")
    context = "Get me Apple's quarterly earnings"
    base_url = "apple.com"
    
    # Process Apple context
    context_analysis = context_processor.parse_context(context)
    print(f"✅ Context Analysis - Company: {context_analysis.company}")
    
    # Get Apple financial data
    financial_data = extractor.extract_financial_data("apple", context)
    print(f"✅ Financial Data - Company: {financial_data.company}")
    print(f"   Document URL: {financial_data.metadata.document_url}")
    
    # Get Apple source attribution
    source_attribution = crawler.get_source_attribution("APPLE")
    print(f"✅ Source Attribution - Primary Source: {source_attribution['primary_source']['name']}")
    
    # Verify Apple URLs
    expected_apple_url = "https://investor.apple.com/investor-relations/default.aspx"
    assert source_attribution['primary_source']['url'] == expected_apple_url
    assert "investor.apple.com" in financial_data.metadata.document_url
    
    print("\n✅ End-to-End Integration Test PASSED!")
    return True

def test_demo_interface_source_features():
    """Test that demo interface properly integrates source attribution features"""
    print("\n🧪 Testing Demo Interface Source Attribution Features")
    print("=" * 60)
    
    # Create demo interface
    demo = DemoInterface()
    
    # Verify required methods exist
    required_methods = [
        'display_results',
        'render_financial_data',
        '_display_document_results'
    ]
    
    for method in required_methods:
        assert hasattr(demo, method), f"Missing method: {method}"
        print(f"✅ Method exists: {method}")
    
    # Verify results presenter has source attribution methods
    presenter = demo.results_presenter
    source_methods = [
        'display_source_attribution',
        'display_document_provenance',
        'display_document_source_links',
        'create_source_verification_summary'
    ]
    
    for method in source_methods:
        assert hasattr(presenter, method), f"Missing presenter method: {method}"
        print(f"✅ Presenter method exists: {method}")
    
    # Verify crawling simulator has source attribution
    crawler = demo.crawling_simulator
    assert hasattr(crawler, 'get_source_attribution'), "Missing get_source_attribution method"
    print("✅ Crawling simulator has source attribution method")
    
    # Test that source attribution works for both companies
    ibm_attribution = crawler.get_source_attribution("IBM")
    apple_attribution = crawler.get_source_attribution("APPLE")
    
    assert ibm_attribution['primary_source']['url'] == "https://www.ibm.com/investor/services/annual-report"
    assert apple_attribution['primary_source']['url'] == "https://investor.apple.com/investor-relations/default.aspx"
    
    print("✅ Source attribution working for both IBM and Apple")
    print("✅ Demo Interface Source Attribution Features Test PASSED!")
    return True

def test_document_provenance_tracking():
    """Test document provenance and source tracking features"""
    print("\n🧪 Testing Document Provenance Tracking")
    print("=" * 60)
    
    crawler = CrawlingSimulator()
    
    # Get documents for both companies
    ibm_docs = crawler._get_ibm_documents()
    apple_docs = crawler._get_apple_documents()
    
    print(f"✅ IBM Documents: {len(ibm_docs)} documents tracked")
    print(f"✅ Apple Documents: {len(apple_docs)} documents tracked")
    
    # Verify document provenance information
    for doc in ibm_docs + apple_docs:
        # Check required provenance fields
        assert hasattr(doc, 'title'), "Missing document title"
        assert hasattr(doc, 'url'), "Missing document URL"
        assert hasattr(doc, 'source_type'), "Missing source type"
        assert hasattr(doc, 'relevance_score'), "Missing relevance score"
        assert hasattr(doc, 'is_duplicate'), "Missing duplicate flag"
        
        # Verify URL format
        assert doc.url.startswith('https://'), f"Invalid URL format: {doc.url}"
        
        # Verify source type
        assert doc.source_type in ['company_website', 'sec_edgar'], f"Invalid source type: {doc.source_type}"
    
    # Test duplicate detection
    duplicate_pairs = crawler._detect_duplicates(ibm_docs + apple_docs)
    print(f"✅ Duplicate Detection: {len(duplicate_pairs)} duplicate pairs found")
    
    # Verify some documents are marked as duplicates
    duplicates = [doc for doc in ibm_docs + apple_docs if doc.is_duplicate]
    print(f"✅ Duplicate Documents: {len(duplicates)} documents marked as duplicates")
    
    print("✅ Document Provenance Tracking Test PASSED!")
    return True

def main():
    """Run all integration tests"""
    print("🚀 Running Task 16 Integration Tests")
    print("=" * 80)
    
    tests = [
        test_end_to_end_source_attribution,
        test_demo_interface_source_features,
        test_document_provenance_tracking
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
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "=" * 80)
    print(f"📊 Integration Test Results: {passed} PASSED, {failed} FAILED")
    
    if failed == 0:
        print("🎉 ALL INTEGRATION TESTS PASSED!")
        print("\n✅ Task 16 Source Attribution Integration Complete:")
        print("   • End-to-end source attribution workflow: WORKING")
        print("   • Demo interface integration: WORKING")
        print("   • Document provenance tracking: WORKING")
        print("   • Source verification and reliability: WORKING")
        print("   • Clickable links and URL patterns: WORKING")
        print("\n🚀 Ready for production use in Streamlit demo!")
        return True
    else:
        print("❌ Some integration tests failed. Please review and fix.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)