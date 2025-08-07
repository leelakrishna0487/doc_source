#!/usr/bin/env python3
"""
Full integration test for PDF processing with demo interface.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from components.crawling_simulator import CrawlingSimulator
from components.financial_extractor import FinancialExtractor
from components.context_processor import ContextProcessor
from components.results_presenter import ResultsPresenter

def test_full_pdf_integration():
    """Test the complete PDF processing integration."""
    print("🔍 CrawlMaster Demo - PDF Processing Integration Test")
    print("=" * 60)
    
    # Initialize components
    context_processor = ContextProcessor()
    simulator = CrawlingSimulator()
    extractor = FinancialExtractor()
    presenter = ResultsPresenter()
    
    # Test scenario
    user_input = "Get me IBM's latest financial data including balance sheet and income statement"
    base_url = "https://www.ibm.com"
    
    print(f"📝 User Input: {user_input}")
    print(f"🌐 Base URL: {base_url}")
    print()
    
    # Step 1: Process context
    print("1️⃣ Processing Context...")
    context_analysis = context_processor.parse_context(user_input)
    strategy = context_processor.determine_strategy(context_analysis, base_url)
    print(f"   ✅ Strategy created with {len(strategy.priority_keywords)} keywords")
    print(f"   📋 Document types: {', '.join(strategy.document_types)}")
    print()
    
    # Step 2: Simulate crawling with PDF processing
    print("2️⃣ Simulating Crawling with PDF Processing...")
    
    def progress_callback(message, progress, details):
        phase = details.get("phase", "crawling")
        if phase == "download":
            print(f"   📥 [{progress:3d}%] {message}")
        elif phase == "processing":
            print(f"   ⚙️  [{progress:3d}%] {message}")
        elif phase == "completed":
            pages = details.get("pages", 0)
            tables = details.get("tables", 0)
            time_taken = details.get("extraction_time", 0)
            print(f"   ✅ [{progress:3d}%] {message}")
            print(f"        📄 {pages} pages, 📊 {tables} tables, ⏱️  {time_taken:.1f}s")
        else:
            print(f"   🔄 [{progress:3d}%] {message}")
    
    results = simulator.simulate_crawl(strategy, progress_callback)
    print()
    
    # Step 3: Display PDF processing metrics
    print("3️⃣ PDF Processing Results:")
    if results.statistics.pdf_metrics:
        metrics = results.statistics.pdf_metrics
        print(f"   📊 Total PDFs: {metrics.total_pdfs}")
        print(f"   ✅ Successfully processed: {metrics.pdfs_processed}")
        print(f"   📄 Total pages processed: {metrics.total_pages_processed}")
        print(f"   📋 Total tables extracted: {metrics.total_tables_found}")
        print(f"   ⏱️  Total processing time: {metrics.total_extraction_time}s")
        print(f"   📈 Success rate: {metrics.success_rate}%")
        print(f"   ⚡ Avg time per page: {metrics.average_processing_time_per_page}s")
    print()
    
    # Step 4: Extract financial data from processed PDFs
    print("4️⃣ Financial Data Extraction:")
    for i, doc in enumerate(results.relevant_documents[:2]):  # Test first 2 documents
        if doc.pages and doc.tables_found:
            print(f"   📄 Document {i+1}: {doc.title}")
            
            doc_info = {
                "title": doc.title,
                "url": doc.url,
                "file_size": doc.file_size,
                "pages": doc.pages,
                "tables_found": doc.tables_found,
                "extraction_time": doc.extraction_time
            }
            
            result = extractor.extract_from_pdf_processing("IBM", user_input, doc_info)
            
            if result:
                print(f"      🏢 Company: {result.company}")
                print(f"      📊 Confidence: {result.confidence_scores.get('overall', 0.0):.1%}")
                print(f"      📄 Pages: {result.metadata.page_count}")
                print(f"      📋 Tables: {result.metadata.table_count}")
                print(f"      ⏱️  Processing: {result.metadata.processing_time_seconds:.1f}s")
                
                # Show available financial statements
                statements = []
                if result.balance_sheet:
                    statements.append("Balance Sheet")
                if result.income_statement:
                    statements.append("Income Statement")
                if result.cash_flow_statement:
                    statements.append("Cash Flow")
                
                print(f"      📈 Available: {', '.join(statements)}")
                
                # Show validation results
                if result.validation_results.is_valid:
                    print(f"      ✅ Validation: Passed")
                else:
                    print(f"      ⚠️  Validation: {len(result.validation_results.errors)} errors")
            print()
    
    # Step 5: Present results
    print("5️⃣ Results Summary:")
    presenter.display_crawling_metrics(results)
    presenter.display_document_table(results.relevant_documents)
    print()
    
    print("🎉 PDF Processing Integration Test Completed Successfully!")
    print("   This demonstrates the complete flow from context processing")
    print("   through PDF download simulation, content extraction, and")
    print("   financial data mapping with validation.")

if __name__ == "__main__":
    test_full_pdf_integration()