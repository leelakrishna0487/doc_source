#!/usr/bin/env python3
"""
Test script for PDF processing simulation functionality.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from components.crawling_simulator import CrawlingSimulator, DocumentInfo
from components.financial_extractor import FinancialExtractor
from components.context_processor import ContextProcessor, CrawlingStrategy

def test_pdf_processing():
    """Test the PDF processing simulation."""
    print("Testing PDF Processing Simulation")
    print("=" * 50)
    
    # Initialize components
    simulator = CrawlingSimulator()
    extractor = FinancialExtractor()
    
    # Create a mock strategy for IBM
    strategy = CrawlingStrategy(
        target_sections=["investor-relations", "annual-reports"],
        document_types=["10-K", "annual-report"],
        max_pages=200,
        priority_keywords=["IBM", "financial", "annual"],
        url_patterns=["ibm.com"]
    )
    
    # Discover documents
    print("1. Discovering documents...")
    documents = simulator.discover_documents(strategy, "IBM")
    print(f"   Found {len(documents)} documents")
    
    for doc in documents:
        print(f"   - {doc.title} ({doc.file_size})")
    
    # Simulate PDF processing
    print("\n2. Processing PDFs...")
    
    def progress_callback(message, progress, details):
        print(f"   [{progress:3d}%] {message}")
        if details.get("phase") == "completed":
            print(f"         Pages: {details.get('pages')}, Tables: {details.get('tables')}, Time: {details.get('extraction_time'):.1f}s")
    
    processed_docs = simulator.simulate_pdf_download_and_processing(documents, progress_callback)
    
    # Generate PDF metrics
    print("\n3. PDF Processing Metrics:")
    pdf_metrics = simulator.generate_pdf_processing_metrics(processed_docs)
    print(f"   Total PDFs: {pdf_metrics.total_pdfs}")
    print(f"   Downloaded: {pdf_metrics.pdfs_downloaded}")
    print(f"   Processed: {pdf_metrics.pdfs_processed}")
    print(f"   Total Pages: {pdf_metrics.total_pages_processed}")
    print(f"   Total Tables: {pdf_metrics.total_tables_found}")
    print(f"   Total Time: {pdf_metrics.total_extraction_time}s")
    print(f"   Avg Time/Page: {pdf_metrics.average_processing_time_per_page}s")
    print(f"   Success Rate: {pdf_metrics.success_rate}%")
    
    # Test financial extraction integration
    print("\n4. Financial Data Extraction:")
    for doc in processed_docs[:1]:  # Test with first document
        if doc.pages and doc.tables_found:
            doc_info = {
                "title": doc.title,
                "url": doc.url,
                "file_size": doc.file_size,
                "pages": doc.pages,
                "tables_found": doc.tables_found,
                "extraction_time": doc.extraction_time
            }
            
            result = extractor.extract_from_pdf_processing("IBM", "financial data", doc_info)
            
            if result:
                print(f"   Company: {result.company}")
                print(f"   Source: {result.document_source}")
                print(f"   Metadata Pages: {result.metadata.page_count}")
                print(f"   Metadata Tables: {result.metadata.table_count}")
                if hasattr(result.metadata, 'processing_time_seconds'):
                    print(f"   Processing Time: {result.metadata.processing_time_seconds}s")
                print(f"   Confidence: {result.confidence_scores.get('overall', 0.0)}")
                
                if result.balance_sheet:
                    print(f"   Balance Sheet: Available")
                if result.income_statement:
                    print(f"   Income Statement: Available")
                if result.cash_flow_statement:
                    print(f"   Cash Flow: Available")
            else:
                print("   No financial data extracted")
    
    print("\n✅ PDF Processing Test Completed Successfully!")

if __name__ == "__main__":
    test_pdf_processing()