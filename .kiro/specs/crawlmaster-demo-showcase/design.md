# CrawlMaster Demo Showcase Design

## Overview

The CrawlMaster Demo Showcase is a standalone Streamlit application that demonstrates the full contextual crawling and financial data extraction capabilities. The demo simulates the complete workflow from contextual input through intelligent crawling to structured financial data extraction, providing a compelling client presentation tool.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    A[Demo Interface] --> B[Context Processor]
    B --> C[Smart Crawling Simulator]
    C --> D[Document Discovery Engine]
    D --> E[PDF Download Simulator]
    E --> F[Financial Data Extractor]
    F --> G[Results Presenter]
    
    H[Financial Models] --> F
    I[Sample Data Store] --> F
    J[Company Profiles] --> C
```

### Component Architecture

```mermaid
graph LR
    subgraph "Demo Application"
        A[Streamlit UI]
        B[Context Engine]
        C[Crawling Simulator]
        D[Data Extractor]
        E[Results Formatter]
    end
    
    subgraph "Data Layer"
        F[Company Data]
        G[Financial Schemas]
        H[Sample Documents]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> A
    
    F --> C
    G --> D
    H --> D
```

## Components and Interfaces

### 1. Demo Interface Layer (`demo_interface.py`)

**Purpose**: Main Streamlit interface for user interaction

**Key Components**:
- Context input form (text area for context, URL input)
- Company selection (IBM, Apple presets)
- Progress visualization
- Results display tabs (Crawling, Documents, Financial Data)

**Interface**:
```python
class DemoInterface:
    def render_input_form(self) -> tuple[str, str]  # context, base_url
    def show_progress(self, stage: str, progress: int)
    def display_results(self, results: DemoResults)
    def render_financial_data(self, financial_data: FinancialExtractionResult)
```

### 2. Context Processing Engine (`context_processor.py`)

**Purpose**: Analyzes user context to determine crawling strategy

**Key Components**:
- Context parser (extracts intent, company, data type)
- Strategy selector (determines crawling approach)
- URL prioritization (identifies key pages to crawl)

**Interface**:
```python
class ContextProcessor:
    def parse_context(self, context: str) -> ContextAnalysis
    def determine_strategy(self, analysis: ContextAnalysis, base_url: str) -> CrawlingStrategy
    def prioritize_urls(self, strategy: CrawlingStrategy) -> List[str]
```

### 3. Smart Crawling Simulator (`crawling_simulator.py`)

**Purpose**: Simulates intelligent contextual crawling

**Key Components**:
- URL generator (creates realistic crawled URLs)
- Progress tracker (simulates crawling progress)
- Document discoverer (finds relevant financial documents)

**Interface**:
```python
class CrawlingSimulator:
    def simulate_crawl(self, strategy: CrawlingStrategy) -> CrawlResults
    def discover_documents(self, crawl_results: CrawlResults) -> List[DocumentInfo]
    def generate_crawl_stats(self) -> CrawlStatistics
```

### 4. Financial Data Extractor (`financial_extractor.py`)

**Purpose**: Extracts and formats financial data using the schema

**Key Components**:
- Schema mapper (maps real data to financial_models.py schemas)
- Validation engine (validates extracted data)
- Confidence calculator (generates realistic confidence scores)

**Interface**:
```python
class FinancialExtractor:
    def extract_financial_data(self, company: str, context: str) -> FinancialExtractionResult
    def validate_extraction(self, data: FinancialExtractionResult) -> ValidationResults
    def calculate_confidence(self, data: FinancialExtractionResult) -> float
```

### 5. Results Presenter (`results_presenter.py`)

**Purpose**: Formats and presents results in a professional manner

**Key Components**:
- Chart generator (creates financial visualizations)
- Table formatter (displays structured data)
- Summary generator (creates executive summaries)

**Interface**:
```python
class ResultsPresenter:
    def create_financial_charts(self, data: FinancialExtractionResult) -> Dict[str, Any]
    def format_balance_sheet(self, balance_sheet: BalanceSheetSchema) -> pd.DataFrame
    def generate_summary(self, results: DemoResults) -> str
```

## Data Models

### Core Demo Models

```python
@dataclass
class ContextAnalysis:
    intent: str  # "financial_data", "quarterly_earnings", etc.
    company: str
    data_types: List[str]  # ["balance_sheet", "income_statement", "cash_flow"]
    time_period: str  # "latest", "2024", "Q3", etc.
    confidence: float

@dataclass
class CrawlingStrategy:
    target_sections: List[str]  # ["investor-relations", "annual-reports"]
    document_types: List[str]  # ["10-K", "annual-report", "earnings"]
    max_pages: int
    priority_keywords: List[str]

@dataclass
class CrawlResults:
    pages_crawled: int
    documents_found: int
    relevant_documents: List[DocumentInfo]
    crawl_time: float
    urls_processed: List[str]

@dataclass
class DocumentInfo:
    title: str
    url: str
    document_type: str  # "10-K", "Annual Report", etc.
    file_size: str
    relevance_score: float
    is_duplicate: bool = False
    duplicate_of: Optional[str] = None

@dataclass
class FinancialExtractionResult:
    company: str
    document_source: str
    balance_sheet: Optional[BalanceSheetSchema]
    income_statement: Optional[IncomeStatementSchema]
    cash_flow_statement: Optional[CashFlowStatementSchema]
    metadata: DocumentMetadata
    confidence_scores: Dict[str, float]
    validation_results: ValidationResults

