# Design Document

## Overview

The DocIQ-Crawling Integration system provides a unified platform that seamlessly combines AI-enabled web crawling capabilities with advanced financial document intelligence processing. The system is designed to automatically discover, crawl, and process financial documents from web sources, extract structured data using DocIQ™ technology, and store results in both MongoDB and ChromaDB for comprehensive analysis and querying.

The integration follows a microservices architecture with environment-driven configuration, ensuring scalability, maintainability, and deployment flexibility across different environments. The system leverages the existing agent-based architecture while introducing new orchestration capabilities for coordinated crawling and document processing workflows.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[React Frontend]
        API_GW[API Gateway]
    end
    
    subgraph "API Layer"
        MAIN_API[Main FastAPI App]
        CRAWL_API[Enhanced Crawling API]
        DOCIQ_API[Enhanced DocIQ API]
        SEARCH_API[Unified Search API]
        HEALTH_API[System Health API]
    end
    
    subgraph "Service Layer"
        EVENT_BUS[Event Bus]
        CRAWL_SVC[Enhanced Crawling Service]
        DOCIQ_SVC[Enhanced DocIQ Service]
        SEARCH_SVC[Unified Search Service]
        CONFIG_SVC[Configuration Service]
    end
    
    subgraph "Agent Layer"
        CRAWL_AGENT[Crawling Agent]
        DOCIQ_AGENT[DocIQ Orchestrator]
        EXTRACTION_AGENT[Financial Extraction Agent]
        EMBEDDING_AGENT[Embedding Agent]
        CHANGE_AGENT[Change Detection Agent]
        QA_AGENT[Q&A Agent]
    end
    
    subgraph "Data Layer"
        MONGODB[(MongoDB)]
        CHROMADB[(ChromaDB)]
        FILE_STORAGE[File Storage]
    end
    
    subgraph "External Services"
        LLM_PROVIDERS[LLM Providers]
        EMBEDDING_PROVIDERS[Embedding Providers]
    end
    
    UI --> API_GW
    API_GW --> MAIN_API
    MAIN_API --> CRAWL_API
    MAIN_API --> DOCIQ_API
    MAIN_API --> SEARCH_API
    MAIN_API --> HEALTH_API
    
    CRAWL_API --> CRAWL_SVC
    DOCIQ_API --> DOCIQ_SVC
    SEARCH_API --> SEARCH_SVC
    
    CRAWL_SVC --> EVENT_BUS
    DOCIQ_SVC --> EVENT_BUS
    EVENT_BUS --> CRAWL_SVC
    EVENT_BUS --> DOCIQ_SVC
    
    CRAWL_SVC --> CRAWL_AGENT
    DOCIQ_SVC --> DOCIQ_AGENT
    SEARCH_SVC --> MONGODB
    SEARCH_SVC --> CHROMADB
    
    DOCIQ_AGENT --> EXTRACTION_AGENT
    DOCIQ_AGENT --> EMBEDDING_AGENT
    DOCIQ_AGENT --> CHANGE_AGENT
    DOCIQ_AGENT --> QA_AGENT
    
    CRAWL_AGENT --> MONGODB
    CRAWL_AGENT --> FILE_STORAGE
    DOCIQ_AGENT --> MONGODB
    DOCIQ_AGENT --> CHROMADB
    DOCIQ_AGENT --> FILE_STORAGE
    
    EXTRACTION_AGENT --> LLM_PROVIDERS
    EMBEDDING_AGENT --> EMBEDDING_PROVIDERS
