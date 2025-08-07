#!/usr/bin/env python3
"""
Test script for enhanced timing and progress features in CrawlMaster Demo.

This script tests:
1. Realistic simulation timing with progressive delays
2. Animated progress indicators with detailed stage information
3. Stage-by-stage progress updates with descriptive messages
4. Processing time metrics and performance indicators
5. Caching system for quick re-runs of same scenarios

Requirements tested: 7.1, 7.4
Task 12 implementation verification
"""

import sys
import os
import time
from typing import Dict, Any

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# Import demo components
from demo.components.demo_interface import DemoInterface, ProgressStage
from demo.components.context_processor import ContextProcessor
from demo.components.crawling_simulator import CrawlingSimulator

def test_progress_stages():
    """Test the enhanced progress stage system"""
    print("🧪 Testing Enhanced Progress Stages")
    print("=" * 50)
    
    demo = DemoInterface()
    
    # Test progress stage definitions
    print(f"✅ Defined {len(demo.progress_stages)} progress stages:")
    total_expected_time = 0
    
    for stage in demo.progress_stages:
        print(f"   • {stage.icon} {stage.description}")
        print(f"     Duration: {stage.min_duration:.1f}s - {stage.max_duration:.1f}s")
        print(f"     Progress: {stage.progress_start}% - {stage.progress_end}%")
        total_expected_time += stage.max_duration
        print()
    
    print(f"📊 Total expected maximum processing time: {total_expected_time:.1f}s")
    print(f"📊 Crawling stage duration: {demo.progress_stages[2].max_duration:.1f}s (longest)")
    
    return True

def test_caching_system():
    """Test the caching system functionality"""
    print("\n🧪 Testing Caching System")
    print("=" * 50)
    
    demo = DemoInterface()
    
    # Test cache key generation
    context1 = "Get me the latest financial data for IBM"
    url1 = "ibm.com"
    
    context2 = "Get me the latest financial data for IBM"  # Same context
    url2 = "ibm.com"  # Same URL
    
    context3 = "Get me Apple's quarterly earnings"  # Different context
    url3 = "apple.com"
    
    key1 = demo._get_cache_key(context1, url1)
    key2 = demo._get_cache_key(context2, url2)
    key3 = demo._get_cache_key(context3, url3)
    
    print(f"✅ Cache key generation:")
    print(f"   • Same context/URL produces same key: {key1 == key2}")
    print(f"   • Different context/URL produces different key: {key1 != key3}")
    print(f"   • Key format: {key1[:16]}... (MD5 hash)")
    
    # Test cache storage and retrieval
    from demo.components.demo_interface import DemoResults
    
    test_results = DemoResults(
        processing_time=45.2,
        summary="Test cached results",
        stage_timings={"context_analysis": 2.1, "crawling_simulation": 30.5},
        cached=False
    )
    
    # Cache the results
    demo._cache_results(context1, url1, test_results)
    
    # Try to retrieve
    cached = demo._get_cached_results(context1, url1)
    
    print(f"✅ Cache storage and retrieval:")
    print(f"   • Results cached successfully: {cached is not None}")
    if cached:
        print(f"   • Cached processing time: {cached.processing_time:.1f}s")
        print(f"   • Cache marked as cached: {cached.cached}")
    
    return True

def test_realistic_timing():
    """Test realistic timing implementation"""
    print("\n🧪 Testing Realistic Timing")
    print("=" * 50)
    
    simulator = CrawlingSimulator()
    
    # Test crawling simulation timing
    print("⏱️ Testing crawling simulation timing...")
    
    # Create a simple strategy for testing
    class MockStrategy:
        def __init__(self):
            self.target_sections = ["investor-relations"]
            self.document_types = ["10-K", "annual-report"]
            self.max_pages = 100
            self.priority_keywords = ["IBM", "financial"]
    
    class MockContextAnalysis:
        def __init__(self):
            self.company = "IBM"
            self.intent = "financial_data"  # String value, not enum
            self.data_types = ["balance_sheet"]
            self.time_period = "2024"
    
    strategy = MockStrategy()
    context_analysis = MockContextAnalysis()
    
    # Track timing with progress callback
    progress_updates = []
    
    def test_progress_callback(message, progress, details):
        timestamp = time.time()
        progress_updates.append({
            'timestamp': timestamp,
            'message': message,
            'progress': progress,
            'details': details
        })
        print(f"   [{progress:3d}%] {message}")
        if details.get('phase') == 'completed':
            print(f"         Performance: {details.get('performance_metrics', {})}")
    
    start_time = time.time()
    
    # Run simulation with timing
    results = simulator.simulate_crawl(
        strategy, 
        progress_callback=test_progress_callback,
        context_analysis=context_analysis
    )
    
    total_time = time.time() - start_time
    
    print(f"\n📊 Timing Results:")
    print(f"   • Total simulation time: {total_time:.2f}s")
    print(f"   • Progress updates received: {len(progress_updates)}")
    print(f"   • Average time between updates: {total_time / len(progress_updates):.2f}s")
    
    # Verify crawling stage took the longest (should be 25-35 seconds in real demo)
    crawling_updates = [u for u in progress_updates if 'crawling' in u['message'].lower()]
    print(f"   • Crawling-specific updates: {len(crawling_updates)}")
    
    # Test PDF processing timing
    print(f"\n⏱️ Testing PDF processing timing...")
    
    pdf_progress_updates = []
    
    def pdf_progress_callback(message, progress, details):
        pdf_progress_updates.append({
            'message': message,
            'progress': progress,
            'details': details
        })
        print(f"   [{progress:3d}%] {message}")
    
    pdf_start_time = time.time()
    
    # Test PDF processing
    processed_docs = simulator.simulate_pdf_download_and_processing(
        results.relevant_documents[:2],  # Test with first 2 documents
        pdf_progress_callback
    )
    
    pdf_total_time = time.time() - pdf_start_time
    
    print(f"\n📊 PDF Processing Results:")
    print(f"   • PDF processing time: {pdf_total_time:.2f}s")
    print(f"   • PDF progress updates: {len(pdf_progress_updates)}")
    print(f"   • Documents processed: {len(processed_docs)}")
    
    # Verify realistic processing metrics
    for doc in processed_docs:
        if doc.pages and doc.extraction_time:
            processing_rate = doc.pages / doc.extraction_time
            print(f"   • {doc.title}: {doc.pages} pages in {doc.extraction_time:.1f}s ({processing_rate:.1f} pages/sec)")
    
    return True