@dataclass
class DemoResults:
    context_analysis: ContextAnalysis
    crawl_results: CrawlResults
    financial_data: FinancialExtractionResult
    processing_time: float
    summary: str
```

## Data Sources and Sample Data

### Company Data Profiles

**IBM Profile** (`data/ibm_profile.py`):
```python
IBM_PROFILE = {
    "company_name": "International Business Machines Corporation",
    "ticker": "IBM",
    "base_urls": ["ibm.com", "www.ibm.com"],
    "investor_relations_url": "https://www.ibm.com/investor/services/annual-report",
    "financial_data": {
        "2024": {
            "balance_sheet": {...},  # Real IBM 2024 data
            "income_statement": {...},
            "cash_flow": {...}
        }
    },
    "crawl_simulation": {
        "typical_pages": 180,
        "documents_found": 28,
        "relevant_docs": 3,
        "processing_time": 45.2
    }
}
```

**Apple Profile** (`data/apple_profile.py`):
```python
APPLE_PROFILE = {
    "company_name": "Apple Inc.",
    "ticker": "AAPL",
    "base_urls": ["apple.com", "investor.apple.com"],
    "investor_relations_url": "https://investor.apple.com/investor-relations/default.aspx",
    "financial_data": {
        "2024": {
            "balance_sheet": {...},  # Real Apple 2024 data
            "income_statement": {...},
            "cash_flow": {...}
        }
    },
    "crawl_simulation": {
        "typical_pages": 220,
        "documents_found": 35,
        "relevant_docs": 4,
        "processing_time": 52.8
    }
}
```

### Financial Data Integration

**Real Financial Data Sources**:
- IBM: Extract actual values from `ibm-annual-report-2024.pdf`
- Apple: Use latest 10-K filing data from SEC EDGAR
- Format data according to `financial_models.py` schemas

**Sample Balance Sheet Data** (IBM 2024):
```python
IBM_BALANCE_SHEET = BalanceSheetSchema(
    cash_and_cash_equivalents=BalanceSheetLineItem(
        name="Cash and cash equivalents",
        current_period=FinancialAmount(value=Decimal("7500000"), currency=CurrencyCode.USD, scale="thousands")
    ),
    total_assets=BalanceSheetLineItem(
        name="Total assets",
        current_period=FinancialAmount(value=Decimal("132001000"), currency=CurrencyCode.USD, scale="thousands")
    ),
    # ... additional real data
)
```

## User Experience Flow

### 1. Context Input Phase
```mermaid
sequenceDiagram
    participant U as User
    participant DI as Demo Interface
    participant CP as Context Processor
    
    U->>DI: Enter context & base URL
    DI->>CP: Parse context
    CP->>DI: Return analysis & strategy
    DI->>U: Show context understanding
```

### 2. Crawling Simulation Phase
```mermaid
sequenceDiagram
    participant DI as Demo Interface
    participant CS as Crawling Simulator
    participant DD as Document Discoverer
    
    DI->>CS: Start crawling simulation
    CS->>DI: Update progress (pages crawled)
    CS->>DD: Discover documents
    DD->>CS: Return document list
    CS->>DI: Complete with results
```

### 3. Extraction and Presentation Phase
```mermaid
sequenceDiagram
    participant DI as Demo Interface
    participant FE as Financial Extractor
    participant RP as Results Presenter
    
    DI->>FE: Extract financial data
    FE->>DI: Return structured data
    DI->>RP: Format for presentation
    RP->>DI: Return charts & tables
    DI->>User: Display final results
```

## Error Handling and Edge Cases

### Error Scenarios
1. **Unknown Company**: Graceful fallback with generic financial data
2. **Ambiguous Context**: Request clarification or show multiple interpretations
3. **No Financial Documents Found**: Show alternative document types
4. **Data Validation Failures**: Display validation warnings with explanations

### Edge Case Handling
1. **Duplicate Document Detection**: Show comparison between SEC and company website versions
2. **Multiple Document Types**: Prioritize based on context (10-K vs annual report)
3. **Incomplete Financial Data**: Show partial results with confidence indicators
4. **Large Document Processing**: Simulate realistic processing times

## Testing Strategy

### Unit Testing
- Context parsing accuracy
- Financial data schema validation
- Crawling simulation logic
- Results formatting

### Integration Testing
- End-to-end demo flow
- Data consistency across components
- UI responsiveness and error handling

### User Acceptance Testing
- Client presentation scenarios
- Different context variations
- Professional appearance and flow

## Deployment and Distribution

### Standalone Package Structure
```
demo/
├── requirements.txt
├── README.md
├── main.py (Streamlit entry point)
├── components/
│   ├── demo_interface.py
│   ├── context_processor.py
│   ├── crawling_simulator.py
│   ├── financial_extractor.py
│   └── results_presenter.py
├── models/
│   └── financial_models.py (subset of main models)
├── data/
│   ├── ibm_profile.py
│   ├── apple_profile.py
│   └── sample_documents.py
└── assets/
    ├── logos/
    └── charts/
```

### Installation and Usage
```bash
cd demo/
pip install -r requirements.txt
streamlit run main.py
```

## Performance Considerations

### Simulation Timing
- Realistic crawling delays (2-5 seconds per stage)
- Progressive loading for better UX
- Caching of financial data for quick re-runs

### Memory Management
- Lazy loading of financial data
- Efficient data structures for large datasets
- Cleanup after demo completion

## Security and Privacy

### Data Handling
- No sensitive data storage
- Public financial data only
- No external API calls during demo

### Client Data Protection
- No logging of client inputs
- Temporary session data only
- Easy cleanup and removal