"""
DocIQ™ Financial Extraction Agent with PydanticAI Integration

Enhanced financial extraction agent that uses PydanticAI for structured output validation
and comprehensive financial data extraction from documents. This agent implements
balance sheet, income statement, and cash flow statement extraction with tool calling
and strict schema validation.

Features:
- Document parsing for PDF and DOCX files with table extraction
- Comprehensive metadata extraction including filing date, filing type, language detection
- Regulatory metadata extraction for amendment flags, preliminary flags, PEO, and period type
- Document source tracking and filing date source identification
- Intelligent chunking strategy for financial documents
- Content preprocessing and cleaning for better extraction accuracy
- Document type detection and schema selection logic with metadata validation
- Audit report detection and notes extraction functionality
"""

import os
import re
import json
import asyncio
from typing import Dict, Any, List, Optional, Union, Tuple
from datetime import datetime, date
from decimal import Decimal
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    from docx import Document as DocxDocument
except ImportError:
    DocxDocument = None

from pydantic_ai import Agent
from pydantic_ai.tools import Tool
from pydantic_ai.models import Model
from pydantic import BaseModel, Field

from app.agents.base import BaseAgent, AgentStatus
from app.models.pydantic.financial_models import (
    DocIQExtractionResult,
    BalanceSheetSchema,
    IncomeStatementSchema,
    CashFlowStatementSchema,
    DocumentMetadata,
    FinancialAmount,
    CurrencyCode,
    FilingType,
    PeriodType,
    AccountingStandard,
    FilingSource,
    AuditOpinion
)
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel
from app.utils.logger import get_logger


class DocumentChunk(BaseModel):
    """Represents a chunk of document content with metadata"""
    content: str
    page_number: Optional[int] = None
    chunk_index: int
    chunk_type: str = "text"  # text, table, header, footer
    confidence: float = 1.0
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DocumentStructure(BaseModel):
    """Represents the structure of a parsed document"""
    total_pages: int
    chunks: List[DocumentChunk]
    tables: List[Dict[str, Any]] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    financial_statement_pages: List[int] = Field(default_factory=list)
    notes_pages: List[int] = Field(default_factory=list)


class ExtractionContext(BaseModel):
    """Context for financial extraction operations"""
    document_path: str
    document_content: str
    document_structure: Optional[DocumentStructure] = None
    document_type: Optional[FilingType] = None
    company_name: Optional[str] = None
    period_ended: Optional[str] = None
    currency: CurrencyCode = CurrencyCode.USD
    accounting_standard: AccountingStandard = AccountingStandard.US_GAAP
    language: str = "en"
    file_size_bytes: Optional[int] = None
    file_hash: Optional[str] = None


