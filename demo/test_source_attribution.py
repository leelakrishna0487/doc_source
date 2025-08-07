#!/usr/bin/env python3
"""
Test script for source URL integration and attribution features.

This script tests the new source attribution functionality added for task 16.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from components.crawling_simulator import CrawlingSimulator
from components.results_presenter import ResultsPresenter
from components.financial_extractor import FinancialExtractor

def test_source_attribution():
    """Test source attribution functionality"""
    print("🧪 Testing Source Attribution Features")
    print("=" * 50)
    
    # Test crawling simulator source attribution
    crawler = CrawlingSimulator()
    
    # Test IBM source attribution
    print("\n📊 Testing IBM Source Attribution:")
    ibm_attribution = crawler.get_source_attribution("IBM")
    print(f"Primary Source: {ibm_attribution['primary_source']['name']}")
    print(f"URL: {ibm_attribution['primary_source']['url']}")
    print(f"Verification: {ibm_attribution['primary_source']['verification_status']}")
    print(f"URL Patterns: {len(ibm_attribution['url_patterns'])} patterns")
    print(f"Secondary Sources: {len(ibm_attribution['secondary_sources'])} sources")
    
    # Test Apple source attribution
    print("\n🍎 Testing Apple Source Attribution:")
    apple_attribution = crawler.get_source_attribution("APPLE")
    print(f"Primary Source: {apple_attribution['primary_source']['name']}")
    print(f"URL: {apple_attribution['primary_source']['url']}")
    print(f"Verification: {apple_attribution['primary_source']['verification_status']}")
    print(f"URL Patterns: {len(apple_attribution['url_patterns'])} patterns")
    print(f"Secondary Sources: {len(apple_attribution['secondary_sources'])} sources")
    
    # Test document discovery with proper URLs
    print("\n📄 Testing Document Discovery with Source URLs:")
    ibm_docs = crawler._get_ibm_documents()
    for doc in ibm_docs[:2]:  # Show first 2 documents
        print(f"Document: {doc.title}")
        print(f"URL: {doc.url}")
        print(f"Source Type: {doc.source_type}")
        print(f"Relevance: {doc.relevance_score:.1%}")
        print("---")
    
    # Test financial extractor with source attribution
    print("\n💰 Testing Financial Extractor Source Attribution:")
    extractor = FinancialExtractor()
    financial_data = extractor.extract_financial_data("ibm", "Get me IBM's latest financial data")
    
    if financial_data and financial_data.metadata:
        print(f"Document Title: {financial_data.metadata.document_title}")
        print(f"Document URL: {financial_data.metadata.document_url}")
        print(f"Filing Source: {financial_data.metadata.filing_source}")
        print(f"Company: {financial_data.metadata.company_name}")
        print(f"Ticker: {financial_data.metadata.company_ticker}")
    
    # Test results presenter source verification
    print("\n🔒 Testing Source Verification Summary:")
    presenter = ResultsPresenter()
    verification_summary = presenter.create_source_verification_summary(ibm_attribution)
    print("Verification summary generated successfully!")
    print(f"Summary length: {len(verification_summary)} characters")
    
    print("\n✅ All source attribution tests completed successfully!")

if __name__ == "__main__":
    test_source_attribution()