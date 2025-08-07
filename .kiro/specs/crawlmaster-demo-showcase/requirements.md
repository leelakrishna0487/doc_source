# CrawlMaster Demo Showcase Requirements

## Introduction

This feature creates a comprehensive demo showcase for CrawlMaster that demonstrates the full financial document extraction capabilities to clients. The demo will be a standalone Streamlit application that simulates the complete workflow from domain crawling to financial data extraction, including document deduplication and change detection.

## Requirements

### Requirement 1: Standalone Demo Application

**User Story:** As a sales representative, I want a standalone demo application that showcases CrawlMaster's capabilities without requiring backend dependencies, so that I can demonstrate the product to clients in any environment.

#### Acceptance Criteria

1. WHEN I run the demo application THEN it SHALL start as a standalone Streamlit app in a separate `demo/` folder
2. WHEN the demo runs THEN it SHALL NOT require any backend API calls or database connections
3. WHEN I navigate the demo THEN it SHALL provide a clean, professional interface suitable for client presentations
4. WHEN the demo completes THEN it SHALL be easily removable by deleting the demo folder

### Requirement 2: Contextual Crawling and Document Discovery

**User Story:** As a client, I want to input a context (like "get me the latest financial data") and a base URL, and see how CrawlMaster intelligently crawls relevant pages and discovers financial documents, so that I can understand the contextual intelligence of the product.

#### Acceptance Criteria

1. WHEN I provide context "get me the latest financial data for IBM" and base URL "ibm.com" THEN the system SHALL simulate intelligent contextual crawling
2. WHEN contextual crawling runs THEN it SHALL show "crawled X relevant pages" focusing on investor relations and financial sections
3. WHEN document discovery completes THEN it SHALL identify financial documents (PDFs, 10-K, annual reports) based on the context
4. WHEN filtering applies THEN it SHALL show 2-3 most relevant financial documents that match the context
5. WHEN I use different contexts THEN it SHALL demonstrate context-aware crawling for different financial data requests

### Requirement 3: PDF Download and Financial Data Extraction

**User Story:** As a client, I want to see how the system downloads discovered PDFs and extracts structured financial data based on the context, so that I can understand the end-to-end extraction pipeline.

#### Acceptance Criteria

1. WHEN relevant PDFs are discovered THEN the system SHALL simulate downloading them (e.g., "Downloaded: IBM-Annual-Report-2024.pdf")
2. WHEN PDF processing begins THEN it SHALL show extraction progress and use the financial_models.py schema structure
3. WHEN displaying balance sheet THEN it SHALL use the BalanceSheetSchema with actual extracted values
4. WHEN showing income statement THEN it SHALL use the IncomeStatementSchema with context-relevant data
5. WHEN presenting cash flow THEN it SHALL use the CashFlowStatementSchema format with validation results and confidence scores

### Requirement 4: Real Financial Data Integration

**User Story:** As a client, I want to see actual financial data from IBM and Apple's latest reports, so that I can evaluate the accuracy of the extraction process.

#### Acceptance Criteria

1. WHEN I select IBM THEN it SHALL display actual financial data from IBM's 2024 annual report
2. WHEN I select Apple THEN it SHALL display actual financial data from Apple's latest 10-K filing
3. WHEN showing balance sheet THEN it SHALL include real values for assets, liabilities, and equity
4. WHEN displaying income statement THEN it SHALL show actual revenue, expenses, and net income figures
5. WHEN presenting cash flow THEN it SHALL include real operating, investing, and financing activities

### Requirement 5: Document Deduplication Demonstration

**User Story:** As a client, I want to see how the system identifies duplicate documents across different sources, so that I can understand the deduplication capabilities.

#### Acceptance Criteria

1. WHEN the system finds similar documents THEN it SHALL identify them as potential duplicates
2. WHEN comparing SEC vs company website documents THEN it SHALL detect they contain the same financial data
3. WHEN showing deduplication results THEN it SHALL explain why documents are considered duplicates
4. WHEN displaying document comparison THEN it SHALL highlight subtle differences (e.g., page count, formatting)
5. WHEN deduplication completes THEN it SHALL show confidence scores for duplicate detection

### Requirement 6: Multiple Context Scenarios

**User Story:** As a sales representative, I want to demonstrate different contextual queries and see how the system adapts its crawling and extraction strategy, so that I can show the intelligent versatility of the product.

#### Acceptance Criteria

1. WHEN I input "Get me the latest financial data for IBM" with base URL "ibm.com" THEN it SHALL show contextual crawling focused on recent financial reports
2. WHEN I input "Get me Apple's quarterly earnings" with base URL "apple.com" THEN it SHALL demonstrate context-aware discovery of quarterly reports
3. WHEN I provide different financial contexts THEN it SHALL show how crawling strategy adapts (annual vs quarterly, specific metrics, etc.)
4. WHEN switching between contexts THEN it SHALL demonstrate different document prioritization and extraction focus
5. WHEN demonstrating various contexts THEN it SHALL show how the same base URL yields different results based on context

### Requirement 7: Realistic Simulation and Presentation

**User Story:** As a client, I want the demo to feel realistic and professional, so that I can trust the product's actual capabilities.

#### Acceptance Criteria

1. WHEN the demo runs THEN it SHALL include realistic processing times and progress indicators
2. WHEN showing results THEN it SHALL display professional charts and visualizations
3. WHEN presenting data THEN it SHALL include confidence scores and validation metrics
4. WHEN demonstrating features THEN it SHALL show realistic error handling and edge cases
5. WHEN the demo completes THEN it SHALL provide a comprehensive summary of capabilities

### Requirement 8: Source URL Integration

**User Story:** As a client, I want to see how the system handles real financial document sources, so that I can understand the breadth of supported sources.

#### Acceptance Criteria

1. WHEN processing IBM THEN it SHALL reference https://www.ibm.com/investor/services/annual-report
2. WHEN processing Apple THEN it SHALL reference https://investor.apple.com/investor-relations/default.aspx
3. WHEN showing document sources THEN it SHALL display realistic URL patterns and document types
4. WHEN demonstrating crawling THEN it SHALL show how different investor relations pages are handled
5. WHEN presenting results THEN it SHALL include source attribution and document provenance

### Requirement 9: PDF Document Integration

**User Story:** As a client, I want to see how the system processes actual PDF documents, so that I can understand the document processing capabilities.

#### Acceptance Criteria

1. WHEN demonstrating with IBM THEN it SHALL reference the ibm-annual-report-2024.pdf file
2. WHEN showing PDF processing THEN it SHALL display realistic extraction metrics (pages processed, tables found)
3. WHEN presenting PDF results THEN it SHALL show how structured data is extracted from unstructured documents
4. WHEN validating PDF extraction THEN it SHALL demonstrate quality assurance and validation processes
5. WHEN completing PDF processing THEN it SHALL show comprehensive metadata extraction

### Requirement 10: Independent Demo Architecture

**User Story:** As a developer, I want the demo to be completely independent of the main application, so that it can be easily distributed and removed without affecting the core system.

#### Acceptance Criteria

1. WHEN creating the demo THEN it SHALL be contained entirely within a `demo/` folder
2. WHEN the demo runs THEN it SHALL NOT import any modules from the main application
3. WHEN using financial models THEN it SHALL include only the necessary model definitions locally
4. WHEN distributing the demo THEN it SHALL be self-contained with its own requirements
5. WHEN removing the demo THEN it SHALL be accomplished by simply deleting the demo folder