"""
Smart Crawling Simulator

Simulates intelligent contextual crawling with realistic progress and timing.
Discovers relevant financial documents based on context analysis.
"""

from dataclasses import dataclass
from typing import List, Dict, Optional, Callable, Any
from datetime import datetime
import time
import random

@dataclass
class DocumentInfo:
    """Information about a discovered document"""
    title: str
    url: str
    document_type: str
    file_size: str
    relevance_score: float
    is_duplicate: bool = False
    duplicate_of: Optional[str] = None
    pages: Optional[int] = None
    tables_found: Optional[int] = None
    extraction_time: Optional[float] = None
    download_status: str = "pending"  # pending, downloading, completed, failed
    source_type: str = "company_website"  # company_website, sec_edgar, other
    duplicate_confidence: Optional[float] = None
    content_hash: Optional[str] = None
    formatting_differences: Optional[List[str]] = None

@dataclass
class PDFProcessingMetrics:
    """Metrics for PDF processing operations"""
    total_pdfs: int
    pdfs_downloaded: int
    pdfs_processed: int
    total_pages_processed: int
    total_tables_found: int
    total_extraction_time: float
    average_processing_time_per_page: float
    success_rate: float

@dataclass
class DuplicationAnalysis:
    """Analysis of document duplication"""
    duplicate_pairs: List[Dict[str, any]]
    total_duplicates_found: int
    deduplication_confidence: float
    content_similarity_scores: Dict[str, float]
    formatting_differences: Dict[str, List[str]]

@dataclass
class CrawlStatistics:
    """Statistics from crawling operations"""
    pages_crawled: int
    documents_found: int
    relevant_documents: int
    processing_time: float
    urls_processed: List[str]
    duplicate_documents: int
    pdf_metrics: Optional[PDFProcessingMetrics] = None
    duplication_analysis: Optional[DuplicationAnalysis] = None

@dataclass
class CrawlResults:
    """Complete results from crawling operations"""
    pages_crawled: int
    documents_found: int
    relevant_documents: List[DocumentInfo]
    crawl_time: float
    urls_processed: List[str]
    statistics: CrawlStatistics