```

### Environment-Driven Configuration Architecture

```mermaid
graph LR
    subgraph "Configuration Sources"
        ENV_FILE[.env File]
        ENV_VARS[Environment Variables]
        DEFAULTS[Default Values]
    end
    
    subgraph "Configuration Management"
        PYDANTIC_SETTINGS[Pydantic Settings]
        CONFIG_VALIDATOR[Configuration Validator]
        CONFIG_LOADER[Configuration Loader]
    end
    
    subgraph "Application Components"
        DATABASE_CONFIG[Database Configuration]
        LLM_CONFIG[LLM Configuration]
        API_CONFIG[API Configuration]
        AGENT_CONFIG[Agent Configuration]
        STORAGE_CONFIG[Storage Configuration]
    end
    
    ENV_FILE --> PYDANTIC_SETTINGS
    ENV_VARS --> PYDANTIC_SETTINGS
    DEFAULTS --> PYDANTIC_SETTINGS
    
    PYDANTIC_SETTINGS --> CONFIG_VALIDATOR
    CONFIG_VALIDATOR --> CONFIG_LOADER
    
    CONFIG_LOADER --> DATABASE_CONFIG
    CONFIG_LOADER --> LLM_CONFIG
    CONFIG_LOADER --> API_CONFIG
    CONFIG_LOADER --> AGENT_CONFIG
    CONFIG_LOADER --> STORAGE_CONFIG