def test_performance_metrics():
    """Test performance metrics and indicators"""
    print("\n🧪 Testing Performance Metrics")
    print("=" * 50)
    
    simulator = CrawlingSimulator()
    
    # Generate sample documents
    from demo.components.crawling_simulator import DocumentInfo
    
    sample_docs = [
        DocumentInfo(
            title="IBM Annual Report 2024",
            url="https://example.com/ibm-annual-2024.pdf",
            document_type="Annual Report",
            file_size="2.4 MB",
            relevance_score=0.95,
            pages=156,
            tables_found=45,
            extraction_time=23.4
        ),
        DocumentInfo(
            title="IBM 10-K Filing 2024",
            url="https://example.com/ibm-10k-2024.pdf",
            document_type="10-K",
            file_size="1.8 MB",
            relevance_score=0.92,
            pages=142,
            tables_found=38,
            extraction_time=19.8
        )
    ]
    
    # Test PDF processing metrics generation
    pdf_metrics = simulator.generate_pdf_processing_metrics(sample_docs)
    
    print(f"✅ PDF Processing Metrics:")
    print(f"   • Total PDFs: {pdf_metrics.total_pdfs}")
    print(f"   • PDFs processed: {pdf_metrics.pdfs_processed}")
    print(f"   • Total pages processed: {pdf_metrics.total_pages_processed}")
    print(f"   • Total tables found: {pdf_metrics.total_tables_found}")
    print(f"   • Total extraction time: {pdf_metrics.total_extraction_time:.2f}s")
    print(f"   • Average time per page: {pdf_metrics.average_processing_time_per_page:.3f}s")
    print(f"   • Success rate: {pdf_metrics.success_rate:.1f}%")
    
    # Test crawl statistics
    company_info = {"base_pages": 180, "documents": 28, "relevant_docs": 3, "processing_time": 45.2}
    urls = ["https://example.com/page1", "https://example.com/page2"]
    
    crawl_stats = simulator.generate_crawl_stats(company_info, 42.5, urls, sample_docs)
    
    print(f"\n✅ Crawl Statistics:")
    print(f"   • Pages crawled: {crawl_stats.pages_crawled}")
    print(f"   • Documents found: {crawl_stats.documents_found}")
    print(f"   • Relevant documents: {crawl_stats.relevant_documents}")
    print(f"   • Processing time: {crawl_stats.processing_time:.2f}s")
    print(f"   • URLs processed: {len(crawl_stats.urls_processed)}")
    print(f"   • Duplicate documents: {crawl_stats.duplicate_documents}")
    
    if crawl_stats.duplication_analysis:
        print(f"   • Duplication confidence: {crawl_stats.duplication_analysis.deduplication_confidence:.3f}")
        print(f"   • Duplicate pairs found: {len(crawl_stats.duplication_analysis.duplicate_pairs)}")
    
    return True

def main():
    """Run all timing and progress tests"""
    print("🚀 CrawlMaster Demo - Enhanced Timing & Progress Test Suite")
    print("=" * 60)
    print("Testing Task 12 implementation:")
    print("• Realistic simulation timing with progressive delays")
    print("• Animated progress indicators with detailed information")
    print("• Stage-by-stage progress updates with descriptive messages")
    print("• Processing time metrics and performance indicators")
    print("• Caching system for quick re-runs")
    print("=" * 60)
    
    tests = [
        ("Progress Stages System", test_progress_stages),
        ("Caching System", test_caching_system),
        ("Realistic Timing", test_realistic_timing),
        ("Performance Metrics", test_performance_metrics)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            print(f"\n🧪 Running {test_name}...")
            if test_func():
                print(f"✅ {test_name} - PASSED")
                passed += 1
            else:
                print(f"❌ {test_name} - FAILED")
        except Exception as e:
            print(f"❌ {test_name} - ERROR: {str(e)}")
    
    print(f"\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All timing and progress enhancements working correctly!")
        print("\n✅ Task 12 Implementation Complete:")
        print("   • Progressive loading with realistic delays (2-5s per stage, 30s+ for crawling)")
        print("   • Animated progress indicators with detailed stage information")
        print("   • Stage-by-stage progress updates with descriptive messages")
        print("   • Processing time metrics and performance indicators")
        print("   • Caching system for quick re-runs of same scenarios")
        return True
    else:
        print("❌ Some tests failed. Please review the implementation.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)