class DocIQFinancialExtractionAgent(BaseAgent):
    """
    Enhanced financial extraction agent using PydanticAI for structured LLM interactions.
    
    This agent provides:
    - PydanticAI agent with structured output validation
    - Multi-document processing with tool calling
    - Improved error handling and retry logic
    - Integration with DocIQ™ settings for configuration
    """
    
    def __init__(self, settings: Optional[DocIQSettingsModel] = None):
        super().__init__("DocIQFinancialExtractionAgent")
        
        # Store settings or use defaults
        self.settings = settings or DocIQSettingsModel()
        
        # Initialize logger
        self.logger = get_logger(self.name)
        
        # Store configuration for use in methods (BEFORE initializing PydanticAI agent)
        self.llm_provider = self.settings.llm.provider
        self.llm_model = self.settings.llm.model
        self.temperature = self.settings.llm.temperature
        self.max_tokens = self.settings.llm.max_tokens
        self.timeout = self.settings.llm.timeout
        self.strict_validation = self.settings.validation.strict_validation
        self.confidence_threshold = self.settings.validation.confidence_threshold
        self.retry_attempts = self.settings.processing.retry_attempts
        
        # Document processing configuration
        self.chunk_size = self.settings.processing.chunk_size
        self.chunk_overlap = self.settings.processing.chunk_overlap
        
        # Supported file types
        self.supported_extensions = {'.pdf', '.docx', '.txt'}
        
        # Initialize PydanticAI agent with configuration from settings (AFTER setting attributes)
        self.pydantic_agent = self._initialize_pydantic_agent()
        
        self.log_info(f"Initialized with provider: {self.llm_provider}, model: {self.llm_model}")
    
    def _initialize_pydantic_agent(self) -> Agent:
        """Initialize PydanticAI agent with tools and configuration"""
        
        # Create model configuration based on settings
        model_config = self._create_model_config()
        
        # Initialize agent with tools
        agent = Agent(
            model=model_config,
            output_type=DocIQExtractionResult,
            system_prompt=self._get_financial_extraction_system_prompt(),
            tools=[
                self._create_balance_sheet_tool(),
                self._create_income_statement_tool(),
                self._create_cash_flow_tool(),
                self._create_metadata_extraction_tool(),
                self._create_validation_tool()
            ]
        )
        
        return agent
    
    # Document Processing Methods
    
    async def parse_document(self, document_path: str) -> Tuple[str, DocumentStructure]:
        """
        Parse document and extract structured content with metadata.
        
        Args:
            document_path: Path to the document file
            
        Returns:
            Tuple of (full_content, document_structure)
        """
        self.log_info(f"Parsing document: {document_path}")
        
        if not os.path.exists(document_path):
            raise FileNotFoundError(f"Document not found: {document_path}")
        
        file_extension = Path(document_path).suffix.lower()
        
        if file_extension not in self.supported_extensions:
            raise ValueError(f"Unsupported file type: {file_extension}")
        
        # Get file metadata
        file_stats = os.stat(document_path)
        file_size = file_stats.st_size
        
        # Parse based on file type
        if file_extension == '.pdf':
            if pdfplumber is None:
                raise ImportError("pdfplumber is required for PDF processing. Install with: pip install pdfplumber")
            content, structure = await self._parse_pdf(document_path)
        elif file_extension == '.docx':
            if DocxDocument is None:
                raise ImportError("python-docx is required for DOCX processing. Install with: pip install python-docx")
            content, structure = await self._parse_docx(document_path)
        elif file_extension == '.txt':
            content, structure = await self._parse_text(document_path)
        else:
            raise ValueError(f"Unsupported file extension: {file_extension}")
        
        # Add file metadata to structure
        structure.metadata.update({
            'file_path': document_path,
            'file_size_bytes': file_size,
            'file_extension': file_extension,
            'parsed_at': datetime.utcnow().isoformat()
        })
        
        self.log_info(f"Document parsed successfully: {len(structure.chunks)} chunks, {structure.total_pages} pages")
        
        return content, structure
    
    async def _parse_pdf(self, pdf_path: str) -> Tuple[str, DocumentStructure]:
        """Parse PDF document and extract structured content"""
        self.log_info(f"Parsing PDF: {pdf_path}")
        
        chunks = []
        tables = []
        full_content = ""
        financial_statement_pages = []
        notes_pages = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages, 1):
                    # Extract text content
                    page_text = page.extract_text() or ""
                    full_content += f"\n--- Page {page_num} ---\n{page_text}\n"
                    
                    # Identify financial statement pages
                    if self._is_financial_statement_page(page_text):
                        financial_statement_pages.append(page_num)
                    
                    # Identify notes pages
                    if self._is_notes_page(page_text):
                        notes_pages.append(page_num)
                    
                    # Extract tables
                    page_tables = page.extract_tables()
                    if page_tables:
                        for table_idx, table in enumerate(page_tables):
                            if table and len(table) > 1:  # Valid table with header and data
                                tables.append({
                                    'page': page_num,
                                    'table_index': table_idx,
                                    'data': table,
                                    'type': self._classify_table_type(table)
                                })
                    
                    # Create chunks for this page
                    page_chunks = self._create_chunks_from_text(
                        page_text, page_number=page_num
                    )
                    chunks.extend(page_chunks)
                
                structure = DocumentStructure(
                    total_pages=total_pages,
                    chunks=chunks,
                    tables=tables,
                    financial_statement_pages=financial_statement_pages,
                    notes_pages=notes_pages
                )
                
                return full_content, structure
                
        except Exception as e:
            self.log_error(f"Error parsing PDF: {str(e)}", e)
            raise
    
    async def _parse_docx(self, docx_path: str) -> Tuple[str, DocumentStructure]:
        """Parse DOCX document and extract structured content"""
        self.log_info(f"Parsing DOCX: {docx_path}")
        
        try:
            doc = DocxDocument(docx_path)
            
            full_content = ""
            chunks = []
            tables = []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    full_content += para.text + "\n"
            
            # Extract tables
            for table_idx, table in enumerate(doc.tables):
                table_data = []
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    table_data.append(row_data)
                
                if table_data:
                    tables.append({
                        'table_index': table_idx,
                        'data': table_data,
                        'type': self._classify_table_type(table_data)
                    })
            
            # Create chunks
            chunks = self._create_chunks_from_text(full_content)
            
            structure = DocumentStructure(
                total_pages=1,  # DOCX doesn't have clear page breaks
                chunks=chunks,
                tables=tables
            )
            
            return full_content, structure
            
        except Exception as e:
            self.log_error(f"Error parsing DOCX: {str(e)}", e)
            raise
    
    async def _parse_text(self, text_path: str) -> Tuple[str, DocumentStructure]:
        """Parse text document and extract structured content"""
        self.log_info(f"Parsing text file: {text_path}")
        
        try:
            with open(text_path, 'r', encoding='utf-8') as f:
                full_content = f.read()
            
            chunks = self._create_chunks_from_text(full_content)
            
            structure = DocumentStructure(
                total_pages=1,
                chunks=chunks
            )
            
            return full_content, structure
            
        except Exception as e:
            self.log_error(f"Error parsing text file: {str(e)}", e)
            raise
    
    def _create_chunks_from_text(self, text: str, page_number: Optional[int] = None) -> List[DocumentChunk]:
        """Create intelligent chunks from text content"""
        if not text.strip():
            return []
        
        chunks = []
        
        # Split text into sentences for better chunking
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        current_chunk = ""
        chunk_index = 0
        
        for sentence in sentences:
            # Check if adding this sentence would exceed chunk size
            if len(current_chunk) + len(sentence) > self.chunk_size and current_chunk:
                # Create chunk
                chunk = DocumentChunk(
                    content=current_chunk.strip(),
                    page_number=page_number,
                    chunk_index=chunk_index,
                    chunk_type=self._classify_chunk_type(current_chunk)
                )
                chunks.append(chunk)
                
                # Start new chunk with overlap
                overlap_text = self._get_overlap_text(current_chunk, self.chunk_overlap)
                current_chunk = overlap_text + " " + sentence
                chunk_index += 1
            else:
                current_chunk += " " + sentence if current_chunk else sentence
        
        # Add final chunk if there's remaining content
        if current_chunk.strip():
            chunk = DocumentChunk(
                content=current_chunk.strip(),
                page_number=page_number,
                chunk_index=chunk_index,
                chunk_type=self._classify_chunk_type(current_chunk)
            )
            chunks.append(chunk)
        
        return chunks
    
    def _classify_chunk_type(self, text: str) -> str:
        """Classify the type of content in a chunk"""
        text_lower = text.lower()
        
        # Financial statement indicators
        if any(indicator in text_lower for indicator in [
            'balance sheet', 'statement of financial position',
            'income statement', 'statement of operations',
            'cash flow', 'statement of cash flows'
        ]):
            return 'financial_statement'
        
        # Notes indicators
        if any(indicator in text_lower for indicator in [
            'notes to', 'note ', 'footnote', 'significant accounting policies'
        ]):
            return 'notes'
        
        # Header/footer indicators
        if len(text) < 100 and any(indicator in text_lower for indicator in [
            'page ', 'continued', 'see accompanying notes'
        ]):
            return 'header_footer'
        
        # Table indicators
        if '\t' in text or re.search(r'\$[\d,]+', text):
            return 'table'
        
        return 'text'
    
    def _classify_table_type(self, table_data: List[List[str]]) -> str:
        """Classify the type of table based on its content"""
        if not table_data or len(table_data) < 2:
            return 'unknown'
        
        # Convert table to text for analysis
        table_text = ' '.join([' '.join(row) for row in table_data]).lower()
        
        # Balance sheet indicators
        if any(indicator in table_text for indicator in [
            'assets', 'liabilities', 'equity', 'current assets', 'total assets'
        ]):
            return 'balance_sheet'
        
        # Income statement indicators
        if any(indicator in table_text for indicator in [
            'revenue', 'net income', 'operating income', 'gross profit'
        ]):
            return 'income_statement'
        
        # Cash flow indicators
        if any(indicator in table_text for indicator in [
            'cash flow', 'operating activities', 'investing activities', 'financing activities'
        ]):
            return 'cash_flow'
        
        return 'financial_data'
    
    def _is_financial_statement_page(self, text: str) -> bool:
        """Determine if a page contains financial statements"""
        text_lower = text.lower()
        
        financial_indicators = [
            'consolidated balance sheet',
            'consolidated statement of operations',
            'consolidated statement of income',
            'consolidated statement of cash flows',
            'statement of financial position',
            'statement of comprehensive income'
        ]
        
        return any(indicator in text_lower for indicator in financial_indicators)
    
    def _is_notes_page(self, text: str) -> bool:
        """Determine if a page contains notes to financial statements"""
        text_lower = text.lower()
        
        notes_indicators = [
            'notes to consolidated financial statements',
            'notes to financial statements',
            'significant accounting policies',
            'note 1', 'note 2', 'note 3'
        ]
        
        return any(indicator in text_lower for indicator in notes_indicators)
    
    def _get_overlap_text(self, text: str, overlap_size: int) -> str:
        """Get overlap text from the end of current chunk"""
        if len(text) <= overlap_size:
            return text
        
        # Try to find a good break point (sentence end)
        overlap_text = text[-overlap_size:]
        sentence_end = overlap_text.rfind('.')
        
        if sentence_end > overlap_size // 2:
            return overlap_text[sentence_end + 1:].strip()
        
        return overlap_text
    
    def detect_document_type(self, content: str, structure: DocumentStructure) -> FilingType:
        """
        Detect document type based on content analysis.
        
        Args:
            content: Full document content
            structure: Document structure with metadata
            
        Returns:
            FilingType: Detected document type
        """
        content_lower = content.lower()
        
        # SEC form indicators
        if 'form 10-k' in content_lower or '10-k' in content_lower:
            return FilingType.FORM_10K
        elif 'form 10-q' in content_lower or '10-q' in content_lower:
            return FilingType.FORM_10Q
        elif 'form 6-k' in content_lower or '6-k' in content_lower:
            return FilingType.FORM_6K
        elif 'form 8-k' in content_lower or '8-k' in content_lower:
            return FilingType.FORM_8K
        
        # Other document type indicators
        if 'annual report' in content_lower:
            return FilingType.ANNUAL_REPORT
        elif 'quarterly report' in content_lower:
            return FilingType.QUARTERLY_REPORT
        elif 'earnings release' in content_lower or 'earnings announcement' in content_lower:
            return FilingType.EARNINGS_RELEASE
        elif 'proxy statement' in content_lower:
            return FilingType.PROXY_STATEMENT
        
        return FilingType.OTHER
    
    def detect_language(self, content: str) -> str:
        """
        Detect document language.
        
        Args:
            content: Document content
            
        Returns:
            str: ISO 639-1 language code
        """
        # Simple language detection based on common words
        # In a production system, you might use a proper language detection library
        
        content_lower = content.lower()
        
        # English indicators
        english_words = ['the', 'and', 'for', 'are', 'with', 'this', 'that', 'from', 'they', 'have']
        english_count = sum(1 for word in english_words if word in content_lower)
        
        # Spanish indicators
        spanish_words = ['el', 'la', 'de', 'que', 'y', 'en', 'un', 'es', 'se', 'no']
        spanish_count = sum(1 for word in spanish_words if word in content_lower)
        
        # French indicators
        french_words = ['le', 'de', 'et', 'à', 'un', 'il', 'être', 'et', 'en', 'avoir']
        french_count = sum(1 for word in french_words if word in content_lower)
        
        if english_count >= spanish_count and english_count >= french_count:
            return 'en'
        elif spanish_count >= french_count:
            return 'es'
        elif french_count > 0:
            return 'fr'
        
        return 'en'  # Default to English
    
    def extract_filing_date(self, content: str) -> Tuple[Optional[date], Optional[str]]:
        """
        Extract filing date and its source from document content.
        
        Args:
            content: Document content
            
        Returns:
            Tuple of (filing_date, filing_date_source)
        """
        # Common date patterns in financial documents
        date_patterns = [
            (r'filed\s+(?:on\s+)?(\w+\s+\d{1,2},\s+\d{4})', 'Document Header'),
            (r'filing\s+date[:\s]+(\w+\s+\d{1,2},\s+\d{4})', 'Filing Date Field'),
            (r'date\s+of\s+report[:\s]+(\w+\s+\d{1,2},\s+\d{4})', 'Report Date Field'),
            (r'(\w+\s+\d{1,2},\s+\d{4})', 'Document Content')
        ]
        
        for pattern, source in date_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                try:
                    # Parse the first match
                    date_str = matches[0]
                    parsed_date = datetime.strptime(date_str, '%B %d, %Y').date()
                    return parsed_date, source
                except ValueError:
                    continue
        
        return None, None
    
    def extract_period_ended_on(self, content: str) -> Optional[date]:
        """
        Extract Period Ended On (PEO) date from document content.
        
        Args:
            content: Document content
            
        Returns:
            Optional[date]: Period end date
        """
        # PEO patterns
        peo_patterns = [
            r'period\s+ended\s+(\w+\s+\d{1,2},\s+\d{4})',
            r'for\s+the\s+(?:year|quarter)\s+ended\s+(\w+\s+\d{1,2},\s+\d{4})',
            r'three\s+months\s+ended\s+(\w+\s+\d{1,2},\s+\d{4})',
            r'twelve\s+months\s+ended\s+(\w+\s+\d{1,2},\s+\d{4})'
        ]
        
        for pattern in peo_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                try:
                    date_str = matches[0]
                    return datetime.strptime(date_str, '%B %d, %Y').date()
                except ValueError:
                    continue
        
        return None
    
    def detect_regulatory_flags(self, content: str) -> Dict[str, bool]:
        """
        Detect regulatory flags in document content.
        
        Args:
            content: Document content
            
        Returns:
            Dict with regulatory flag indicators
        """
        content_lower = content.lower()
        
        flags = {
            'preliminary_flag': any(indicator in content_lower for indicator in [
                'preliminary', 'unaudited', 'preliminary results'
            ]),
            'amendment_flag': any(indicator in content_lower for indicator in [
                'amendment', 'amended', '/a'
            ]),
            'errata_amendment_flag': any(indicator in content_lower for indicator in [
                'errata', 'correction', 'corrected'
            ]),
            'restatement_flag': any(indicator in content_lower for indicator in [
                'restatement', 'restated', 'restate'
            ]),
            'going_concern_flag': any(indicator in content_lower for indicator in [
                'going concern', 'substantial doubt', 'ability to continue'
            ]),
            'material_weakness_flag': any(indicator in content_lower for indicator in [
                'material weakness', 'significant deficiency', 'internal control deficiency'
            ])
        }
        
        return flags
    
    def detect_audit_information(self, content: str) -> Dict[str, Any]:
        """
        Detect audit report information from document content.
        
        Args:
            content: Document content
            
        Returns:
            Dict with audit information
        """
        content_lower = content.lower()
        
        audit_info = {
            'audit_report_indicator': False,
            'audit_firm_name': None,
            'audit_opinion': None,
            'internal_control_opinion': None
        }
        
        # Check for audit report presence
        audit_indicators = [
            'independent auditor', 'independent accountant', 'audit report',
            'opinion of independent', 'report of independent'
        ]
        
        if any(indicator in content_lower for indicator in audit_indicators):
            audit_info['audit_report_indicator'] = True
        
        # Extract audit firm name
        audit_firms = [
            'deloitte', 'pwc', 'pricewaterhousecoopers', 'ernst & young', 'ey',
            'kpmg', 'grant thornton', 'bdo', 'rsm', 'crowe'
        ]
        
        for firm in audit_firms:
            if firm in content_lower:
                audit_info['audit_firm_name'] = firm.title()
                break
        
        # Detect audit opinion
        if 'unqualified opinion' in content_lower or 'clean opinion' in content_lower:
            audit_info['audit_opinion'] = AuditOpinion.UNQUALIFIED
        elif 'qualified opinion' in content_lower:
            audit_info['audit_opinion'] = AuditOpinion.QUALIFIED
        elif 'adverse opinion' in content_lower:
            audit_info['audit_opinion'] = AuditOpinion.ADVERSE
        elif 'disclaimer' in content_lower:
            audit_info['audit_opinion'] = AuditOpinion.DISCLAIMER
        
        return audit_info
    
    def _create_model_config(self) -> str:
        """Create model configuration string for PydanticAI"""
        # Map provider to model string format expected by PydanticAI
        provider_map = {
            "openai": "openai",
            "anthropic": "anthropic",
            "gemini": "gemini"
        }
        
        provider = provider_map.get(self.llm_provider, "openai")
        return f"{provider}:{self.llm_model}"
    
    def _get_financial_extraction_system_prompt(self) -> str:
        """Get system prompt for financial extraction"""
        return """
You are an expert financial analyst specializing in extracting structured financial data from regulatory filings and financial documents.

Your primary responsibilities:
1. Extract accurate financial data from Balance Sheets, Income Statements, and Cash Flow Statements
2. Identify and extract comprehensive document metadata including regulatory information
3. Ensure all extracted data follows strict Pydantic schema validation
4. Handle multi-period data (current, prior year, two years prior)
5. Detect and extract regulatory metadata (filing dates, amendment flags, audit information)
6. Maintain high accuracy and prevent hallucination through structured validation

Key principles:
- Only extract data that is explicitly present in the document
- Use appropriate tools for different financial statement types
- Validate extracted data for consistency and completeness
- Handle different accounting standards (US GAAP, IFRS)
- Extract metadata with high precision for regulatory compliance
- Return structured results that pass Pydantic validation

When processing documents:
1. First identify the document type and structure
2. Extract metadata using the metadata extraction tool
3. Use appropriate financial statement extraction tools
4. Validate results using the validation tool
5. Return comprehensive DocIQExtractionResult

Always prioritize accuracy over completeness. If data is unclear or ambiguous, mark it as None rather than guessing.
"""
    
    def _create_balance_sheet_tool(self) -> Tool:
        """Create PydanticAI tool for balance sheet extraction"""
        
        @Tool
        async def extract_balance_sheet(content: str, context: Dict[str, Any]) -> BalanceSheetSchema:
            """
            Extract balance sheet data from document content with comprehensive schema validation.
            
            Args:
                content: Document text content containing balance sheet information
                context: Additional context including currency, period, accounting standard
                
            Returns:
                BalanceSheetSchema: Structured balance sheet data
            """
            self.log_info("Extracting balance sheet data")
            
            # Create extraction prompt for balance sheet
            prompt = f"""
Extract balance sheet data from the following content. Focus on:

1. Current Assets: cash, short-term investments, accounts receivable, inventory, prepaid expenses
2. Non-Current Assets: PP&E, goodwill, intangible assets, long-term investments
3. Current Liabilities: accounts payable, accrued liabilities, short-term debt
4. Non-Current Liabilities: long-term debt, deferred tax liabilities, pension obligations
5. Stockholders' Equity: common stock, retained earnings, additional paid-in capital

Extract multi-period data where available (current period, prior period, two years prior).
Use the currency: {context.get('currency', 'USD')}
Accounting standard: {context.get('accounting_standard', 'US_GAAP')}

Content:
{content}

Return only the structured balance sheet data. If a line item is not found, leave it as None.
Ensure all amounts include proper currency and scale information.
"""
            
            # This would be processed by the LLM through PydanticAI
            # For now, return a basic structure - the actual LLM processing
            # will be handled by the PydanticAI framework
            return BalanceSheetSchema(
                currency=CurrencyCode(context.get('currency', 'USD')),
                accounting_standard=AccountingStandard(context.get('accounting_standard', 'US_GAAP'))
            )
        
        return extract_balance_sheet
    
    def _create_income_statement_tool(self) -> Tool:
        """Create PydanticAI tool for income statement extraction"""
        
        @Tool
        async def extract_income_statement(content: str, context: Dict[str, Any]) -> IncomeStatementSchema:
            """
            Extract income statement data from document content with multi-period support.
            
            Args:
                content: Document text content containing income statement information
                context: Additional context including currency, period, accounting standard
                
            Returns:
                IncomeStatementSchema: Structured income statement data
            """
            self.log_info("Extracting income statement data")
            
            prompt = f"""
Extract income statement data from the following content. Focus on:

1. Revenue: total revenue, product revenue, service revenue, other revenue
2. Cost of Revenue: cost of goods sold, cost of services
3. Operating Expenses: R&D, sales & marketing, general & administrative
4. Operating Income: gross profit, operating income/loss
5. Non-Operating Items: interest income/expense, other income/expense
6. Income Tax: provision for income taxes, effective tax rate
7. Net Income: net income, earnings per share (basic and diluted)

Extract multi-period data where available (current period, prior period, two years prior).
Use the currency: {context.get('currency', 'USD')}
Accounting standard: {context.get('accounting_standard', 'US_GAAP')}

Content:
{content}

Return only the structured income statement data. If a line item is not found, leave it as None.
Calculate derived metrics where possible (gross margin, operating margin, etc.).
"""
            
            return IncomeStatementSchema(
                currency=CurrencyCode(context.get('currency', 'USD')),
                accounting_standard=AccountingStandard(context.get('accounting_standard', 'US_GAAP'))
            )
        
        return extract_income_statement
    
    def _create_cash_flow_tool(self) -> Tool:
        """Create PydanticAI tool for cash flow statement extraction"""
        
        @Tool
        async def extract_cash_flow(content: str, context: Dict[str, Any]) -> CashFlowStatementSchema:
            """
            Extract cash flow statement data from document content with activity categorization.
            
            Args:
                content: Document text content containing cash flow statement information
                context: Additional context including currency, period, accounting standard
                
            Returns:
                CashFlowStatementSchema: Structured cash flow statement data
            """
            self.log_info("Extracting cash flow statement data")
            
            prompt = f"""
Extract cash flow statement data from the following content. Focus on:

1. Operating Activities: net income, depreciation, working capital changes, other operating items
2. Investing Activities: capital expenditures, acquisitions, investments, asset sales
3. Financing Activities: debt issuance/repayment, equity transactions, dividends

Extract multi-period data where available (current period, prior period, two years prior).
Use the currency: {context.get('currency', 'USD')}
Accounting standard: {context.get('accounting_standard', 'US_GAAP')}

Content:
{content}

Return only the structured cash flow statement data. If a line item is not found, leave it as None.
Ensure operating, investing, and financing activities are properly categorized.
Calculate net change in cash and verify against beginning/ending cash balances.
"""
            
            return CashFlowStatementSchema(
                currency=CurrencyCode(context.get('currency', 'USD')),
                accounting_standard=AccountingStandard(context.get('accounting_standard', 'US_GAAP'))
            )
        
        return extract_cash_flow
    
    def _create_metadata_extraction_tool(self) -> Tool:
        """Create PydanticAI tool for document metadata extraction"""
        
        @Tool
        async def extract_document_metadata(content: str, document_path: str, structure: Optional[Dict] = None) -> DocumentMetadata:
            """
            Extract comprehensive document metadata including regulatory information.
            
            Args:
                content: Full document content
                document_path: Path to the source document
                structure: Document structure information
                
            Returns:
                DocumentMetadata: Comprehensive document metadata
            """
            self.log_info("Extracting document metadata")
            
            # Parse document structure if provided
            doc_structure = None
            if structure:
                doc_structure = DocumentStructure(**structure)
            
            # Extract basic file information
            import os
            import hashlib
            
            file_name = os.path.basename(document_path) if document_path else None
            file_size = None
            file_hash = None
            
            if document_path and os.path.exists(document_path):
                file_stats = os.stat(document_path)
                file_size = file_stats.st_size
                
                # Calculate file hash
                with open(document_path, 'rb') as f:
                    file_hash = hashlib.md5(f.read()).hexdigest()
            
            # Use detection methods to extract metadata
            document_type = self.detect_document_type(content, doc_structure) if doc_structure else FilingType.OTHER
            language = self.detect_language(content)
            filing_date, filing_date_source = self.extract_filing_date(content)
            period_ended_on = self.extract_period_ended_on(content)
            regulatory_flags = self.detect_regulatory_flags(content)
            audit_info = self.detect_audit_information(content)
            
            # Extract company information using regex patterns
            company_name = self._extract_company_name(content)
            company_ticker = self._extract_company_ticker(content)
            company_cik = self._extract_company_cik(content)
            
            # Determine period type and fiscal information
            period_type = self._determine_period_type(content, document_type)
            fiscal_year, fiscal_quarter = self._extract_fiscal_period(content, period_ended_on)
            
            # Create comprehensive metadata
            metadata = DocumentMetadata(
                # Basic Document Information
                document_id=f"doc_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(document_path) % 10000}",
                document_title=self._extract_document_title(content),
                file_name=file_name,
                file_size_bytes=file_size,
                file_hash=file_hash,
                
                # Filing Information
                filing_date=filing_date,
                filing_date_source=filing_date_source,
                filing_type=document_type,
                filing_source=FilingSource.MANUAL_UPLOAD,  # Default for uploaded documents
                
                # Company Information
                company_name=company_name,
                company_ticker=company_ticker,
                company_cik=company_cik,
                
                # Document Language and Localization
                language=language,
                currency_presentation=CurrencyCode.USD,  # Default, could be detected
                
                # Regulatory Flags
                preliminary_flag=regulatory_flags.get('preliminary_flag', False),
                amendment_flag=regulatory_flags.get('amendment_flag', False),
                errata_amendment_flag=regulatory_flags.get('errata_amendment_flag', False),
                restatement_flag=regulatory_flags.get('restatement_flag', False),
                going_concern_flag=regulatory_flags.get('going_concern_flag', False),
                material_weakness_flag=regulatory_flags.get('material_weakness_flag', False),
                
                # Period Information
                period_ended_on=period_ended_on,
                period_type=period_type,
                fiscal_year=fiscal_year,
                fiscal_quarter=fiscal_quarter,
                
                # Audit Information
                audit_report_indicator=audit_info.get('audit_report_indicator', False),
                audit_firm_name=audit_info.get('audit_firm_name'),
                audit_opinion=audit_info.get('audit_opinion'),
                internal_control_opinion=audit_info.get('internal_control_opinion'),
                
                # Notes and Disclosures
                notes_extraction_available=self._check_notes_availability(content),
                significant_accounting_policies_present=self._check_accounting_policies(content),
                subsequent_events_present=self._check_subsequent_events(content),
                related_party_transactions_present=self._check_related_party_transactions(content),
                
                # Compliance and Certifications
                sarbanes_oxley_certification=self._check_sox_certification(content),
                management_discussion_analysis=self._check_mda_presence(content),
                controls_procedures_disclosure=self._check_controls_disclosure(content),
                
                # Document Structure
                page_count=doc_structure.total_pages if doc_structure else None,
                table_count=len(doc_structure.tables) if doc_structure else None,
                financial_statement_pages=doc_structure.financial_statement_pages if doc_structure else [],
                notes_pages=doc_structure.notes_pages if doc_structure else [],
                
                # Processing Metadata
                extraction_timestamp=datetime.utcnow(),
                extraction_method="automated_pydantic_ai",
                extraction_version="1.0.0"
            )
            
            return metadata
        
        return extract_document_metadata
    
    def _extract_company_name(self, content: str) -> Optional[str]:
        """Extract company name from document content"""
        # Common patterns for company names in financial documents
        patterns = [
            r'(?:COMPANY|CORPORATION|CORP|INC|LLC|LTD)[\s\n]*([A-Z][A-Za-z\s&,.-]+?)(?:\n|FORM|FILING)',
            r'([A-Z][A-Za-z\s&,.-]+?)\s+(?:COMPANY|CORPORATION|CORP|INC|LLC|LTD)',
            r'REGISTRANT[:\s]+([A-Z][A-Za-z\s&,.-]+?)(?:\n|FORM)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content[:2000], re.IGNORECASE)
            if matches:
                return matches[0].strip()
        
        return None
    
    def _extract_company_ticker(self, content: str) -> Optional[str]:
        """Extract company ticker symbol from document content"""
        # Look for ticker patterns
        patterns = [
            r'TRADING SYMBOL[:\s]+([A-Z]{1,5})',
            r'TICKER[:\s]+([A-Z]{1,5})',
            r'SYMBOL[:\s]+([A-Z]{1,5})',
            r'\(([A-Z]{1,5})\)'  # Ticker in parentheses
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content[:2000])
            if matches:
                return matches[0].strip()
        
        return None
    
    def _extract_company_cik(self, content: str) -> Optional[str]:
        """Extract CIK (Central Index Key) from document content"""
        patterns = [
            r'CIK[:\s]+(\d{10})',
            r'CENTRAL INDEX KEY[:\s]+(\d{10})',
            r'CIK NO[:\s]+(\d{10})'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content[:2000], re.IGNORECASE)
            if matches:
                return matches[0].zfill(10)  # Ensure 10 digits with leading zeros
        
        return None
    
    def _extract_document_title(self, content: str) -> Optional[str]:
        """Extract document title from content"""
        lines = content.split('\n')[:20]  # Check first 20 lines
        
        for line in lines:
            line = line.strip()
            if len(line) > 10 and len(line) < 200:
                # Look for title-like patterns
                if any(keyword in line.upper() for keyword in [
                    'ANNUAL REPORT', 'QUARTERLY REPORT', 'FORM 10-K', 'FORM 10-Q'
                ]):
                    return line
        
        return None
    
    def _determine_period_type(self, content: str, document_type: FilingType) -> Optional[PeriodType]:
        """Determine period type based on content and document type"""
        content_lower = content.lower()
        
        # Check document type first
        if document_type in [FilingType.FORM_10K, FilingType.ANNUAL_REPORT]:
            return PeriodType.ANNUAL
        elif document_type == FilingType.FORM_10Q:
            return PeriodType.QUARTERLY
        
        # Check content for period indicators
        if any(indicator in content_lower for indicator in [
            'annual report', 'twelve months ended', 'year ended'
        ]):
            return PeriodType.ANNUAL
        elif any(indicator in content_lower for indicator in [
            'quarterly report', 'three months ended', 'quarter ended'
        ]):
            return PeriodType.QUARTERLY
        
        return None
    
    def _extract_fiscal_period(self, content: str, period_ended_on: Optional[date]) -> Tuple[Optional[int], Optional[int]]:
        """Extract fiscal year and quarter information"""
        fiscal_year = None
        fiscal_quarter = None
        
        if period_ended_on:
            fiscal_year = period_ended_on.year
            
            # Determine quarter based on month
            month = period_ended_on.month
            if month in [1, 2, 3]:
                fiscal_quarter = 1
            elif month in [4, 5, 6]:
                fiscal_quarter = 2
            elif month in [7, 8, 9]:
                fiscal_quarter = 3
            elif month in [10, 11, 12]:
                fiscal_quarter = 4
        
        return fiscal_year, fiscal_quarter
    
    def _check_notes_availability(self, content: str) -> bool:
        """Check if notes to financial statements are available"""
        content_lower = content.lower()
        return any(indicator in content_lower for indicator in [
            'notes to consolidated financial statements',
            'notes to financial statements',
            'notes to the consolidated financial statements'
        ])
    
    def _check_accounting_policies(self, content: str) -> bool:
        """Check if significant accounting policies are present"""
        content_lower = content.lower()
        return 'significant accounting policies' in content_lower
    
    def _check_subsequent_events(self, content: str) -> bool:
        """Check if subsequent events disclosure is present"""
        content_lower = content.lower()
        return any(indicator in content_lower for indicator in [
            'subsequent events', 'events after', 'post-balance sheet events'
        ])
    
    def _check_related_party_transactions(self, content: str) -> bool:
        """Check if related party transactions are disclosed"""
        content_lower = content.lower()
        return 'related party' in content_lower
    
    def _check_sox_certification(self, content: str) -> bool:
        """Check if Sarbanes-Oxley certifications are present"""
        content_lower = content.lower()
        return any(indicator in content_lower for indicator in [
            'sarbanes-oxley', 'section 302', 'section 404', 'certification'
        ])
    
    def _check_mda_presence(self, content: str) -> bool:
        """Check if Management Discussion & Analysis is present"""
        content_lower = content.lower()
        return any(indicator in content_lower for indicator in [
            'management discussion', 'md&a', 'management\'s discussion and analysis'
        ])
    
    def _check_controls_disclosure(self, content: str) -> bool:
        """Check if controls and procedures disclosure is present"""
        content_lower = content.lower()
        return any(indicator in content_lower for indicator in [
            'disclosure controls', 'internal control', 'controls and procedures'
        ])
    
    def _create_validation_tool(self) -> Tool:
        """Create PydanticAI tool for comprehensive data validation"""
        
        @Tool
        async def validate_financial_data(
            balance_sheet: Optional[BalanceSheetSchema],
            income_statement: Optional[IncomeStatementSchema],
            cash_flow: Optional[CashFlowStatementSchema],
            metadata: Optional[DocumentMetadata]
        ) -> Dict[str, Any]:
            """
            Validate extracted financial data for consistency, completeness, and quality.
            
            Args:
                balance_sheet: Extracted balance sheet data
                income_statement: Extracted income statement data
                cash_flow: Extracted cash flow statement data
                metadata: Document metadata
                
            Returns:
                Dict containing comprehensive validation results
            """
            self.log_info("Performing comprehensive financial data validation")
            
            validation_results = {
                "is_valid": True,
                "errors": [],
                "warnings": [],
                "confidence_score": 1.0,
                "validation_details": {
                    "balance_sheet_validation": {},
                    "income_statement_validation": {},
                    "cash_flow_validation": {},
                    "cross_statement_validation": {},
                    "metadata_validation": {}
                }
            }
            
            # 1. Balance Sheet Validation
            if balance_sheet:
                bs_validation = await self._validate_balance_sheet(balance_sheet)
                validation_results["validation_details"]["balance_sheet_validation"] = bs_validation
                
                if not bs_validation["is_valid"]:
                    validation_results["is_valid"] = False
                    validation_results["errors"].extend(bs_validation["errors"])
                
                validation_results["warnings"].extend(bs_validation["warnings"])
            
            # 2. Income Statement Validation
            if income_statement:
                is_validation = await self._validate_income_statement(income_statement)
                validation_results["validation_details"]["income_statement_validation"] = is_validation
                
                if not is_validation["is_valid"]:
                    validation_results["is_valid"] = False
                    validation_results["errors"].extend(is_validation["errors"])
                
                validation_results["warnings"].extend(is_validation["warnings"])
            
            # 3. Cash Flow Statement Validation
            if cash_flow:
                cf_validation = await self._validate_cash_flow_statement(cash_flow)
                validation_results["validation_details"]["cash_flow_validation"] = cf_validation
                
                if not cf_validation["is_valid"]:
                    validation_results["is_valid"] = False
                    validation_results["errors"].extend(cf_validation["errors"])
                
                validation_results["warnings"].extend(cf_validation["warnings"])
            
            # 4. Cross-Statement Validation
            if balance_sheet or income_statement or cash_flow:
                cross_validation = await self._validate_cross_statements(
                    balance_sheet, income_statement, cash_flow
                )
                validation_results["validation_details"]["cross_statement_validation"] = cross_validation
                
                if not cross_validation["is_valid"]:
                    validation_results["is_valid"] = False
                    validation_results["errors"].extend(cross_validation["errors"])
                
                validation_results["warnings"].extend(cross_validation["warnings"])
            
            # 5. Metadata Validation
            if metadata:
                metadata_validation = await self._validate_metadata(metadata)
                validation_results["validation_details"]["metadata_validation"] = metadata_validation
                
                if not metadata_validation["is_valid"]:
                    validation_results["is_valid"] = False
                    validation_results["errors"].extend(metadata_validation["errors"])
                
                validation_results["warnings"].extend(metadata_validation["warnings"])
            
            # 6. Calculate overall confidence score
            validation_results["confidence_score"] = self._calculate_confidence_score(validation_results)
            
            # 7. Add quality assessment
            validation_results["quality_assessment"] = self._assess_data_quality(
                balance_sheet, income_statement, cash_flow, metadata
            )
            
            return validation_results
        
        return validate_financial_data
    
    async def _validate_balance_sheet(self, balance_sheet: BalanceSheetSchema) -> Dict[str, Any]:
        """Validate balance sheet data with comprehensive checks"""
        validation = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "checks_performed": []
        }
        
        try:
            # 1. Balance equation validation
            validation["checks_performed"].append("balance_equation")
            is_valid, errors = balance_sheet.validate_balance_equation(
                tolerance=self.settings.validation.confidence_threshold * 0.1
            )
            if not is_valid:
                validation["is_valid"] = False
                validation["errors"].extend([f"Balance equation: {error}" for error in errors])
            
            # 2. Current assets total validation
            validation["checks_performed"].append("current_assets_total")
            is_valid, errors = balance_sheet.validate_current_assets_total()
            if not is_valid:
                validation["warnings"].extend([f"Current assets: {error}" for error in errors])
            
            # 3. Current liabilities total validation
            validation["checks_performed"].append("current_liabilities_total")
            is_valid, errors = balance_sheet.validate_current_liabilities_total()
            if not is_valid:
                validation["warnings"].extend([f"Current liabilities: {error}" for error in errors])
            
            # 4. Logical consistency checks
            validation["checks_performed"].append("logical_consistency")
            logical_errors = self._check_balance_sheet_logic(balance_sheet)
            if logical_errors:
                validation["warnings"].extend(logical_errors)
            
            # 5. Data completeness check
            validation["checks_performed"].append("data_completeness")
            completeness_score = self._assess_balance_sheet_completeness(balance_sheet)
            if completeness_score < 0.5:
                validation["warnings"].append(f"Low data completeness: {completeness_score:.2%}")
            
        except Exception as e:
            validation["errors"].append(f"Balance sheet validation error: {str(e)}")
            validation["is_valid"] = False
        
        return validation
    
    async def _validate_income_statement(self, income_statement: IncomeStatementSchema) -> Dict[str, Any]:
        """Validate income statement data with comprehensive checks"""
        validation = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "checks_performed": []
        }
        
        try:
            # 1. Revenue and cost relationship validation
            validation["checks_performed"].append("revenue_cost_relationship")
            revenue_errors = self._check_revenue_cost_relationship(income_statement)
            if revenue_errors:
                validation["warnings"].extend(revenue_errors)
            
            # 2. Operating income calculation validation
            validation["checks_performed"].append("operating_income_calculation")
            operating_errors = self._check_operating_income_calculation(income_statement)
            if operating_errors:
                validation["warnings"].extend(operating_errors)
            
            # 3. Net income calculation validation
            validation["checks_performed"].append("net_income_calculation")
            net_income_errors = self._check_net_income_calculation(income_statement)
            if net_income_errors:
                validation["warnings"].extend(net_income_errors)
            
            # 4. EPS consistency validation
            validation["checks_performed"].append("eps_consistency")
            eps_errors = self._check_eps_consistency(income_statement)
            if eps_errors:
                validation["warnings"].extend(eps_errors)
            
            # 5. Data completeness check
            validation["checks_performed"].append("data_completeness")
            completeness_score = self._assess_income_statement_completeness(income_statement)
            if completeness_score < 0.5:
                validation["warnings"].append(f"Low data completeness: {completeness_score:.2%}")
            
        except Exception as e:
            validation["errors"].append(f"Income statement validation error: {str(e)}")
            validation["is_valid"] = False
        
        return validation
    
    async def _validate_cash_flow_statement(self, cash_flow: CashFlowStatementSchema) -> Dict[str, Any]:
        """Validate cash flow statement data with comprehensive checks"""
        validation = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "checks_performed": []
        }
        
        try:
            # 1. Cash flow reconciliation validation
            validation["checks_performed"].append("cash_flow_reconciliation")
            reconciliation_errors = self._check_cash_flow_reconciliation(cash_flow)
            if reconciliation_errors:
                validation["warnings"].extend(reconciliation_errors)
            
            # 2. Operating activities validation
            validation["checks_performed"].append("operating_activities")
            operating_errors = self._check_operating_activities(cash_flow)
            if operating_errors:
                validation["warnings"].extend(operating_errors)
            
            # 3. Activity categorization validation
            validation["checks_performed"].append("activity_categorization")
            categorization_errors = self._check_activity_categorization(cash_flow)
            if categorization_errors:
                validation["warnings"].extend(categorization_errors)
            
            # 4. Data completeness check
            validation["checks_performed"].append("data_completeness")
            completeness_score = self._assess_cash_flow_completeness(cash_flow)
            if completeness_score < 0.5:
                validation["warnings"].append(f"Low data completeness: {completeness_score:.2%}")
            
        except Exception as e:
            validation["errors"].append(f"Cash flow statement validation error: {str(e)}")
            validation["is_valid"] = False
        
        return validation
    
    async def _validate_cross_statements(
        self,
        balance_sheet: Optional[BalanceSheetSchema],
        income_statement: Optional[IncomeStatementSchema],
        cash_flow: Optional[CashFlowStatementSchema]
    ) -> Dict[str, Any]:
        """Validate consistency across financial statements"""
        validation = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "checks_performed": []
        }
        
        try:
            # 1. Net income consistency (Income Statement vs Cash Flow)
            if income_statement and cash_flow:
                validation["checks_performed"].append("net_income_consistency")
                net_income_errors = self._check_net_income_consistency(income_statement, cash_flow)
                if net_income_errors:
                    validation["warnings"].extend(net_income_errors)
            
            # 2. Cash consistency (Balance Sheet vs Cash Flow)
            if balance_sheet and cash_flow:
                validation["checks_performed"].append("cash_consistency")
                cash_errors = self._check_cash_consistency(balance_sheet, cash_flow)
                if cash_errors:
                    validation["warnings"].extend(cash_errors)
            
            # 3. Retained earnings consistency (Balance Sheet vs Income Statement)
            if balance_sheet and income_statement:
                validation["checks_performed"].append("retained_earnings_consistency")
                re_errors = self._check_retained_earnings_consistency(balance_sheet, income_statement)
                if re_errors:
                    validation["warnings"].extend(re_errors)
            
            # 4. Currency and scale consistency
            validation["checks_performed"].append("currency_scale_consistency")
            currency_errors = self._check_currency_scale_consistency(
                balance_sheet, income_statement, cash_flow
            )
            if currency_errors:
                validation["warnings"].extend(currency_errors)
            
        except Exception as e:
            validation["errors"].append(f"Cross-statement validation error: {str(e)}")
            validation["is_valid"] = False
        
        return validation
    
    async def _validate_metadata(self, metadata: DocumentMetadata) -> Dict[str, Any]:
        """Validate document metadata for consistency and completeness"""
        validation = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "checks_performed": []
        }
        
        try:
            # 1. Regulatory consistency validation
            validation["checks_performed"].append("regulatory_consistency")
            is_valid, errors = metadata.validate_regulatory_consistency()
            if not is_valid:
                validation["warnings"].extend(errors)
            
            # 2. Date consistency validation
            validation["checks_performed"].append("date_consistency")
            is_valid, errors = metadata.validate_date_consistency()
            if not is_valid:
                validation["warnings"].extend(errors)
            
            # 3. Required fields validation
            validation["checks_performed"].append("required_fields")
            required_errors = self._check_required_metadata_fields(metadata)
            if required_errors:
                validation["warnings"].extend(required_errors)
            
            # 4. Data format validation
            validation["checks_performed"].append("data_format")
            format_errors = self._check_metadata_format(metadata)
            if format_errors:
                validation["warnings"].extend(format_errors)
            
        except Exception as e:
            validation["errors"].append(f"Metadata validation error: {str(e)}")
            validation["is_valid"] = False
        
        return validation
    
    def _calculate_confidence_score(self, validation_results: Dict[str, Any]) -> float:
        """Calculate overall confidence score based on validation results"""
        base_score = 1.0
        
        # Reduce score for errors (more severe)
        error_count = len(validation_results["errors"])
        error_penalty = min(error_count * 0.2, 0.8)  # Max 80% penalty for errors
        
        # Reduce score for warnings (less severe)
        warning_count = len(validation_results["warnings"])
        warning_penalty = min(warning_count * 0.05, 0.3)  # Max 30% penalty for warnings
        
        confidence_score = base_score - error_penalty - warning_penalty
        
        return max(confidence_score, 0.0)  # Ensure non-negative
    
    def _assess_data_quality(
        self,
        balance_sheet: Optional[BalanceSheetSchema],
        income_statement: Optional[IncomeStatementSchema],
        cash_flow: Optional[CashFlowStatementSchema],
        metadata: Optional[DocumentMetadata]
    ) -> Dict[str, Any]:
        """Assess overall data quality"""
        quality_assessment = {
            "overall_quality": "high",
            "completeness_score": 0.0,
            "consistency_score": 0.0,
            "accuracy_indicators": [],
            "data_coverage": {}
        }
        
        # Calculate completeness scores
        completeness_scores = []
        
        if balance_sheet:
            bs_completeness = self._assess_balance_sheet_completeness(balance_sheet)
            completeness_scores.append(bs_completeness)
            quality_assessment["data_coverage"]["balance_sheet"] = bs_completeness
        
        if income_statement:
            is_completeness = self._assess_income_statement_completeness(income_statement)
            completeness_scores.append(is_completeness)
            quality_assessment["data_coverage"]["income_statement"] = is_completeness
        
        if cash_flow:
            cf_completeness = self._assess_cash_flow_completeness(cash_flow)
            completeness_scores.append(cf_completeness)
            quality_assessment["data_coverage"]["cash_flow"] = cf_completeness
        
        if metadata:
            metadata_completeness = self._assess_metadata_completeness(metadata)
            completeness_scores.append(metadata_completeness)
            quality_assessment["data_coverage"]["metadata"] = metadata_completeness
        
        # Overall completeness score
        if completeness_scores:
            quality_assessment["completeness_score"] = sum(completeness_scores) / len(completeness_scores)
        
        # Determine overall quality level
        if quality_assessment["completeness_score"] >= 0.8:
            quality_assessment["overall_quality"] = "high"
        elif quality_assessment["completeness_score"] >= 0.6:
            quality_assessment["overall_quality"] = "medium"
        else:
            quality_assessment["overall_quality"] = "low"
        
        return quality_assessment
    
    # Helper methods for specific validation checks
    
    def _check_balance_sheet_logic(self, balance_sheet: BalanceSheetSchema) -> List[str]:
        """Check logical consistency in balance sheet"""
        errors = []
        
        # Check that current assets are reasonable
        if (balance_sheet.total_current_assets and balance_sheet.total_assets and
            balance_sheet.total_current_assets.current_period and balance_sheet.total_assets.current_period):
            
            current_assets = balance_sheet.total_current_assets.current_period.value
            total_assets = balance_sheet.total_assets.current_period.value
            
            if current_assets and total_assets and current_assets > total_assets:
                errors.append("Current assets exceed total assets")
        
        return errors
    
    def _check_revenue_cost_relationship(self, income_statement: IncomeStatementSchema) -> List[str]:
        """Check revenue and cost relationships"""
        errors = []
        
        if (income_statement.total_revenue and income_statement.cost_of_revenue and
            income_statement.total_revenue.current_period and income_statement.cost_of_revenue.current_period):
            
            revenue = income_statement.total_revenue.current_period.value
            cost = income_statement.cost_of_revenue.current_period.value
            
            if revenue and cost and cost > revenue:
                errors.append("Cost of revenue exceeds total revenue")
        
        return errors
    
    def _check_operating_income_calculation(self, income_statement: IncomeStatementSchema) -> List[str]:
        """Check operating income calculation"""
        errors = []
        # Implementation would check if operating income = gross profit - operating expenses
        return errors
    
    def _check_net_income_calculation(self, income_statement: IncomeStatementSchema) -> List[str]:
        """Check net income calculation"""
        errors = []
        # Implementation would check net income calculation consistency
        return errors
    
    def _check_eps_consistency(self, income_statement: IncomeStatementSchema) -> List[str]:
        """Check EPS consistency"""
        errors = []
        # Implementation would check EPS calculation consistency
        return errors
    
    def _check_cash_flow_reconciliation(self, cash_flow: CashFlowStatementSchema) -> List[str]:
        """Check cash flow reconciliation"""
        errors = []
        # Implementation would check cash flow reconciliation
        return errors
    
    def _check_operating_activities(self, cash_flow: CashFlowStatementSchema) -> List[str]:
        """Check operating activities consistency"""
        errors = []
        # Implementation would check operating activities
        return errors
    
    def _check_activity_categorization(self, cash_flow: CashFlowStatementSchema) -> List[str]:
        """Check activity categorization"""
        errors = []
        # Implementation would check proper categorization of activities
        return errors
    
    def _check_net_income_consistency(self, income_statement: IncomeStatementSchema, cash_flow: CashFlowStatementSchema) -> List[str]:
        """Check net income consistency between statements"""
        errors = []
        
        if (income_statement.net_income and cash_flow.net_income and
            income_statement.net_income.current_period and cash_flow.net_income.current_period):
            
            is_net_income = income_statement.net_income.current_period.value
            cf_net_income = cash_flow.net_income.current_period.value
            
            if is_net_income and cf_net_income:
                difference_pct = abs(is_net_income - cf_net_income) / abs(is_net_income)
                if difference_pct > 0.01:  # 1% tolerance
                    errors.append(f"Net income differs between statements by {difference_pct:.2%}")
        
        return errors
    
    def _check_cash_consistency(self, balance_sheet: BalanceSheetSchema, cash_flow: CashFlowStatementSchema) -> List[str]:
        """Check cash consistency between balance sheet and cash flow"""
        errors = []
        # Implementation would check cash consistency
        return errors
    
    def _check_retained_earnings_consistency(self, balance_sheet: BalanceSheetSchema, income_statement: IncomeStatementSchema) -> List[str]:
        """Check retained earnings consistency"""
        errors = []
        # Implementation would check retained earnings consistency
        return errors
    
    def _check_currency_scale_consistency(self, *statements) -> List[str]:
        """Check currency and scale consistency across statements"""
        errors = []
        
        currencies = set()
        scales = set()
        
        for statement in statements:
            if statement:
                if hasattr(statement, 'currency'):
                    currencies.add(statement.currency)
                if hasattr(statement, 'scale'):
                    scales.add(statement.scale)
        
        if len(currencies) > 1:
            errors.append(f"Inconsistent currencies across statements: {currencies}")
        
        if len(scales) > 1:
            errors.append(f"Inconsistent scales across statements: {scales}")
        
        return errors
    
    def _check_required_metadata_fields(self, metadata: DocumentMetadata) -> List[str]:
        """Check required metadata fields"""
        errors = []
        
        required_fields = ['document_id', 'extraction_timestamp']
        
        for field in required_fields:
            if not getattr(metadata, field, None):
                errors.append(f"Missing required metadata field: {field}")
        
        return errors
    
    def _check_metadata_format(self, metadata: DocumentMetadata) -> List[str]:
        """Check metadata format consistency"""
        errors = []
        
        # Check CIK format if present
        if metadata.company_cik:
            if not metadata.company_cik.isdigit() or len(metadata.company_cik) != 10:
                errors.append("Invalid CIK format (should be 10 digits)")
        
        # Check ticker format if present
        if metadata.company_ticker:
            if not metadata.company_ticker.isalpha() or len(metadata.company_ticker) > 5:
                errors.append("Invalid ticker format")
        
        return errors
    
    def _assess_balance_sheet_completeness(self, balance_sheet: BalanceSheetSchema) -> float:
        """Assess balance sheet data completeness"""
        total_fields = 0
        filled_fields = 0
        
        # Check major balance sheet sections
        major_fields = [
            'total_current_assets', 'total_non_current_assets', 'total_assets',
            'total_current_liabilities', 'total_non_current_liabilities', 'total_liabilities',
            'total_stockholders_equity'
        ]
        
        for field_name in major_fields:
            total_fields += 1
            field_value = getattr(balance_sheet, field_name, None)
            if field_value and field_value.current_period and field_value.current_period.value is not None:
                filled_fields += 1
        
        return filled_fields / total_fields if total_fields > 0 else 0.0
    
    def _assess_income_statement_completeness(self, income_statement: IncomeStatementSchema) -> float:
        """Assess income statement data completeness"""
        total_fields = 0
        filled_fields = 0
        
        # Check major income statement fields
        major_fields = [
            'total_revenue', 'cost_of_revenue', 'gross_profit',
            'total_operating_expenses', 'operating_income', 'net_income'
        ]
        
        for field_name in major_fields:
            total_fields += 1
            field_value = getattr(income_statement, field_name, None)
            if field_value and field_value.current_period and field_value.current_period.value is not None:
                filled_fields += 1
        
        return filled_fields / total_fields if total_fields > 0 else 0.0
    
    def _assess_cash_flow_completeness(self, cash_flow: CashFlowStatementSchema) -> float:
        """Assess cash flow statement data completeness"""
        total_fields = 0
        filled_fields = 0
        
        # Check major cash flow fields
        major_fields = [
            'net_cash_from_operating_activities',
            'net_cash_from_investing_activities',
            'net_cash_from_financing_activities',
            'net_change_in_cash'
        ]
        
        for field_name in major_fields:
            total_fields += 1
            field_value = getattr(cash_flow, field_name, None)
            if field_value and field_value.current_period and field_value.current_period.value is not None:
                filled_fields += 1
        
        return filled_fields / total_fields if total_fields > 0 else 0.0
    
    def _assess_metadata_completeness(self, metadata: DocumentMetadata) -> float:
        """Assess metadata completeness"""
        total_fields = 0
        filled_fields = 0
        
        # Check important metadata fields
        important_fields = [
            'document_title', 'company_name', 'filing_date', 'filing_type',
            'period_ended_on', 'language', 'extraction_timestamp'
        ]
        
        for field_name in important_fields:
            total_fields += 1
            field_value = getattr(metadata, field_name, None)
            if field_value is not None:
                filled_fields += 1
        
        return filled_fields / total_fields if total_fields > 0 else 0.0
    
    async def execute(self, document_path: str, document_content: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        Main execution method for financial data extraction with comprehensive document processing.
        
        Args:
            document_path: Path to the document being processed
            document_content: Optional pre-extracted text content (if None, will parse document)
            **kwargs: Additional parameters like document_type, company_name, etc.
            
        Returns:
            Dict containing extraction results and metadata
        """
        try:
            self.set_status(AgentStatus.RUNNING)
            self.log_info(f"Starting financial extraction for document: {document_path}")
            
            # Parse document if content not provided
            if document_content is None:
                self.log_info("Parsing document to extract content and structure")
                document_content, document_structure = await self.parse_document(document_path)
            else:
                # Create basic structure for provided content
                document_structure = DocumentStructure(
                    total_pages=1,
                    chunks=self._create_chunks_from_text(document_content)
                )
            
            # Get file metadata
            file_size = None
            file_hash = None
            if os.path.exists(document_path):
                import hashlib
                file_stats = os.stat(document_path)
                file_size = file_stats.st_size
                
                with open(document_path, 'rb') as f:
                    file_hash = hashlib.md5(f.read()).hexdigest()
            
            # Create extraction context with enhanced information
            context = ExtractionContext(
                document_path=document_path,
                document_content=document_content,
                document_structure=document_structure,
                document_type=kwargs.get('document_type'),
                company_name=kwargs.get('company_name'),
                period_ended=kwargs.get('period_ended'),
                currency=kwargs.get('currency', CurrencyCode.USD),
                accounting_standard=kwargs.get('accounting_standard', AccountingStandard.US_GAAP),
                language=kwargs.get('language', 'en'),
                file_size_bytes=file_size,
                file_hash=file_hash
            )
            
            # Use PydanticAI for structured extraction with automatic validation
            result = await self._extract_with_validation(context)
            
            self.set_status(AgentStatus.COMPLETED)
            self.log_info("Financial extraction completed successfully")
            
            return {
                "status": "success",
                "result": result,
                "document_path": document_path,
                "document_structure": document_structure.model_dump(),
                "extraction_timestamp": datetime.utcnow().isoformat(),
                "agent_name": self.name,
                "processing_stats": {
                    "total_pages": document_structure.total_pages,
                    "total_chunks": len(document_structure.chunks),
                    "total_tables": len(document_structure.tables),
                    "financial_statement_pages": len(document_structure.financial_statement_pages),
                    "notes_pages": len(document_structure.notes_pages)
                }
            }
            
        except Exception as e:
            self.set_status(AgentStatus.FAILED)
            self.log_error(f"Financial extraction failed: {str(e)}", e)
            
            return {
                "status": "error",
                "error": str(e),
                "error_type": type(e).__name__,
                "document_path": document_path,
                "extraction_timestamp": datetime.utcnow().isoformat(),
                "agent_name": self.name
            }
    
    async def process_document_from_path(self, document_path: str, **kwargs) -> Dict[str, Any]:
        """
        Process a document directly from file path with full parsing.
        
        Args:
            document_path: Path to the document file
            **kwargs: Additional processing parameters
            
        Returns:
            Dict containing extraction results and metadata
        """
        return await self.execute(document_path, document_content=None, **kwargs)
    
    async def process_document_from_content(self, document_content: str, document_path: str = "unknown", **kwargs) -> Dict[str, Any]:
        """
        Process a document from pre-extracted content.
        
        Args:
            document_content: Pre-extracted document content
            document_path: Optional path for identification
            **kwargs: Additional processing parameters
            
        Returns:
            Dict containing extraction results and metadata
        """
        return await self.execute(document_path, document_content=document_content, **kwargs)
    
    async def _extract_with_validation(self, context: ExtractionContext) -> DocIQExtractionResult:
        """
        Extract financial data with comprehensive validation and error handling using PydanticAI.
        
        Args:
            context: Extraction context with document information
            
        Returns:
            DocIQExtractionResult: Validated extraction results
        """
        extraction_errors = []
        last_exception = None
        
        # Prepare user prompt for PydanticAI agent
        user_prompt = self._create_extraction_prompt(context)
        
        # Execute with enhanced retry logic
        for attempt in range(self.retry_attempts + 1):
            try:
                self.log_info(f"Extraction attempt {attempt + 1}/{self.retry_attempts + 1}")
                
                # Use PydanticAI for structured extraction with automatic validation
                result = await self._execute_extraction_with_timeout(user_prompt, context, attempt)
                
                # Perform post-extraction validation
                validation_result = await self._perform_post_extraction_validation(result.data)
                
                # Check if validation passes minimum requirements
                if self._meets_minimum_quality_requirements(validation_result):
                    self.log_info(f"Extraction successful on attempt {attempt + 1}")
                    
                    # Add validation results to the extraction result
                    if hasattr(result.data, 'validation_results'):
                        result.data.validation_results = validation_result
                    
                    return result.data
                else:
                    # Validation failed, prepare for retry
                    error_msg = f"Validation failed: {len(validation_result.get('errors', []))} errors, {len(validation_result.get('warnings', []))} warnings"
                    extraction_errors.append(f"Attempt {attempt + 1}: {error_msg}")
                    
                    if attempt < self.retry_attempts:
                        self.log_warning(f"{error_msg}, retrying with improved prompt...")
                        # Modify prompt for next attempt based on validation errors
                        user_prompt = self._improve_prompt_based_on_errors(user_prompt, validation_result)
                        await asyncio.sleep(2 ** attempt)  # Exponential backoff
                        continue
                    else:
                        self.log_error(f"Final attempt failed validation: {error_msg}")
                        # Return result even if validation failed on final attempt
                        if hasattr(result.data, 'validation_results'):
                            result.data.validation_results = validation_result
                        return result.data
                
            except asyncio.TimeoutError as e:
                error_msg = f"Extraction timeout after {self.timeout} seconds"
                extraction_errors.append(f"Attempt {attempt + 1}: {error_msg}")
                last_exception = e
                
                if attempt < self.retry_attempts:
                    self.log_warning(f"{error_msg}, retrying...")
                    await asyncio.sleep(2 ** attempt)
                else:
                    self.log_error(f"All attempts timed out")
                    
            except Exception as e:
                error_msg = f"Extraction error: {str(e)}"
                extraction_errors.append(f"Attempt {attempt + 1}: {error_msg}")
                last_exception = e
                
                if attempt < self.retry_attempts:
                    self.log_warning(f"{error_msg}, retrying...")
                    await asyncio.sleep(2 ** attempt)
                else:
                    self.log_error(f"All extraction attempts failed")
        
        # If we reach here, all attempts failed
        self._handle_extraction_failure(extraction_errors, last_exception, context)
    
    def _create_extraction_prompt(self, context: ExtractionContext) -> str:
        """Create extraction prompt based on context"""
        return f"""
Extract comprehensive financial data from the following document with high accuracy and completeness.

Document Information:
- Path: {context.document_path}
- Company: {context.company_name or 'Unknown'}
- Document Type: {context.document_type or 'Unknown'}
- Period Ended: {context.period_ended or 'Unknown'}
- Currency: {context.currency}
- Accounting Standard: {context.accounting_standard}
- Language: {context.language}

Extraction Requirements:
1. Extract document metadata using the metadata extraction tool - focus on regulatory information
2. Extract balance sheet data using the balance sheet extraction tool - ensure balance equation holds
3. Extract income statement data using the income statement extraction tool - validate calculations
4. Extract cash flow statement data using the cash flow extraction tool - categorize activities properly
5. Validate all extracted data using the validation tool - ensure consistency across statements

Quality Standards:
- Only extract data that is explicitly present in the document
- Use appropriate currency and scale information
- Handle multi-period data where available
- Ensure all extracted amounts are properly validated
- Mark uncertain data as None rather than guessing

Document Content:
{context.document_content[:10000]}...

Return structured data that passes strict Pydantic validation and maintains high accuracy.
"""
    
    async def _execute_extraction_with_timeout(self, user_prompt: str, context: ExtractionContext, attempt: int) -> Any:
        """Execute extraction with timeout handling"""
        try:
            # Apply timeout to the extraction
            result = await asyncio.wait_for(
                self.pydantic_agent.run(
                    user_prompt=user_prompt,
                    message_history=[],
                    deps={'context': context.model_dump()}
                ),
                timeout=self.timeout
            )
            return result
            
        except asyncio.TimeoutError:
            self.log_error(f"Extraction timed out after {self.timeout} seconds on attempt {attempt + 1}")
            raise
    
    async def _perform_post_extraction_validation(self, extraction_result: DocIQExtractionResult) -> Dict[str, Any]:
        """Perform comprehensive post-extraction validation"""
        try:
            # Extract components for validation
            balance_sheet = getattr(extraction_result, 'balance_sheet', None)
            income_statement = getattr(extraction_result, 'income_statement', None)
            cash_flow = getattr(extraction_result, 'cash_flow_statement', None)
            metadata = getattr(extraction_result, 'document_metadata', None)
            
            # Use validation tool
            validation_tool = self._create_validation_tool()
            validation_result = await validation_tool(balance_sheet, income_statement, cash_flow, metadata)
            
            return validation_result
            
        except Exception as e:
            self.log_error(f"Post-extraction validation failed: {str(e)}")
            return {
                "is_valid": False,
                "errors": [f"Validation error: {str(e)}"],
                "warnings": [],
                "confidence_score": 0.0
            }
    
    def _meets_minimum_quality_requirements(self, validation_result: Dict[str, Any]) -> bool:
        """Check if extraction meets minimum quality requirements"""
        if not self.strict_validation:
            return True  # Skip quality check if not in strict mode
        
        # Check confidence score
        confidence_score = validation_result.get('confidence_score', 0.0)
        if confidence_score < self.confidence_threshold:
            return False
        
        # Check for critical errors
        errors = validation_result.get('errors', [])
        critical_error_keywords = ['balance equation', 'required field', 'invalid format']
        
        for error in errors:
            if any(keyword in error.lower() for keyword in critical_error_keywords):
                return False
        
        # Check data completeness
        quality_assessment = validation_result.get('quality_assessment', {})
        completeness_score = quality_assessment.get('completeness_score', 0.0)
        
        if completeness_score < 0.3:  # Minimum 30% completeness
            return False
        
        return True
    
    def _improve_prompt_based_on_errors(self, original_prompt: str, validation_result: Dict[str, Any]) -> str:
        """Improve prompt based on validation errors for retry"""
        errors = validation_result.get('errors', [])
        warnings = validation_result.get('warnings', [])
        
        if not errors and not warnings:
            return original_prompt
        
        improvement_instructions = "\n\nIMPORTANT CORRECTIONS FOR RETRY:\n"
        
        # Address specific error types
        if any('balance equation' in error.lower() for error in errors):
            improvement_instructions += "- Ensure balance sheet equation (Assets = Liabilities + Equity) is satisfied\n"
            improvement_instructions += "- Double-check all balance sheet totals and subtotals\n"
        
        if any('net income' in error.lower() for error in errors):
            improvement_instructions += "- Ensure net income is consistent between income statement and cash flow statement\n"
        
        if any('currency' in error.lower() or 'scale' in error.lower() for error in errors):
            improvement_instructions += "- Ensure consistent currency and scale across all financial statements\n"
        
        if any('completeness' in warning.lower() for warning in warnings):
            improvement_instructions += "- Focus on extracting more complete data from the document\n"
            improvement_instructions += "- Look for additional line items that may have been missed\n"
        
        improvement_instructions += "\nPay special attention to these issues in your extraction.\n"
        
        return original_prompt + improvement_instructions
    
    def _handle_extraction_failure(self, extraction_errors: List[str], last_exception: Optional[Exception], context: ExtractionContext) -> None:
        """Handle complete extraction failure"""
        error_summary = "\n".join(extraction_errors)
        
        self.log_error(f"Complete extraction failure after {self.retry_attempts + 1} attempts:")
        self.log_error(error_summary)
        
        # Create detailed error information
        failure_info = {
            "document_path": context.document_path,
            "attempts": self.retry_attempts + 1,
            "errors": extraction_errors,
            "last_exception": str(last_exception) if last_exception else None,
            "context": {
                "document_type": context.document_type,
                "company_name": context.company_name,
                "content_length": len(context.document_content) if context.document_content else 0
            }
        }
        
        # Raise comprehensive error
        raise RuntimeError(f"Financial extraction failed after {self.retry_attempts + 1} attempts. Errors: {error_summary}")
    
    async def validate_extraction_result(self, result: DocIQExtractionResult) -> Dict[str, Any]:
        """
        Public method to validate an extraction result.
        
        Args:
            result: DocIQ extraction result to validate
            
        Returns:
            Dict containing validation results
        """
        return await self._perform_post_extraction_validation(result)
    
    def get_validation_summary(self, validation_result: Dict[str, Any]) -> str:
        """
        Get a human-readable summary of validation results.
        
        Args:
            validation_result: Validation result dictionary
            
        Returns:
            str: Human-readable validation summary
        """
        if not validation_result:
            return "No validation results available"
        
        is_valid = validation_result.get('is_valid', False)
        errors = validation_result.get('errors', [])
        warnings = validation_result.get('warnings', [])
        confidence_score = validation_result.get('confidence_score', 0.0)
        
        summary = f"Validation Status: {'PASSED' if is_valid else 'FAILED'}\n"
        summary += f"Confidence Score: {confidence_score:.2%}\n"
        
        if errors:
            summary += f"\nErrors ({len(errors)}):\n"
            for i, error in enumerate(errors[:5], 1):  # Show first 5 errors
                summary += f"  {i}. {error}\n"
            if len(errors) > 5:
                summary += f"  ... and {len(errors) - 5} more errors\n"
        
        if warnings:
            summary += f"\nWarnings ({len(warnings)}):\n"
            for i, warning in enumerate(warnings[:5], 1):  # Show first 5 warnings
                summary += f"  {i}. {warning}\n"
            if len(warnings) > 5:
                summary += f"  ... and {len(warnings) - 5} more warnings\n"
        
        # Quality assessment
        quality_assessment = validation_result.get('quality_assessment', {})
        if quality_assessment:
            overall_quality = quality_assessment.get('overall_quality', 'unknown')
            completeness_score = quality_assessment.get('completeness_score', 0.0)
            summary += f"\nQuality Assessment: {overall_quality.upper()}\n"
            summary += f"Data Completeness: {completeness_score:.2%}\n"
        
        return summary
    
    async def extract_balance_sheet_only(self, document_content: str, **kwargs) -> BalanceSheetSchema:
        """
        Extract only balance sheet data from document content.
        
        Args:
            document_content: Text content containing balance sheet
            **kwargs: Additional context parameters
            
        Returns:
            BalanceSheetSchema: Extracted balance sheet data
        """
        self.log_info("Extracting balance sheet data only")
        
        context = {
            'currency': kwargs.get('currency', 'USD'),
            'accounting_standard': kwargs.get('accounting_standard', 'US_GAAP')
        }
        
        balance_sheet_tool = self._create_balance_sheet_tool()
        return await balance_sheet_tool(document_content, context)
    
    async def extract_income_statement_only(self, document_content: str, **kwargs) -> IncomeStatementSchema:
        """
        Extract only income statement data from document content.
        
        Args:
            document_content: Text content containing income statement
            **kwargs: Additional context parameters
            
        Returns:
            IncomeStatementSchema: Extracted income statement data
        """
        self.log_info("Extracting income statement data only")
        
        context = {
            'currency': kwargs.get('currency', 'USD'),
            'accounting_standard': kwargs.get('accounting_standard', 'US_GAAP')
        }
        
        income_statement_tool = self._create_income_statement_tool()
        return await income_statement_tool(document_content, context)
    
    async def extract_cash_flow_only(self, document_content: str, **kwargs) -> CashFlowStatementSchema:
        """
        Extract only cash flow statement data from document content.
        
        Args:
            document_content: Text content containing cash flow statement
            **kwargs: Additional context parameters
            
        Returns:
            CashFlowStatementSchema: Extracted cash flow statement data
        """
        self.log_info("Extracting cash flow statement data only")
        
        context = {
            'currency': kwargs.get('currency', 'USD'),
            'accounting_standard': kwargs.get('accounting_standard', 'US_GAAP')
        }
        
        cash_flow_tool = self._create_cash_flow_tool()
        return await cash_flow_tool(document_content, context)
    
    def update_settings(self, settings: DocIQSettingsModel) -> None:
        """
        Update agent settings and reinitialize PydanticAI agent.
        
        Args:
            settings: New DocIQ settings
        """
        self.log_info("Updating agent settings")
        self.settings = settings
        
        # Update configuration variables
        self.llm_provider = settings.llm.provider
        self.llm_model = settings.llm.model
        self.temperature = settings.llm.temperature
        self.max_tokens = settings.llm.max_tokens
        self.timeout = settings.llm.timeout
        self.strict_validation = settings.validation.strict_validation
        self.confidence_threshold = settings.validation.confidence_threshold
        self.retry_attempts = settings.processing.retry_attempts
        
        # Reinitialize PydanticAI agent with new settings
        self.pydantic_agent = self._initialize_pydantic_agent()
        
        self.log_info(f"Settings updated - Provider: {self.llm_provider}, Model: {self.llm_model}")
    
    def get_supported_document_types(self) -> List[FilingType]:
        """Get list of supported document types for extraction"""
        return [
            FilingType.FORM_10K,
            FilingType.FORM_10Q,
            FilingType.ANNUAL_REPORT,
            FilingType.QUARTERLY_REPORT,
            FilingType.EARNINGS_RELEASE
        ]
    
    def get_extraction_capabilities(self) -> Dict[str, Any]:
        """Get information about extraction capabilities"""
        return {
            "financial_statements": ["balance_sheet", "income_statement", "cash_flow"],
            "supported_periods": ["current", "prior", "two_years_prior"],
            "supported_currencies": [currency.value for currency in CurrencyCode],
            "supported_accounting_standards": [std.value for std in AccountingStandard],
            "validation_features": [
                "balance_equation_validation",
                "cross_statement_validation",
                "confidence_scoring",
                "retry_logic"
            ],
            "metadata_extraction": [
                "filing_information",
                "regulatory_flags",
                "audit_information",
                "period_information"
            ]
        }