```

### Database Schema Architecture

```mermaid
erDiagram
    INTEGRATION_JOBS ||--o{ CRAWL_JOBS : contains
    INTEGRATION_JOBS ||--o{ DOCIQ_JOBS : contains
    CRAWL_JOBS ||--o{ DISCOVERED_DOCUMENTS : produces
    DISCOVERED_DOCUMENTS ||--o{ DOCIQ_EXTRACTIONS : processed_by
    DOCIQ_EXTRACTIONS ||--o{ FINANCIAL_DATA : contains
    DOCIQ_EXTRACTIONS ||--o{ DOCUMENT_EMBEDDINGS : generates
    
    INTEGRATION_JOBS {
        string job_id PK
        string job_type
        string status
        datetime created_at
        datetime updated_at
        json configuration
        json metadata
        string created_by
    }
    
    CRAWL_JOBS {
        string crawl_job_id PK
        string integration_job_id FK
        string status
        json crawl_config
        json results_summary
        datetime started_at
        datetime completed_at
    }
    
    DOCIQ_JOBS {
        string dociq_job_id PK
        string integration_job_id FK
        string status
        json processing_config
        json results_summary
        datetime started_at
        datetime completed_at
    }
    
    DISCOVERED_DOCUMENTS {
        string document_id PK
        string crawl_job_id FK
        string source_url
        string document_type
        string file_path
        json metadata
        string status
        datetime discovered_at
    }
    
    DOCIQ_EXTRACTIONS {
        string extraction_id PK
        string document_id FK
        string dociq_job_id FK
        json extraction_results
        json validation_results
        string status
        datetime extracted_at
    }
    
    FINANCIAL_DATA {
        string financial_data_id PK
        string extraction_id FK
        string statement_type
        string period
        string company
        json balance_sheet
        json income_statement
        json cash_flow
        datetime period_date
    }
    
    DOCUMENT_EMBEDDINGS {
        string embedding_id PK
        string document_id FK
        string collection_name
        json metadata
        datetime created_at
    }
```

## Components and Interfaces

### Service-Level Orchestration

Instead of a separate integration orchestrator, we enhance existing services to coordinate with each other through event-driven patterns.

```python
class EnhancedCrawlingService:
    """
    Enhanced crawling service that can trigger DocIQ processing
    for discovered financial documents.
    """
    
    def __init__(self, event_bus: EventBus, dociq_service: DocIQService):
        self.event_bus = event_bus
        self.dociq_service = dociq_service
        
    async def execute_crawl_job(self, config: CrawlJobConfig) -> CrawlJobResult:
        """Execute crawling job with optional DocIQ integration"""
        
        # Execute crawling
        crawl_result = await self.crawling_agent.crawl(config)
        
        # If DocIQ integration is enabled, trigger processing
        if config.dociq_integration and config.dociq_integration.enabled:
            await self._trigger_dociq_processing(crawl_result, config.dociq_integration)
            
        return crawl_result
        
    async def _trigger_dociq_processing(
        self, 
        crawl_result: CrawlJobResult, 
        dociq_config: DocIQIntegrationConfig
    ):
        """Trigger DocIQ processing for discovered financial documents"""
        
        # Filter documents for financial content
        financial_docs = self._filter_financial_documents(
            crawl_result.discovered_documents, 
            dociq_config.document_type_filters
        )
        
        # Create DocIQ workflow for discovered documents
        if financial_docs:
            workflow_config = DocIQWorkflowConfig(
                workflow_name=f"Auto-processing for crawl job {crawl_result.job_id}",
                workflow_type=DocIQWorkflowType.BATCH_EXTRACTION,
                document_sources=[
                    DocumentSource(
                        source_type=DocumentSourceType.CRAWL_JOB,
                        source_id=crawl_result.job_id,
                        filters=dociq_config.document_type_filters
                    )
                ],
                source_crawl_job_id=crawl_result.job_id,
                extraction_config=ExtractionConfig.from_integration_config(dociq_config)
            )
            
            # Trigger DocIQ workflow asynchronously
            await self.dociq_service.create_workflow(workflow_config)

class EnhancedDocIQService:
    """
    Enhanced DocIQ service that can process documents from crawling jobs
    or direct uploads seamlessly.
    """
    
    async def create_workflow(self, config: DocIQWorkflowConfig) -> DocIQWorkflowResult:
        """Create DocIQ workflow that can process documents from various sources"""
        
        # Resolve document sources
        documents = await self._resolve_document_sources(config.document_sources)
        
        # Execute DocIQ processing
        workflow_result = await self.dociq_orchestrator.execute(
            DocIQJobConfig.from_workflow_config(config, documents)
        )
        
        return workflow_result
        
    async def _resolve_document_sources(
        self, 
        sources: List[DocumentSource]
    ) -> List[DocumentMetadata]:
        """Resolve documents from various sources (crawl jobs, uploads, URLs)"""
        
        documents = []
        for source in sources:
            if source.source_type == DocumentSourceType.CRAWL_JOB:
                # Get documents from crawl job
                crawl_docs = await self._get_crawl_job_documents(source.source_id)
                documents.extend(crawl_docs)
            elif source.source_type == DocumentSourceType.DIRECT_UPLOAD:
                # Process direct upload
                upload_doc = await self._process_direct_upload(source.source_id)
                documents.append(upload_doc)
            elif source.source_type == DocumentSourceType.URL:
                # Download and process URL
                url_doc = await self._process_url_document(source.source_id)
                documents.append(url_doc)
                
        return documents
```

### Configuration Management System

Environment-driven configuration system using Pydantic for type safety and validation.

```python
class IntegratedSystemSettings(BaseSettings):
    """
    Comprehensive settings for the integrated DocIQ-Crawling system.
    All configuration driven by environment variables.
    """
    
    # Database Configuration
    mongodb_url: str = Field(..., env="MONGODB_URL")
    mongodb_database: str = Field(..., env="MONGODB_DATABASE")
    chromadb_host: str = Field(..., env="CHROMADB_HOST")
    chromadb_port: int = Field(..., env="CHROMADB_PORT")
    chromadb_persist_directory: str = Field(..., env="CHROMADB_PERSIST_DIRECTORY")
    
    # LLM Configuration
    llm_provider: str = Field(..., env="LLM_PROVIDER")
    llm_model: str = Field(..., env="LLM_MODEL")
    llm_api_key: str = Field(..., env="LLM_API_KEY")
    llm_temperature: float = Field(0.0, env="LLM_TEMPERATURE")
    llm_max_tokens: int = Field(8000, env="LLM_MAX_TOKENS")
    
    # Embedding Configuration
    embedding_provider: str = Field(..., env="EMBEDDING_PROVIDER")
    embedding_model: str = Field(..., env="EMBEDDING_MODEL")
    embedding_api_key: str = Field(..., env="EMBEDDING_API_KEY")
    chunk_size: int = Field(1000, env="CHUNK_SIZE")
    chunk_overlap: int = Field(200, env="CHUNK_OVERLAP")
    
    # Processing Configuration
    max_concurrent_jobs: int = Field(5, env="MAX_CONCURRENT_JOBS")
    max_file_size_mb: int = Field(100, env="MAX_FILE_SIZE_MB")
    processing_timeout: int = Field(3600, env="PROCESSING_TIMEOUT")
    retry_attempts: int = Field(3, env="RETRY_ATTEMPTS")
    
    # Storage Configuration
    upload_path: str = Field(..., env="UPLOAD_PATH")
    raw_files_path: str = Field(..., env="RAW_FILES_PATH")
    processed_files_path: str = Field(..., env="PROCESSED_FILES_PATH")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
```

### Enhanced Existing API Endpoints

Instead of creating separate integration endpoints, we enhance existing crawling and DocIQ endpoints to support integrated workflows through orchestration.

```python
# Enhanced Crawling API with DocIQ Integration
@router.post("/api/crawl/jobs", response_model=CrawlJobResponse)
async def create_crawl_job(config: CrawlJobConfig):
    """
    Create crawling job with optional DocIQ processing integration.
    
    When dociq_integration.enabled=true, discovered financial documents
    are automatically queued for DocIQ processing.
    """

@router.get("/api/crawl/jobs/{job_id}", response_model=CrawlJobStatus)
async def get_crawl_job_status(job_id: str):
    """Get crawl job status including integrated DocIQ processing status"""

# Enhanced DocIQ API with Crawling Integration
@router.post("/api/dociq/workflow", response_model=DocIQWorkflowResponse)
async def create_dociq_workflow(config: DocIQWorkflowConfig):
    """
    Create DocIQ workflow that can process documents from crawling jobs
    or direct uploads.
    """

@router.get("/api/dociq/workflow/{workflow_id}", response_model=DocIQWorkflowStatus)
async def get_dociq_workflow_status(workflow_id: str):
    """Get DocIQ workflow status including source crawling job if applicable"""

# Cross-System Search Endpoint (single unified search)
@router.post("/api/search", response_model=SearchResults)
async def search_documents_and_data(query: SearchQuery):
    """
    Unified search across crawled documents and extracted financial data.
    Searches both MongoDB metadata and ChromaDB embeddings.
    """

# System Health Endpoint (unified health check)
@router.get("/api/health", response_model=SystemHealthStatus)
async def get_system_health():
    """Comprehensive health status of all system components"""
```

### Database Connection Management

Robust database connection management with automatic retry and health monitoring.

```python
class DatabaseManager:
    """
    Manages connections to MongoDB and ChromaDB with health monitoring
    and automatic recovery capabilities.
    """
    
    def __init__(self, settings: IntegratedSystemSettings):
        self.settings = settings
        self.mongodb_client = None
        self.chromadb_client = None
        self.connection_pool = None
        
    async def initialize_connections(self) -> bool:
        """Initialize all database connections with retry logic"""
        
    async def health_check(self) -> Dict[str, Any]:
        """Comprehensive health check for all database connections"""
        
    async def setup_collections_and_indexes(self) -> bool:
        """Setup required collections and indexes for optimal performance"""
        
    async def backup_databases(self, backup_path: str) -> bool:
        """Create coordinated backups of both databases"""
```

### Event-Driven Integration Pattern

Instead of tight coupling through direct API calls, services communicate through an event bus for loose coupling and better scalability.

```python
class EventBus:
    """
    Event-driven communication system for service coordination.
    Enables loose coupling between crawling and DocIQ services.
    """
    
    def __init__(self):
        self.subscribers = defaultdict(list)
        self.event_store = []
        
    async def publish_event(self, event: SystemEvent) -> bool:
        """Publish event to all interested subscribers"""
        
        # Store event for audit trail
        self.event_store.append(event)
        
        # Notify all subscribers
        for subscriber in self.subscribers[event.event_type]:
            try:
                await subscriber.handle_event(event)
            except Exception as e:
                logger.error(f"Event handling failed for {subscriber}: {e}")
                
        return True
        
    async def subscribe(self, event_type: str, handler: EventHandler) -> bool:
        """Subscribe to specific event types"""
        self.subscribers[event_type].append(handler)
        return True

class SystemEvent(BaseModel):
    """Base system event model"""
    
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str
    source_service: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    data: Dict[str, Any]
    correlation_id: Optional[str] = None

# Event Types for Integration
class CrawlJobCompletedEvent(SystemEvent):
    """Event published when crawl job completes"""
    event_type: str = "crawl_job_completed"
    
class FinancialDocumentDiscoveredEvent(SystemEvent):
    """Event published when financial document is discovered during crawling"""
    event_type: str = "financial_document_discovered"
    
class DocIQProcessingCompletedEvent(SystemEvent):
    """Event published when DocIQ processing completes"""
    event_type: str = "dociq_processing_completed"

# Integration Flow Example
class CrawlingServiceEventHandler:
    """Handles events in the crawling service"""
    
    async def handle_event(self, event: SystemEvent):
        if event.event_type == "dociq_processing_requested":
            # Process request for DocIQ integration
            await self._trigger_dociq_processing(event.data)

class DocIQServiceEventHandler:
    """Handles events in the DocIQ service"""
    
    async def handle_event(self, event: SystemEvent):
        if event.event_type == "financial_document_discovered":
            # Auto-process discovered financial documents
            await self._process_financial_document(event.data)
        elif event.event_type == "crawl_job_completed":
            # Check if any documents need DocIQ processing
            await self._check_pending_documents(event.data)
```

### Integration Workflow Patterns

The system supports multiple integration patterns without requiring separate endpoints:

1. **Automatic Integration**: Crawling jobs with `dociq_integration.enabled=true` automatically trigger DocIQ processing
2. **Manual Integration**: Users can create DocIQ workflows that reference crawl job results
3. **Hybrid Integration**: Combination of automatic and manual processing based on document types and confidence scores

```python
# Pattern 1: Automatic Integration
crawl_config = CrawlJobConfig(
    job_name="Fortune 500 Financial Reports",
    target_urls=["https://investor.example.com"],
    dociq_integration=DocIQIntegrationConfig(
        enabled=True,
        auto_process_financial_docs=True,
        document_type_filters=["10-K", "10-Q"],
        min_confidence_threshold=0.8
    )
)

# Pattern 2: Manual Integration
dociq_config = DocIQWorkflowConfig(
    workflow_name="Process Crawled Documents",
    document_sources=[
        DocumentSource(
            source_type=DocumentSourceType.CRAWL_JOB,
            source_id="crawl_job_123",
            filters=DocumentFilters(document_types=["annual_report"])
        )
    ]
)

# Pattern 3: Hybrid Integration
# Automatic processing for high-confidence documents
# Manual review queue for medium-confidence documents
# Rejection for low-confidence documents
```

## Data Models

### Enhanced Configuration Models

Instead of separate integration configs, we enhance existing models to support integration.

```python
class CrawlJobConfig(BaseModel):
    """Enhanced crawling job configuration with DocIQ integration support"""
    
    job_name: str
    target_urls: List[str]
    crawl_depth: int = 2
    crawling_strategy: CrawlingStrategy = CrawlingStrategy.BEST_FIRST
    
    # Document Filtering
    document_filters: DocumentFilters
    content_type_filters: List[str] = ["application/pdf", "text/html"]
    
    # DocIQ Integration (Optional)
    dociq_integration: Optional[DocIQIntegrationConfig] = None
    
    # Processing Configuration
    parallel_processing: bool = True
    max_concurrent_pages: int = 5
    timeout_seconds: int = 3600
    retry_attempts: int = 3
    
    # Metadata
    created_by: Optional[str] = None
    tags: List[str] = []
    metadata: Dict[str, Any] = {}

class DocIQIntegrationConfig(BaseModel):
    """Configuration for DocIQ integration within crawling jobs"""
    
    enabled: bool = True
    auto_process_financial_docs: bool = True
    
    # Processing Options
    extraction_schemas: List[str] = ["balance_sheet", "income_statement", "cash_flow"]
    enable_embeddings: bool = True
    enable_change_detection: bool = True
    enable_qa: bool = True
    
    # Filtering
    document_type_filters: List[str] = ["10-K", "10-Q", "annual_report", "quarterly_report"]
    min_confidence_threshold: float = 0.8
    
    # Processing Limits
    max_concurrent_extractions: int = 3
    extraction_timeout: int = 1800

class DocIQWorkflowConfig(BaseModel):
    """Enhanced DocIQ workflow configuration with crawling integration support"""
    
    workflow_name: str
    workflow_type: DocIQWorkflowType
    
    # Document Sources
    document_sources: List[DocumentSource]  # Can include crawl_job_id
    direct_uploads: List[str] = []  # File paths for direct uploads
    
    # Processing Configuration
    extraction_config: ExtractionConfig
    embedding_config: EmbeddingConfig
    
    # Integration Settings
    source_crawl_job_id: Optional[str] = None  # Link to originating crawl job
    
    # Metadata
    created_by: Optional[str] = None
    tags: List[str] = []
    metadata: Dict[str, Any] = {}

class DocumentSource(BaseModel):
    """Document source configuration for DocIQ workflows"""
    
    source_type: DocumentSourceType  # crawl_job, direct_upload, url
    source_id: str  # crawl_job_id, file_path, or url
    filters: Optional[DocumentFilters] = None
```

### Financial Document Schema

```python
class FinancialDocument(BaseModel):
    """Comprehensive financial document model with extraction results"""
    
    document_id: str
    source_url: str
    document_type: DocumentType
    company_name: str
    filing_date: datetime
    period_end_date: datetime
    
    # Document Content
    raw_content: Optional[str] = None
    processed_content: Optional[str] = None
    file_path: str
    file_size_bytes: int
    
    # Extraction Results
    balance_sheet: Optional[BalanceSheetData] = None
    income_statement: Optional[IncomeStatementData] = None
    cash_flow_statement: Optional[CashFlowData] = None
    
    # Processing Metadata
    extraction_confidence: float
    validation_status: ValidationStatus
    processing_timestamp: datetime
    extraction_agent_version: str
    
    # Embedding Information
    embedding_collection: Optional[str] = None
    embedding_ids: List[str] = []
    
    # Audit Trail
    created_at: datetime
    updated_at: datetime
    processed_by: str
```

### System Health Model

```python
class SystemHealthStatus(BaseModel):
    """Comprehensive system health status"""
    
    overall_status: HealthStatus
    timestamp: datetime
    
    # Database Health
    mongodb_status: DatabaseHealth
    chromadb_status: DatabaseHealth
    
    # Service Health
    api_status: ServiceHealth
    agent_status: Dict[str, AgentHealth]
    
    # Resource Utilization
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    
    # Performance Metrics
    active_jobs: int
    queue_depth: int
    average_processing_time: float
    error_rate: float
    
    # Configuration Status
    configuration_valid: bool
    missing_env_vars: List[str]
    
    class Config:
        schema_extra = {
            "example": {
                "overall_status": "healthy",
                "mongodb_status": {"status": "connected", "response_time_ms": 15},
                "chromadb_status": {"status": "connected", "collections": 4},
                "active_jobs": 3,
                "error_rate": 0.02
            }
        }
```

## Error Handling

### Comprehensive Error Handling Strategy

The system implements a multi-layered error handling approach:

1. **Circuit Breaker Pattern**: Prevents cascading failures by temporarily disabling failing components
2. **Retry Logic**: Exponential backoff for transient failures
3. **Graceful Degradation**: System continues operating with reduced functionality
4. **Error Recovery**: Automatic recovery procedures for common failure scenarios

```python
class IntegratedErrorHandler:
    """
    Comprehensive error handling for the integrated system.
    Implements circuit breaker, retry logic, and recovery strategies.
    """
    
    def __init__(self, settings: IntegratedSystemSettings):
        self.circuit_breakers = {}
        self.retry_policies = {}
        self.recovery_strategies = {}
        
    async def handle_database_error(
        self, 
        error: Exception, 
        operation: str
    ) -> ErrorHandlingResult:
        """Handle database connection and operation errors"""
        
    async def handle_llm_error(
        self, 
        error: Exception, 
        request: LLMRequest
    ) -> ErrorHandlingResult:
        """Handle LLM API errors with appropriate fallback strategies"""
        
    async def handle_agent_error(
        self, 
        error: Exception, 
        agent_id: str, 
        context: Dict[str, Any]
    ) -> ErrorHandlingResult:
        """Handle agent execution errors with recovery procedures"""
        
    async def initiate_system_recovery(
        self, 
        failure_type: FailureType
    ) -> RecoveryResult:
        """Initiate system-wide recovery procedures"""
```

### Error Classification and Response

```python
class ErrorClassification(Enum):
    TRANSIENT = "transient"          # Temporary issues, retry appropriate
    PERMANENT = "permanent"          # Permanent issues, manual intervention required
    CONFIGURATION = "configuration" # Configuration issues, system restart needed
    RESOURCE = "resource"           # Resource exhaustion, scaling needed
    EXTERNAL = "external"           # External service issues, fallback needed

class ErrorResponse(BaseModel):
    error_id: str
    error_type: ErrorClassification
    error_message: str
    context: Dict[str, Any]
    recovery_actions: List[str]
    retry_after_seconds: Optional[int] = None
    correlation_id: str
    timestamp: datetime
```

## Testing Strategy

### Multi-Level Testing Approach

1. **Unit Tests**: Individual component testing with mocking
2. **Integration Tests**: Cross-component interaction testing
3. **End-to-End Tests**: Complete workflow testing
4. **Performance Tests**: Load and stress testing
5. **Chaos Engineering**: Failure scenario testing

```python
# Integration Test Example
class TestIntegratedWorkflow:
    """
    Integration tests for the complete crawling and DocIQ processing workflow.
    """
    
    @pytest.mark.asyncio
    async def test_complete_integration_workflow(self):
        """Test complete workflow from crawling to financial data extraction"""
        
    @pytest.mark.asyncio
    async def test_error_recovery_scenarios(self):
        """Test system behavior under various error conditions"""
        
    @pytest.mark.asyncio
    async def test_concurrent_job_processing(self):
        """Test system behavior with multiple concurrent jobs"""
        
    @pytest.mark.asyncio
    async def test_database_failover(self):
        """Test system behavior during database failures"""
```

### Performance Testing Framework

```python
class PerformanceTestSuite:
    """
    Comprehensive performance testing for the integrated system.
    """
    
    async def test_crawling_throughput(self, document_count: int) -> PerformanceMetrics:
        """Test crawling performance with varying document volumes"""
        
    async def test_extraction_performance(self, document_size: int) -> PerformanceMetrics:
        """Test DocIQ extraction performance with varying document sizes"""
        
    async def test_database_performance(self, operation_count: int) -> PerformanceMetrics:
        """Test database performance under load"""
        
    async def test_concurrent_user_load(self, user_count: int) -> PerformanceMetrics:
        """Test system performance with concurrent users"""
```

## Security Considerations

### Security Architecture

1. **Environment Variable Security**: Sensitive configuration stored in environment variables
2. **API Authentication**: Configurable authentication mechanisms
3. **Data Encryption**: Encryption at rest and in transit
4. **Access Control**: Role-based access control for different operations
5. **Audit Logging**: Comprehensive audit trails for compliance

```python
class SecurityManager:
    """
    Comprehensive security management for the integrated system.
    """
    
    def __init__(self, settings: IntegratedSystemSettings):
        self.encryption_key = settings.encryption_key
        self.auth_provider = self._initialize_auth_provider()
        
    async def authenticate_request(self, request: Request) -> AuthenticationResult:
        """Authenticate API requests using configured authentication method"""
        
    async def authorize_operation(
        self, 
        user: User, 
        operation: str, 
        resource: str
    ) -> bool:
        """Authorize user operations based on role-based access control"""
        
    async def encrypt_sensitive_data(self, data: Dict[str, Any]) -> str:
        """Encrypt sensitive data before storage"""
        
    async def audit_log_operation(
        self, 
        user: str, 
        operation: str, 
        resource: str, 
        result: str
    ) -> bool:
        """Log operations for audit and compliance purposes"""
```

## Deployment Architecture

### Container-Based Deployment

The system is designed for containerized deployment with Docker and Kubernetes support.

```yaml
# docker-compose.yml example
version: '3.8'
services:
  api:
    build: .
    environment:
      - MONGODB_URL=${MONGODB_URL}
      - CHROMADB_HOST=${CHROMADB_HOST}
      - LLM_API_KEY=${LLM_API_KEY}
    depends_on:
      - mongodb
      - chromadb
      
  mongodb:
    image: mongo:latest
    environment:
      - MONGO_INITDB_ROOT_USERNAME=${MONGO_USERNAME}
      - MONGO_INITDB_ROOT_PASSWORD=${MONGO_PASSWORD}
    volumes:
      - mongodb_data:/data/db
      
  chromadb:
    image: chromadb/chroma:latest
    environment:
      - CHROMA_SERVER_HOST=0.0.0.0
    volumes:
      - chromadb_data:/chroma/data
```

### Environment Configuration Management

```bash
# Production Environment Variables
MONGODB_URL=mongodb://prod-mongodb:27017
MONGODB_DATABASE=dociq_crawling_prod
CHROMADB_HOST=prod-chromadb
CHROMADB_PORT=8000
CHROMADB_PERSIST_DIRECTORY=/app/data/chromadb

# LLM Configuration
LLM_PROVIDER=openai
LLM_MODEL=gpt-4
LLM_API_KEY=${OPENAI_API_KEY}
LLM_TEMPERATURE=0.0
LLM_MAX_TOKENS=8000

# Embedding Configuration
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-ada-002
EMBEDDING_API_KEY=${OPENAI_API_KEY}
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Processing Configuration
MAX_CONCURRENT_JOBS=10
MAX_FILE_SIZE_MB=500
PROCESSING_TIMEOUT=7200
RETRY_ATTEMPTS=3

# Storage Configuration
UPLOAD_PATH=/app/uploads
RAW_FILES_PATH=/app/data/raw
PROCESSED_FILES_PATH=/app/data/processed
```

## Monitoring and Observability

### Comprehensive Monitoring Strategy

1. **Application Metrics**: Performance, throughput, error rates
2. **Infrastructure Metrics**: CPU, memory, disk, network usage
3. **Business Metrics**: Documents processed, extraction accuracy, user satisfaction
4. **Log Aggregation**: Centralized logging with structured log format
5. **Alerting**: Proactive alerting for critical issues

```python
class MonitoringSystem:
    """
    Comprehensive monitoring and observability for the integrated system.
    """
    
    def __init__(self, settings: IntegratedSystemSettings):
        self.metrics_collector = MetricsCollector()
        self.log_aggregator = LogAggregator()
        self.alerting_system = AlertingSystem()
        
    async def collect_system_metrics(self) -> SystemMetrics:
        """Collect comprehensive system performance metrics"""
        
    async def track_business_metrics(self, event: BusinessEvent) -> bool:
        """Track business-relevant metrics and KPIs"""
        
    async def generate_health_report(self) -> HealthReport:
        """Generate comprehensive system health report"""
        
    async def setup_alerting_rules(self, rules: List[AlertingRule]) -> bool:
        """Configure alerting rules for proactive monitoring"""
```

This design provides a comprehensive foundation for integrating the DocIQ and Crawling systems with proper environment-driven configuration, robust error handling, and scalable architecture. The system is designed to be production-ready with comprehensive monitoring, security, and deployment capabilities.