class CrawlingSimulator:
    """Simulates intelligent contextual crawling"""
    
    def __init__(self):
        """Initialize the crawling simulator"""
        self.company_data = {
            "IBM": {
                "base_pages": 180,
                "documents": 28,
                "relevant_docs": 3,
                "processing_time": 45.2,
                "investor_url": "https://www.ibm.com/investor"
            },
            "APPLE": {
                "base_pages": 220,
                "documents": 35,
                "relevant_docs": 4,
                "processing_time": 52.8,
                "investor_url": "https://investor.apple.com"
            },
            "UNKNOWN": {
                "base_pages": 150,
                "documents": 20,
                "relevant_docs": 2,
                "processing_time": 38.5,
                "investor_url": "https://example.com/investor"
            }
        }
    
    def simulate_crawl(self, strategy, progress_callback=None, context_analysis=None) -> CrawlResults:
        """
        Simulate contextual crawling with realistic progress
        
        Args:
            strategy: CrawlingStrategy from context processor
            progress_callback: Optional callback for progress updates
            context_analysis: Optional ContextAnalysis for context-specific adaptations
            
        Returns:
            CrawlResults with crawling results
        """
        start_time = time.time()
        
        # Determine company from strategy
        company = self._extract_company_from_strategy(strategy)
        company_info = self.company_data.get(company, self.company_data["UNKNOWN"])
        
        # Simulate crawling phases
        phases = [
            ("Initializing crawler", 0.1),
            ("Discovering entry points", 0.2),
            ("Crawling investor relations", 0.4),
            ("Scanning financial sections", 0.6),
            ("Processing document links", 0.8),
            ("Finalizing results", 1.0)
        ]
        
        urls_processed = []
        
        for i, (phase_name, progress) in enumerate(phases):
            if progress_callback:
                # Enhanced progress details
                phase_details = {
                    "phase": "crawling",
                    "elapsed_time": time.time() - start_time,
                    "pages_crawled": int(progress * company_info["base_pages"]),
                    "urls_processed": urls_processed,
                    "documents_found": int(progress * company_info["documents"])
                }
                progress_callback(phase_name, int(progress * 100), phase_details)
            
            # Realistic processing time based on phase
            if i == 0:  # Initialization
                time.sleep(random.uniform(0.5, 1.0))
            elif i == 1:  # Discovery
                time.sleep(random.uniform(1.0, 2.0))
            elif i == 2:  # Main crawling (longest phase)
                time.sleep(random.uniform(8.0, 12.0))
            elif i == 3:  # Document scanning
                time.sleep(random.uniform(3.0, 5.0))
            elif i == 4:  # Link processing
                time.sleep(random.uniform(2.0, 4.0))
            else:  # Finalization
                time.sleep(random.uniform(0.5, 1.0))
            
            # Add URLs based on progress
            if progress >= 0.2:
                new_urls = self._generate_urls(strategy, company, int(progress * 10))
                urls_processed.extend(new_urls)
        
        # Generate discovered documents with context-specific adaptations
        relevant_documents = self.discover_documents(strategy, company, context_analysis)
        
        # Simulate PDF processing if progress callback is provided
        if progress_callback:
            progress_callback("Starting PDF processing...", 85, {"phase": "pdf_start"})
            
            relevant_documents = self.simulate_pdf_download_and_processing(
                relevant_documents, progress_callback
            )
        
        # Calculate final statistics
        crawl_time = time.time() - start_time
        statistics = self.generate_crawl_stats(company_info, crawl_time, urls_processed, relevant_documents)
        
        # Add PDF processing metrics
        statistics.pdf_metrics = self.generate_pdf_processing_metrics(relevant_documents)
        
        return CrawlResults(
            pages_crawled=statistics.pages_crawled,
            documents_found=statistics.documents_found,
            relevant_documents=relevant_documents,
            crawl_time=crawl_time,
            urls_processed=urls_processed,
            statistics=statistics
        )
    
    def discover_documents(self, strategy, company: str, context_analysis=None) -> List[DocumentInfo]:
        """
        Discover relevant financial documents based on strategy and context
        
        Args:
            strategy: CrawlingStrategy
            company: Company identifier
            context_analysis: Optional ContextAnalysis for context-specific filtering
            
        Returns:
            List of discovered DocumentInfo objects
        """
        documents = []
        
        # Get company-specific document templates
        if company == "IBM":
            documents = self._get_ibm_documents()
        elif company == "APPLE":
            documents = self._get_apple_documents()
        else:
            documents = self._get_generic_documents(company)
        
        # Filter documents based on strategy and context
        filtered_docs = []
        for doc in documents:
            relevance = self._calculate_relevance(doc, strategy, context_analysis)
            if relevance > 0.6:  # Only include highly relevant documents
                doc.relevance_score = relevance
                filtered_docs.append(doc)
        
        # Add sophisticated duplicate detection
        duplicate_pairs = self._detect_duplicates(filtered_docs)
        
        return sorted(filtered_docs, key=lambda x: x.relevance_score, reverse=True)
    
    def simulate_pdf_download_and_processing(
        self, 
        documents: List[DocumentInfo], 
        progress_callback: Optional[Callable[[str, int, Dict], None]] = None
    ) -> List[DocumentInfo]:
        """
        Simulate PDF download and processing with realistic metrics.
        
        Args:
            documents: List of discovered documents
            progress_callback: Optional callback for progress updates
            
        Returns:
            Updated list of documents with processing metrics
        """
        pdf_documents = [doc for doc in documents if doc.document_type in ["Annual Report", "10-K", "Quarterly Report"]]
        
        if not pdf_documents:
            return documents
        
        total_pdfs = len(pdf_documents)
        processed_pdfs = 0
        
        for i, doc in enumerate(pdf_documents):
            # Simulate download phase with realistic timing
            doc.download_status = "downloading"
            if progress_callback:
                progress_callback(
                    f"Downloading {doc.title}...", 
                    int((i / total_pdfs) * 40),  # First 40% for downloads
                    {
                        "phase": "download", 
                        "document": doc.title,
                        "elapsed_time": time.time() - start_time if 'start_time' in locals() else 0
                    }
                )
            
            # Simulate realistic download time based on file size
            download_time = self._calculate_download_time(doc.file_size)
            # Use progressive sleep for better UX
            download_steps = max(1, int(download_time * 2))  # 2 steps per second
            for step in range(download_steps):
                time.sleep(min(download_time / download_steps, 0.5))
                if progress_callback and step % 2 == 0:  # Update every other step
                    step_progress = int((i / total_pdfs) * 40 + (step / download_steps) * (40 / total_pdfs))
                    progress_callback(
                        f"Downloading {doc.title}... ({step_progress}%)",
                        step_progress,
                        {"phase": "download", "document": doc.title}
                    )
            
            doc.download_status = "completed"
            
            # Simulate PDF processing phase with detailed progress
            if progress_callback:
                progress_callback(
                    f"Processing {doc.title}...", 
                    int(40 + (i / total_pdfs) * 40),  # Next 40% for processing
                    {"phase": "processing", "document": doc.title}
                )
            
            # Generate realistic processing metrics
            processing_metrics = self._generate_pdf_processing_metrics(doc)
            doc.pages = processing_metrics["pages"]
            doc.tables_found = processing_metrics["tables"]
            doc.extraction_time = processing_metrics["extraction_time"]
            
            # Simulate processing with page-by-page updates
            processing_time = min(processing_metrics["extraction_time"], 4.0)  # Cap at 4 seconds for demo
            processing_steps = max(1, int(processing_time * 3))  # 3 steps per second
            
            for step in range(processing_steps):
                time.sleep(processing_time / processing_steps)
                if progress_callback and step % 3 == 0:  # Update every third step
                    pages_processed = int((step / processing_steps) * doc.pages)
                    tables_found = int((step / processing_steps) * doc.tables_found)
                    step_progress = int(40 + (i / total_pdfs) * 40 + (step / processing_steps) * (40 / total_pdfs))
                    
                    progress_callback(
                        f"Processing {doc.title}... (Page {pages_processed}/{doc.pages})",
                        step_progress,
                        {
                            "phase": "processing",
                            "document": doc.title,
                            "pages_processed": pages_processed,
                            "tables_found": tables_found
                        }
                    )
            
            processed_pdfs += 1
            
            # Show completion with detailed metrics
            if progress_callback:
                completion_progress = int(80 + ((i + 1) / total_pdfs) * 20)  # Final 20% for completion
                progress_callback(
                    f"Completed {doc.title}", 
                    completion_progress,
                    {
                        "phase": "completed",
                        "document": doc.title,
                        "pages": doc.pages,
                        "tables": doc.tables_found,
                        "extraction_time": doc.extraction_time,
                        "performance_metrics": {
                            "processing_speed": doc.pages / doc.extraction_time if doc.extraction_time > 0 else 0,
                            "tables_per_page": doc.tables_found / doc.pages if doc.pages > 0 else 0,
                            "efficiency_score": min(1.0, doc.tables_found / (doc.pages * 0.3))  # Assume 30% of pages have tables
                        }
                    }
                )
        
        return documents
    
    def _calculate_download_time(self, file_size: str) -> float:
        """Calculate realistic download time based on file size."""
        # Extract size in MB
        size_str = file_size.replace(" MB", "").replace(" KB", "")
        try:
            if "KB" in file_size:
                size_mb = float(size_str) / 1024
            else:
                size_mb = float(size_str)
        except ValueError:
            size_mb = 2.0  # Default to 2MB
        
        # Simulate download at ~10 Mbps (realistic business connection)
        download_time = (size_mb * 8) / 10  # Convert MB to Mb and divide by speed
        return max(0.5, download_time)  # Minimum 0.5 seconds
    
    def _generate_pdf_processing_metrics(self, document: DocumentInfo) -> Dict[str, any]:
        """Generate realistic PDF processing metrics for a document."""
        # Base metrics on document type and company
        if "IBM" in document.title:
            if "Annual Report" in document.document_type:
                base_pages = 156
                base_tables = 45
                base_time = 23.4
            elif "10-K" in document.document_type:
                base_pages = 142
                base_tables = 38
                base_time = 19.8
            else:  # Quarterly
                base_pages = 45
                base_tables = 12
                base_time = 6.2
        elif "Apple" in document.title:
            if "Annual Report" in document.document_type:
                base_pages = 164
                base_tables = 52
                base_time = 28.1
            elif "10-K" in document.document_type:
                base_pages = 178
                base_tables = 48
                base_time = 31.2
            else:  # Quarterly
                base_pages = 52
                base_tables = 15
                base_time = 8.7
        else:  # Generic company
            base_pages = 120
            base_tables = 30
            base_time = 18.5
        
        # Add realistic variation
        pages = base_pages + random.randint(-10, 15)
        tables = base_tables + random.randint(-5, 8)
        extraction_time = base_time + random.uniform(-3.0, 5.0)
        
        return {
            "pages": max(1, pages),
            "tables": max(0, tables),
            "extraction_time": max(1.0, extraction_time)
        }
    
    def generate_pdf_processing_metrics(self, documents: List[DocumentInfo]) -> PDFProcessingMetrics:
        """
        Generate comprehensive PDF processing metrics.
        
        Args:
            documents: List of processed documents
            
        Returns:
            PDFProcessingMetrics with aggregated statistics
        """
        pdf_documents = [doc for doc in documents if doc.document_type in ["Annual Report", "10-K", "Quarterly Report"]]
        
        if not pdf_documents:
            return PDFProcessingMetrics(
                total_pdfs=0,
                pdfs_downloaded=0,
                pdfs_processed=0,
                total_pages_processed=0,
                total_tables_found=0,
                total_extraction_time=0.0,
                average_processing_time_per_page=0.0,
                success_rate=0.0
            )
        
        total_pdfs = len(pdf_documents)
        pdfs_downloaded = sum(1 for doc in pdf_documents if doc.download_status == "completed")
        pdfs_processed = sum(1 for doc in pdf_documents if doc.pages is not None)
        total_pages = sum(doc.pages or 0 for doc in pdf_documents)
        total_tables = sum(doc.tables_found or 0 for doc in pdf_documents)
        total_time = sum(doc.extraction_time or 0.0 for doc in pdf_documents)
        
        avg_time_per_page = total_time / total_pages if total_pages > 0 else 0.0
        success_rate = (pdfs_processed / total_pdfs) * 100 if total_pdfs > 0 else 0.0
        
        return PDFProcessingMetrics(
            total_pdfs=total_pdfs,
            pdfs_downloaded=pdfs_downloaded,
            pdfs_processed=pdfs_processed,
            total_pages_processed=total_pages,
            total_tables_found=total_tables,
            total_extraction_time=round(total_time, 2),
            average_processing_time_per_page=round(avg_time_per_page, 3),
            success_rate=round(success_rate, 1)
        )

    def generate_crawl_stats(self, company_info: Dict, crawl_time: float, urls: List[str], documents: List[DocumentInfo] = None) -> CrawlStatistics:
        """
        Generate realistic crawling statistics
        
        Args:
            company_info: Company-specific information
            crawl_time: Actual crawling time
            urls: List of processed URLs
            documents: List of discovered documents for duplication analysis
            
        Returns:
            CrawlStatistics with metrics
        """
        # Add some randomness to make it realistic
        pages_variation = random.randint(-20, 30)
        docs_variation = random.randint(-5, 8)
        
        # Generate duplication analysis if documents provided
        duplication_analysis = None
        duplicate_count = 0
        
        if documents:
            duplicate_pairs = self._detect_duplicates(documents)
            duplicate_count = sum(1 for doc in documents if doc.is_duplicate)
            
            # Calculate content similarity scores
            content_similarity_scores = {}
            formatting_differences = {}
            
            for pair in duplicate_pairs:
                pair_key = f"{pair['primary_document']['title']} vs {pair['duplicate_document']['title']}"
                content_similarity_scores[pair_key] = pair['content_similarity']
                formatting_differences[pair_key] = pair['formatting_differences']
            
            # Calculate overall deduplication confidence
            if duplicate_pairs:
                avg_confidence = sum(pair['confidence'] for pair in duplicate_pairs) / len(duplicate_pairs)
            else:
                avg_confidence = 0.0
            
            duplication_analysis = DuplicationAnalysis(
                duplicate_pairs=duplicate_pairs,
                total_duplicates_found=duplicate_count,
                deduplication_confidence=round(avg_confidence, 3),
                content_similarity_scores=content_similarity_scores,
                formatting_differences=formatting_differences
            )
        else:
            duplicate_count = random.randint(1, 3)
        
        return CrawlStatistics(
            pages_crawled=company_info["base_pages"] + pages_variation,
            documents_found=company_info["documents"] + docs_variation,
            relevant_documents=company_info["relevant_docs"],
            processing_time=crawl_time,
            urls_processed=urls,
            duplicate_documents=duplicate_count,
            pdf_metrics=None,  # Will be populated after PDF processing
            duplication_analysis=duplication_analysis
        )
    
    def _extract_company_from_strategy(self, strategy) -> str:
        """Extract company from crawling strategy"""
        # Look for company indicators in priority keywords
        for keyword in strategy.priority_keywords:
            if keyword.upper() in self.company_data:
                return keyword.upper()
        
        # Check URL patterns
        if hasattr(strategy, 'url_patterns'):
            for pattern in strategy.url_patterns:
                if "ibm.com" in pattern.lower():
                    return "IBM"
                elif "apple.com" in pattern.lower():
                    return "APPLE"
        
        return "UNKNOWN"
    
    def _generate_urls(self, strategy, company: str, count: int) -> List[str]:
        """Generate realistic URLs for crawling operations"""
        urls = []
        
        if company == "IBM":
            base_urls = [
                "https://www.ibm.com/investor",
                "https://www.ibm.com/investor/financial-information",
                "https://www.ibm.com/investor/annual-reports",
                "https://www.ibm.com/investor/quarterly-results"
            ]
        elif company == "APPLE":
            base_urls = [
                "https://investor.apple.com",
                "https://investor.apple.com/investor-relations",
                "https://investor.apple.com/sec-filings",
                "https://investor.apple.com/quarterly-results"
            ]
        else:
            base_urls = [
                "https://example.com/investor",
                "https://example.com/financial-reports",
                "https://example.com/annual-reports"
            ]
        
        # Add variations
        for i in range(min(count, len(base_urls))):
            urls.append(base_urls[i])
        
        return urls
    
    def get_source_attribution(self, company: str) -> Dict[str, Any]:
        """
        Get comprehensive source attribution and provenance information.
        
        Args:
            company: Company identifier
            
        Returns:
            Dictionary with source attribution details
        """
        if company == "IBM":
            return {
                "primary_source": {
                    "name": "IBM Investor Relations",
                    "url": "https://www.ibm.com/investor/services/annual-report",
                    "description": "Official IBM investor relations portal with annual reports and financial filings",
                    "verification_status": "✅ Verified Official Source",
                    "last_updated": "2024-12-31",
                    "document_types": ["Annual Reports", "10-K Filings", "Quarterly Reports", "Earnings Releases"]
                },
                "secondary_sources": [
                    {
                        "name": "SEC EDGAR Database",
                        "url": "https://www.sec.gov/edgar/browse/?CIK=51143",
                        "description": "SEC's official database for IBM filings (CIK: 51143)",
                        "verification_status": "✅ Government Source",
                        "document_types": ["10-K", "10-Q", "8-K", "Proxy Statements"]
                    }
                ],
                "url_patterns": [
                    "https://www.ibm.com/investor/*",
                    "https://www.ibm.com/investor/services/*",
                    "https://www.ibm.com/investor/earnings/*",
                    "https://www.sec.gov/Archives/edgar/data/51143/*"
                ],
                "document_verification": {
                    "digital_signatures": "Present on SEC filings",
                    "checksum_verification": "Available for PDF documents",
                    "source_cross_reference": "Company website matches SEC filings"
                }
            }
        elif company == "APPLE":
            return {
                "primary_source": {
                    "name": "Apple Investor Relations",
                    "url": "https://investor.apple.com/investor-relations/default.aspx",
                    "description": "Official Apple investor relations site with comprehensive financial information",
                    "verification_status": "✅ Verified Official Source",
                    "last_updated": "2024-12-31",
                    "document_types": ["Annual Reports", "10-K Filings", "Quarterly Reports", "Earnings Releases", "Proxy Statements"]
                },
                "secondary_sources": [
                    {
                        "name": "SEC EDGAR Database",
                        "url": "https://www.sec.gov/edgar/browse/?CIK=320193",
                        "description": "SEC's official database for Apple filings (CIK: 320193)",
                        "verification_status": "✅ Government Source",
                        "document_types": ["10-K", "10-Q", "8-K", "Proxy Statements"]
                    }
                ],
                "url_patterns": [
                    "https://investor.apple.com/*",
                    "https://investor.apple.com/investor-relations/*",
                    "https://investor.apple.com/sec-filings/*",
                    "https://investor.apple.com/earnings/*",
                    "https://www.sec.gov/Archives/edgar/data/320193/*"
                ],
                "document_verification": {
                    "digital_signatures": "Present on SEC filings",
                    "checksum_verification": "Available for PDF documents",
                    "source_cross_reference": "Company website matches SEC filings"
                }
            }
        else:
            return {
                "primary_source": {
                    "name": f"{company} Investor Relations",
                    "url": f"https://example.com/investor",
                    "description": f"Official {company} investor relations portal",
                    "verification_status": "⚠️ Generic Source",
                    "last_updated": "2024-12-31",
                    "document_types": ["Annual Reports", "Financial Statements"]
                },
                "secondary_sources": [],
                "url_patterns": [
                    f"https://example.com/investor/*",
                    f"https://example.com/financials/*"
                ],
                "document_verification": {
                    "digital_signatures": "Not available",
                    "checksum_verification": "Not available",
                    "source_cross_reference": "Limited verification"
                }
            }
    
    def _get_ibm_documents(self) -> List[DocumentInfo]:
        """Get IBM-specific document templates with proper source attribution"""
        return [
            # Company website version - IBM Investor Relations
            DocumentInfo(
                title="IBM Annual Report 2024",
                url="https://www.ibm.com/investor/services/annual-report",
                document_type="Annual Report",
                file_size="2.4 MB",
                relevance_score=0.95,
                pages=156,
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="company_website",
                content_hash="hash_ibm_annual_2024"
            ),
            # SEC EDGAR version (same content, different formatting)
            DocumentInfo(
                title="IBM Corporation Form 10-K Annual Report 2024",
                url="https://www.sec.gov/Archives/edgar/data/51143/000005114324000012/ibm-20231231.htm",
                document_type="Annual Report",
                file_size="2.6 MB",  # Slightly different due to SEC formatting
                relevance_score=0.93,
                pages=164,  # More pages due to SEC formatting requirements
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="sec_edgar",
                content_hash="hash_ibm_annual_2024"  # Same content hash
            ),
            # 10-K specific filing
            DocumentInfo(
                title="IBM 10-K Filing 2024",
                url="https://www.sec.gov/Archives/edgar/data/51143/000005114324000012/ibm-10k-2024.htm",
                document_type="10-K",
                file_size="1.8 MB",
                relevance_score=0.92,
                pages=142,
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="sec_edgar"
            ),
            # Quarterly report - company website
            DocumentInfo(
                title="IBM Q4 2024 Earnings Report",
                url="https://www.ibm.com/investor/att/pdf/IBM-Q4-2024-Earnings.pdf",
                document_type="Quarterly Report",
                file_size="1.2 MB",
                relevance_score=0.88,
                pages=45,
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="company_website",
                content_hash="hash_ibm_q4_2024"
            ),
            # Same quarterly report from SEC
            DocumentInfo(
                title="IBM Corporation Form 10-Q Q4 2024",
                url="https://www.sec.gov/Archives/edgar/data/51143/000005114324000045/ibm-q4-2024.htm",
                document_type="Quarterly Report",
                file_size="1.4 MB",  # Slightly larger due to SEC formatting
                relevance_score=0.86,
                pages=52,  # More pages due to additional SEC disclosures
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="sec_edgar",
                content_hash="hash_ibm_q4_2024"  # Same content hash
            )
        ]
    
    def _get_apple_documents(self) -> List[DocumentInfo]:
        """Get Apple-specific document templates with proper source attribution"""
        return [
            # Company website annual report - Apple Investor Relations
            DocumentInfo(
                title="Apple Annual Report 2024",
                url="https://investor.apple.com/investor-relations/default.aspx",
                document_type="Annual Report",
                file_size="2.8 MB",
                relevance_score=0.89,
                pages=164,
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="company_website",
                content_hash="hash_apple_annual_2024"
            ),
            # SEC EDGAR 10-K (same content as annual report)
            DocumentInfo(
                title="Apple Inc. Form 10-K Annual Report 2024",
                url="https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240930.htm",
                document_type="10-K",
                file_size="3.1 MB",  # Larger due to SEC formatting
                relevance_score=0.96,
                pages=178,  # More pages due to SEC requirements
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="sec_edgar",
                content_hash="hash_apple_annual_2024"  # Same content hash
            ),
            # Company website quarterly report
            DocumentInfo(
                title="Apple Q4 2024 Earnings Results",
                url="https://investor.apple.com/investor-relations/default.aspx",
                document_type="Quarterly Report",
                file_size="1.5 MB",
                relevance_score=0.91,
                pages=52,
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="company_website",
                content_hash="hash_apple_q4_2024"
            ),
            # SEC EDGAR 10-Q (same content as quarterly)
            DocumentInfo(
                title="Apple Inc. Form 10-Q Q4 2024",
                url="https://www.sec.gov/Archives/edgar/data/320193/000032019324000156/aapl-q4-2024.htm",
                document_type="10-Q",
                file_size="1.7 MB",  # Slightly larger
                relevance_score=0.88,
                pages=58,  # More pages due to SEC disclosures
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="sec_edgar",
                content_hash="hash_apple_q4_2024"  # Same content hash
            ),
            # Unique proxy statement
            DocumentInfo(
                title="Apple Proxy Statement 2024",
                url="https://investor.apple.com/sec-filings/proxy-statements/default.aspx",
                document_type="Proxy Statement",
                file_size="1.9 MB",
                relevance_score=0.75,
                pages=98,
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="company_website"
            )
        ]
    
    def _get_generic_documents(self, company: str) -> List[DocumentInfo]:
        """Get generic document templates for unknown companies"""
        return [
            DocumentInfo(
                title=f"{company} Annual Report 2024",
                url=f"https://example.com/reports/{company.lower()}-annual-2024.pdf",
                document_type="Annual Report",
                file_size="2.0 MB",
                relevance_score=0.85,
                pages=120,
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="company_website"
            ),
            DocumentInfo(
                title=f"{company} Financial Statements 2024",
                url=f"https://example.com/financials/{company.lower()}-2024.pdf",
                document_type="Financial Statements",
                file_size="1.5 MB",
                relevance_score=0.82,
                pages=85,
                tables_found=None,
                extraction_time=None,
                download_status="pending",
                source_type="company_website"
            )
        ]
    
    def _calculate_relevance(self, document: DocumentInfo, strategy, context_analysis=None) -> float:
        """Calculate document relevance based on strategy and context"""
        relevance = 0.5  # Base relevance
        
        # Check document type match
        if document.document_type.lower().replace(" ", "-") in [dt.lower() for dt in strategy.document_types]:
            relevance += 0.3
        
        # Check keyword match in title
        title_lower = document.title.lower()
        keyword_matches = sum(1 for keyword in strategy.priority_keywords if keyword.lower() in title_lower)
        relevance += min(keyword_matches * 0.1, 0.2)
        
        # Context-specific relevance adjustments
        if context_analysis:
            # Intent-based adjustments
            if hasattr(context_analysis, 'intent'):
                intent_value = context_analysis.intent.value if hasattr(context_analysis.intent, 'value') else str(context_analysis.intent)
                if intent_value == "quarterly_earnings" and "quarterly" in title_lower:
                    relevance += 0.15
                elif intent_value == "annual_report" and ("annual" in title_lower or "10-k" in title_lower):
                    relevance += 0.15
                elif intent_value == "financial_data" and any(term in title_lower for term in ["financial", "statement", "report"]):
                    relevance += 0.1
            
            # Time period relevance
            if hasattr(context_analysis, 'time_period'):
                if context_analysis.time_period in title_lower:
                    relevance += 0.1
                elif context_analysis.time_period == "latest" and "2024" in title_lower:
                    relevance += 0.1
        
        return min(relevance, 1.0)
    
    def _detect_duplicates(self, documents: List[DocumentInfo]):
        """
        Sophisticated duplicate detection comparing SEC EDGAR and company website documents.
        Shows subtle differences while identifying same content.
        """
        duplicate_pairs = []
        
        for i, doc1 in enumerate(documents):
            for j, doc2 in enumerate(documents[i+1:], i+1):
                # Check for content-based duplicates using content hash
                if (doc1.content_hash and doc2.content_hash and 
                    doc1.content_hash == doc2.content_hash):
                    
                    # Calculate confidence score for duplicate detection
                    confidence = self._calculate_duplicate_confidence(doc1, doc2)
                    
                    # Generate formatting differences
                    differences = self._generate_formatting_differences(doc1, doc2)
                    
                    # Mark the document with lower relevance as duplicate
                    if doc1.relevance_score >= doc2.relevance_score:
                        doc2.is_duplicate = True
                        doc2.duplicate_of = doc1.title
                        doc2.duplicate_confidence = confidence
                        doc2.formatting_differences = differences
                        primary_doc, duplicate_doc = doc1, doc2
                    else:
                        doc1.is_duplicate = True
                        doc1.duplicate_of = doc2.title
                        doc1.duplicate_confidence = confidence
                        doc1.formatting_differences = differences
                        primary_doc, duplicate_doc = doc2, doc1
                    
                    # Store duplicate pair information for analysis
                    duplicate_pairs.append({
                        "primary_document": {
                            "title": primary_doc.title,
                            "source": primary_doc.source_type,
                            "pages": primary_doc.pages,
                            "file_size": primary_doc.file_size,
                            "url": primary_doc.url
                        },
                        "duplicate_document": {
                            "title": duplicate_doc.title,
                            "source": duplicate_doc.source_type,
                            "pages": duplicate_doc.pages,
                            "file_size": duplicate_doc.file_size,
                            "url": duplicate_doc.url
                        },
                        "confidence": confidence,
                        "content_similarity": 0.98,  # High similarity for same content hash
                        "formatting_differences": differences,
                        "reason": f"Same content found on {primary_doc.source_type} and {duplicate_doc.source_type}"
                    })
        
        return duplicate_pairs
    
    def _calculate_duplicate_confidence(self, doc1: DocumentInfo, doc2: DocumentInfo) -> float:
        """
        Calculate confidence score for duplicate detection.
        
        Args:
            doc1: First document
            doc2: Second document
            
        Returns:
            Confidence score between 0.0 and 1.0
        """
        confidence = 0.0
        
        # Same content hash gives high base confidence
        if doc1.content_hash == doc2.content_hash:
            confidence += 0.6
        
        # Title similarity
        title_similarity = self._calculate_similarity(doc1.title, doc2.title)
        confidence += title_similarity * 0.2
        
        # Document type compatibility
        if self._are_document_types_compatible(doc1.document_type, doc2.document_type):
            confidence += 0.15
        
        # Source type diversity (SEC vs company website is expected)
        if doc1.source_type != doc2.source_type:
            confidence += 0.05  # Different sources but same content is strong indicator
        
        return min(confidence, 1.0)
    
    def _are_document_types_compatible(self, type1: str, type2: str) -> bool:
        """Check if document types are compatible for duplication"""
        compatible_pairs = [
            ("Annual Report", "10-K"),
            ("Quarterly Report", "10-Q"),
            ("Annual Report", "Annual Report"),
            ("10-K", "10-K"),
            ("10-Q", "10-Q"),
            ("Quarterly Report", "Quarterly Report")
        ]
        
        return (type1, type2) in compatible_pairs or (type2, type1) in compatible_pairs
    
    def _generate_formatting_differences(self, doc1: DocumentInfo, doc2: DocumentInfo) -> List[str]:
        """
        Generate realistic formatting differences between SEC and company website documents.
        
        Args:
            doc1: First document
            doc2: Second document
            
        Returns:
            List of formatting differences
        """
        differences = []
        
        # Determine which is SEC and which is company website
        sec_doc = doc1 if doc1.source_type == "sec_edgar" else doc2
        company_doc = doc1 if doc1.source_type == "company_website" else doc2
        
        if sec_doc.source_type == "sec_edgar" and company_doc.source_type == "company_website":
            # Page count differences
            if sec_doc.pages and company_doc.pages and sec_doc.pages != company_doc.pages:
                differences.append(f"Page count: SEC version has {sec_doc.pages} pages vs {company_doc.pages} pages in company version")
            
            # File size differences
            differences.append(f"File size: SEC version ({sec_doc.file_size}) vs company version ({company_doc.file_size})")
            
            # SEC-specific formatting
            differences.append("SEC version includes additional regulatory headers and footers")
            differences.append("SEC version uses standardized EDGAR formatting with fixed-width fonts")
            differences.append("Company version has branded headers, logos, and custom styling")
            
            # Content organization differences
            if "10-K" in sec_doc.document_type or "Annual Report" in sec_doc.document_type:
                differences.append("SEC version includes detailed risk factors section with standardized formatting")
                differences.append("Company version emphasizes business highlights and strategic initiatives")
            
            if "10-Q" in sec_doc.document_type or "Quarterly Report" in sec_doc.document_type:
                differences.append("SEC version includes mandatory quarterly disclosures in standardized format")
                differences.append("Company version focuses on earnings highlights and forward-looking statements")
            
            # Technical differences
            differences.append("SEC version uses XBRL tagging for financial data")
            differences.append("Company version optimized for investor presentation and readability")
        
        return differences
    
    def create_visual_comparison(self, duplicate_pairs: List[Dict[str, any]]) -> Dict[str, any]:
        """
        Create visual comparison data showing why documents are considered duplicates.
        
        Args:
            duplicate_pairs: List of duplicate document pairs
            
        Returns:
            Dictionary with visual comparison data
        """
        if not duplicate_pairs:
            return {"message": "No duplicate documents found"}
        
        comparison_data = {
            "summary": {
                "total_pairs": len(duplicate_pairs),
                "avg_confidence": round(sum(pair['confidence'] for pair in duplicate_pairs) / len(duplicate_pairs), 3),
                "sources_compared": list(set([pair['primary_document']['source'] for pair in duplicate_pairs] + 
                                           [pair['duplicate_document']['source'] for pair in duplicate_pairs]))
            },
            "detailed_comparisons": []
        }
        
        for i, pair in enumerate(duplicate_pairs, 1):
            primary = pair['primary_document']
            duplicate = pair['duplicate_document']
            
            comparison = {
                "pair_id": i,
                "primary_document": {
                    "title": primary['title'],
                    "source": primary['source'],
                    "pages": primary['pages'],
                    "file_size": primary['file_size'],
                    "url_domain": self._extract_domain(primary['url'])
                },
                "duplicate_document": {
                    "title": duplicate['title'],
                    "source": duplicate['source'],
                    "pages": duplicate['pages'],
                    "file_size": duplicate['file_size'],
                    "url_domain": self._extract_domain(duplicate['url'])
                },
                "similarity_metrics": {
                    "content_similarity": pair['content_similarity'],
                    "confidence_score": pair['confidence'],
                    "title_similarity": self._calculate_similarity(primary['title'], duplicate['title'])
                },
                "key_differences": {
                    "page_count_diff": abs((primary['pages'] or 0) - (duplicate['pages'] or 0)),
                    "source_type_diff": primary['source'] != duplicate['source'],
                    "formatting_differences": pair['formatting_differences'][:3]  # Show top 3 differences
                },
                "duplicate_reason": pair['reason'],
                "recommendation": self._generate_duplicate_recommendation(pair)
            }
            
            comparison_data["detailed_comparisons"].append(comparison)
        
        return comparison_data
    
    def demonstrate_deduplication(self, documents: List[DocumentInfo]) -> Dict[str, any]:
        """
        Create a comprehensive deduplication demonstration.
        
        Args:
            documents: List of discovered documents
            
        Returns:
            Dictionary with complete deduplication demonstration data
        """
        # Get duplicate pairs
        duplicate_pairs = self._detect_duplicates(documents)
        
        # Create visual comparison
        visual_comparison = self.create_visual_comparison(duplicate_pairs)
        
        # Generate summary statistics
        total_documents = len(documents)
        duplicate_documents = sum(1 for doc in documents if doc.is_duplicate)
        unique_documents = total_documents - duplicate_documents
        
        # Categorize by source type
        source_breakdown = {}
        for doc in documents:
            source = doc.source_type
            if source not in source_breakdown:
                source_breakdown[source] = {"total": 0, "duplicates": 0}
            source_breakdown[source]["total"] += 1
            if doc.is_duplicate:
                source_breakdown[source]["duplicates"] += 1
        
        # Create demonstration data
        demonstration = {
            "overview": {
                "total_documents_found": total_documents,
                "unique_documents": unique_documents,
                "duplicate_documents": duplicate_documents,
                "deduplication_rate": round((duplicate_documents / total_documents) * 100, 1) if total_documents > 0 else 0,
                "sources_analyzed": list(source_breakdown.keys())
            },
            "source_analysis": source_breakdown,
            "duplicate_detection_results": {
                "pairs_found": len(duplicate_pairs),
                "detection_method": "Content hash comparison with formatting analysis",
                "confidence_threshold": 0.7,
                "avg_confidence": round(sum(pair['confidence'] for pair in duplicate_pairs) / len(duplicate_pairs), 3) if duplicate_pairs else 0
            },
            "visual_comparison": visual_comparison,
            "key_insights": self._generate_deduplication_insights(documents, duplicate_pairs),
            "recommendations": self._generate_deduplication_recommendations(documents, duplicate_pairs)
        }
        
        return demonstration
    
    def _generate_deduplication_insights(self, documents: List[DocumentInfo], duplicate_pairs: List[Dict]) -> List[str]:
        """Generate key insights from deduplication analysis"""
        insights = []
        
        if not duplicate_pairs:
            insights.append("No duplicate documents detected - all sources provide unique content")
            return insights
        
        # Analyze source patterns
        sec_vs_company = sum(1 for pair in duplicate_pairs 
                           if (pair['primary_document']['source'] == 'sec_edgar' and 
                               pair['duplicate_document']['source'] == 'company_website') or
                              (pair['primary_document']['source'] == 'company_website' and 
                               pair['duplicate_document']['source'] == 'sec_edgar'))
        
        if sec_vs_company > 0:
            insights.append(f"Found {sec_vs_company} cases where SEC EDGAR and company website contain the same financial data")
            insights.append("SEC versions typically have more pages due to regulatory formatting requirements")
            insights.append("Company versions are optimized for investor presentation and readability")
        
        # Analyze confidence scores
        high_confidence = sum(1 for pair in duplicate_pairs if pair['confidence'] > 0.9)
        if high_confidence > 0:
            insights.append(f"{high_confidence} duplicate pairs detected with >90% confidence")
        
        # Analyze formatting differences
        common_differences = []
        for pair in duplicate_pairs:
            common_differences.extend(pair['formatting_differences'])
        
        if "page count" in str(common_differences).lower():
            insights.append("Page count differences are common due to SEC formatting standards")
        
        if "xbrl" in str(common_differences).lower():
            insights.append("SEC versions include XBRL tagging for structured financial data")
        
        return insights
    
    def _generate_deduplication_recommendations(self, documents: List[DocumentInfo], duplicate_pairs: List[Dict]) -> List[str]:
        """Generate recommendations for handling duplicates"""
        recommendations = []
        
        if not duplicate_pairs:
            recommendations.append("Continue monitoring for duplicate content across sources")
            recommendations.append("Implement content fingerprinting for future duplicate detection")
            return recommendations
        
        recommendations.append("Use company website versions for stakeholder presentations")
        recommendations.append("Use SEC EDGAR versions for regulatory compliance and detailed analysis")
        recommendations.append("Implement automated deduplication in production crawling pipeline")
        recommendations.append("Consider content hash comparison for efficient duplicate detection")
        
        # Source-specific recommendations
        sec_duplicates = sum(1 for pair in duplicate_pairs 
                           if pair['primary_document']['source'] == 'sec_edgar' or 
                              pair['duplicate_document']['source'] == 'sec_edgar')
        
        if sec_duplicates > 0:
            recommendations.append("Prioritize SEC filings for accuracy, company versions for readability")
            recommendations.append("Extract XBRL data from SEC versions for structured financial analysis")
        
        return recommendations
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL for display purposes"""
        if "sec.gov" in url:
            return "SEC EDGAR"
        elif "ibm.com" in url:
            return "IBM.com"
        elif "apple.com" in url:
            return "Apple.com"
        else:
            return "Unknown"
    
    def _generate_duplicate_recommendation(self, pair: Dict[str, any]) -> str:
        """Generate recommendation for handling duplicate documents"""
        primary_source = pair['primary_document']['source']
        duplicate_source = pair['duplicate_document']['source']
        confidence = pair['confidence']
        
        if confidence > 0.9:
            if primary_source == "company_website" and duplicate_source == "sec_edgar":
                return "Use company website version for presentation, SEC version for regulatory compliance"
            elif primary_source == "sec_edgar" and duplicate_source == "company_website":
                return "Use SEC version for accuracy, company version for stakeholder communication"
            else:
                return "Documents are highly similar - use the more recent or authoritative version"
        elif confidence > 0.7:
            return "Documents likely contain same core content with formatting differences"
        else:
            return "Documents may be related but contain different information"
    
    def _calculate_similarity(self, title1: str, title2: str) -> float:
        """Calculate similarity between two document titles"""
        words1 = set(title1.lower().split())
        words2 = set(title2.lower().split())
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0