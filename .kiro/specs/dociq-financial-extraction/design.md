# Design Document

## Overview

DocIQ™ is an advanced financial document intelligence module that extends the existing document sourcing platform with specialized capabilities for processing financial documents. The module leverages the existing agent-based architecture, MongoDB storage, and React frontend while introducing new components for document upload, financial data extraction, vector embeddings with ChromaDB, change detection, and natural language querying.

The system is designed to handle complex financial documents such as 10-K filings, annual reports, quarterly statements, and other regulatory documents, extracting structured data using validated Pydantic schemas to prevent LLM hallucination and ensure data quality.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[DocIQ™ React UI]
        Upload[Document Upload]
        Results[Results Viewer]
        QA[Q&A Interface]
        Changes[Change Detection UI]
    end
    
    subgraph "API Layer"
        FastAPI[FastAPI Endpoints]
        DocAPI[Document API]
        ExtractAPI[Extraction API]
        QueryAPI[Query API]
        ChangeAPI[Change Detection API]
    end
    
    subgraph "Agent Layer"
        Orchestrator[DocIQ Orchestrator]
        DocAgent[Document Processing Agent]
        ExtractAgent[Enhanced Financial Extraction Agent]
        EmbedAgent[Embedding Generation Agent]
        ChangeAgent[Change Detection Agent]
        QueryAgent[Q&A Agent]
    end
    
    subgraph "Storage Layer"
        MongoDB[(MongoDB)]
        ChromaDB[(ChromaDB)]
        FileStorage[File Storage]
    end
    
    subgraph "External Services"
        LLM[LLM Providers]
        EmbedModel[Embedding Models]
    end
    
    UI --> FastAPI
    Upload --> DocAPI
    Results --> ExtractAPI
    QA --> QueryAPI
    Changes --> ChangeAPI
    
    DocAPI --> Orchestrator
    ExtractAPI --> Orchestrator
    QueryAPI --> QueryAgent
    ChangeAPI --> ChangeAgent
    
    Orchestrator --> DocAgent
    Orchestrator --> ExtractAgent
    Orchestrator --> EmbedAgent
    
    DocAgent --> FileStorage
    ExtractAgent --> LLM
    ExtractAgent --> MongoDB
    EmbedAgent --> EmbedModel
    EmbedAgent --> ChromaDB
    QueryAgent --> ChromaDB
    QueryAgent --> LLM
    ChangeAgent --> MongoDB
```

### Component Integration

The DocIQ™ module integrates seamlessly with the existing platform:

- **Frontend**: Extends the existing React application with new pages and components
- **Backend**: Uses the existing BaseAgent architecture and FastAPI structure
- **Database**: Leverages existing MongoDB collections with new DocIQ-specific schemas
- **Authentication**: Inherits existing authentication and authorization mechanisms

## Configuration Management

### Settings Integration

DocIQ™ configuration is integrated into the existing settings page with a dedicated "DocIQ™ Settings" tab, making it user-friendly and manageable through the UI.

#### Essential Environment Variables

Only critical system-level configurations are kept in `.env`:

```bash
# Essential DocIQ™ Configuration (System Level)
DOCIQ_ENABLED=true
DOCIQ_UPLOAD_PATH=/app/uploads/dociq
CHROMADB_HOST=localhost
CHROMADB_PORT=8000
CHROMADB_PERSIST_DIRECTORY=/app/data/chromadb
```

#### Settings Page Integration

**Location**: `frontend/src/pages/Settings/Settings.tsx` (Enhanced)

Add DocIQ™ tab to existing settings page:

```typescript
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { DocIQSettings } from '@/components/Settings/DocIQSettings'

const Settings = () => {
  return (
    <div className="container mx-auto py-6">
      <h1 className="text-3xl font-bold mb-6">Settings</h1>
      
      <Tabs defaultValue="general" className="space-y-6">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="general">General</TabsTrigger>
          <TabsTrigger value="crawling">CrawlMaster™</TabsTrigger>
          <TabsTrigger value="dociq">DocIQ™</TabsTrigger>
          <TabsTrigger value="analytics">Analytics</TabsTrigger>
        </TabsList>
        
        <TabsContent value="general">
          {/* Existing general settings */}
        </TabsContent>
        
        <TabsContent value="crawling">
          {/* Existing crawling settings */}
        </TabsContent>
        
        <TabsContent value="dociq">
          <DocIQSettings />
        </TabsContent>
        
        <TabsContent value="analytics">
          {/* Existing analytics settings */}
        </TabsContent>
      </Tabs>
    </div>
  )
}
```

#### DocIQ™ Settings Component

**Location**: `frontend/src/components/Settings/DocIQSettings.tsx`

```typescript
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Switch } from '@/components/ui/switch'
import { Button } from '@/components/ui/button'
import { Separator } from '@/components/ui/separator'

export const DocIQSettings = () => {
  return (
    <div className="space-y-6">
      {/* LLM Configuration */}
      <Card>
        <CardHeader>
          <CardTitle>LLM Configuration</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="llm-provider">LLM Provider</Label>
              <Select>
                <SelectTrigger>
                  <SelectValue placeholder="Select provider" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="openai">OpenAI</SelectItem>
                  <SelectItem value="anthropic">Anthropic</SelectItem>
                  <SelectItem value="gemini">Google Gemini</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2">
              <Label htmlFor="llm-model">Model</Label>
              <Select>
                <SelectTrigger>
                  <SelectValue placeholder="Select model" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="gpt-4">GPT-4</SelectItem>
                  <SelectItem value="gpt-4-turbo">GPT-4 Turbo</SelectItem>
                  <SelectItem value="claude-3-sonnet">Claude 3 Sonnet</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
          
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="temperature">Temperature</Label>
              <Input id="temperature" type="number" min="0" max="1" step="0.1" defaultValue="0.0" />
            </div>
            <div className="space-y-2">
              <Label htmlFor="max-tokens">Max Tokens</Label>
              <Input id="max-tokens" type="number" defaultValue="8000" />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Processing Configuration */}
      <Card>
        <CardHeader>
          <CardTitle>Processing Configuration</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="max-file-size">Max File Size (MB)</Label>
              <Input id="max-file-size" type="number" defaultValue="100" />
            </div>
            <div className="space-y-2">
              <Label htmlFor="concurrent-jobs">Max Concurrent Jobs</Label>
              <Input id="concurrent-jobs" type="number" defaultValue="5" />
            </div>
          </div>
          
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="extraction-timeout">Extraction Timeout (seconds)</Label>
              <Input id="extraction-timeout" type="number" defaultValue="300" />
            </div>
            <div className="space-y-2">
              <Label htmlFor="retry-attempts">Retry Attempts</Label>
              <Input id="retry-attempts" type="number" defaultValue="3" />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Validation Settings */}
      <Card>
        <CardHeader>
          <CardTitle>Validation Settings</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="space-y-0.5">
              <Label>Strict Validation</Label>
              <p className="text-sm text-muted-foreground">
                Enable strict Pydantic schema validation
              </p>
            </div>
            <Switch defaultChecked />
          </div>
          
          <Separator />
          
          <div className="space-y-2">
            <Label htmlFor="confidence-threshold">Confidence Threshold</Label>
            <Input id="confidence-threshold" type="number" min="0" max="1" step="0.1" defaultValue="0.8" />
          </div>
          
          <div className="flex items-center justify-between">
            <div className="space-y-0.5">
              <Label>Cross Validation</Label>
              <p className="text-sm text-muted-foreground">
                Enable cross-statement validation
              </p>
            </div>
            <Switch defaultChecked />
          </div>
        </CardContent>
      </Card>

      {/* Q&A Configuration */}
      <Card>
        <CardHeader>
          <CardTitle>Q&A Configuration</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="similarity-threshold">Similarity Threshold</Label>
              <Input id="similarity-threshold" type="number" min="0" max="1" step="0.1" defaultValue="0.7" />
            </div>
            <div className="space-y-2">
              <Label htmlFor="max-results">Max Results</Label>
              <Input id="max-results" type="number" defaultValue="10" />
            </div>
          </div>
          
          <div className="flex items-center justify-between">
            <div className="space-y-0.5">
              <Label>Enable Follow-up Questions</Label>
              <p className="text-sm text-muted-foreground">
                Suggest follow-up questions in Q&A
              </p>
            </div>
            <Switch defaultChecked />
          </div>
        </CardContent>
      </Card>

      {/* Change Detection */}
      <Card>
        <CardHeader>
          <CardTitle>Change Detection</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="change-threshold">Change Threshold (%)</Label>
            <Input id="change-threshold" type="number" min="0" max="100" step="1" defaultValue="5" />
          </div>
          
          <div className="flex items-center justify-between">
            <div className="space-y-0.5">
              <Label>Enable Trend Analysis</Label>
              <p className="text-sm text-muted-foreground">
                Analyze trends in financial changes
              </p>
            </div>
            <Switch defaultChecked />
          </div>
        </CardContent>
      </Card>

      {/* Save Button */}
      <div className="flex justify-end">
        <Button>Save DocIQ™ Settings</Button>
      </div>
    </div>
  )
}
```

#### Backend Settings Model

**Location**: `app/models/pydantic/dociq_settings_models.py`

```python
from pydantic import BaseModel, Field
from typing import List, Optional

class DocIQSettingsModel(BaseModel):
    """DocIQ™ settings model for database storage"""
    
    # LLM Configuration
    llm_provider: str = Field(default="openai")
    llm_model: str = Field(default="gpt-4")
    temperature: float = Field(default=0.0, ge=0.0, le=1.0)
    max_tokens: int = Field(default=8000, gt=0)
    
    # Processing Configuration
    max_file_size_mb: int = Field(default=100, gt=0)
    max_concurrent_jobs: int = Field(default=5, gt=0)
    extraction_timeout: int = Field(default=300, gt=0)
    retry_attempts: int = Field(default=3, ge=0)
    
    # Validation Settings
    strict_validation: bool = Field(default=True)
    confidence_threshold: float = Field(default=0.8, ge=0.0, le=1.0)
    enable_cross_validation: bool = Field(default=True)
    
    # Q&A Configuration
    qa_similarity_threshold: float = Field(default=0.7, ge=0.0, le=1.0)
    qa_max_results: int = Field(default=10, gt=0)
    qa_enable_follow_ups: bool = Field(default=True)
    
    # Change Detection
    change_threshold: float = Field(default=0.05, ge=0.0, le=1.0)
    enable_trend_analysis: bool = Field(default=True)

class DocIQSettingsResponse(BaseModel):
    """Response model for DocIQ™ settings"""
    settings: DocIQSettingsModel
    last_updated: Optional[str] = None
    updated_by: Optional[str] = None
```

#### Settings API Endpoints

**Location**: `app/api/dociq/settings.py`

```python
from fastapi import APIRouter, Depends
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel, DocIQSettingsResponse

router = APIRouter(prefix="/dociq/settings", tags=["DocIQ Settings"])

@router.get("/", response_model=DocIQSettingsResponse)
async def get_dociq_settings():
    """Get current DocIQ™ settings"""
    pass

@router.put("/", response_model=DocIQSettingsResponse)
async def update_dociq_settings(settings: DocIQSettingsModel):
    """Update DocIQ™ settings"""
    pass

@router.post("/reset")
async def reset_dociq_settings():
    """Reset DocIQ™ settings to defaults"""
    pass
```

## Components and Interfaces

### Frontend Components

#### 1. DocIQ™ Sidebar Integration

**Location**: `frontend/src/components/app-sidebar.tsx`

**Enhancement**: Add DocIQ™ menu section with expandable submenu

```typescript
// Addition to existing navMain array
{
  title: "DOCIQ™",
  url: "/dociq",
  icon: IconFileAi,
  items: [
    {
      title: "Financial",
      url: "/dociq/financial",
      icon: IconChartBar,
    },
    {
      title: "Healthcare",
      url: "/dociq/healthcare",
      icon: IconMedicalCross,
      disabled: true, // Coming soon
    },
    {
      title: "Insurance",
      url: "/dociq/insurance", 
      icon: IconShield,
      disabled: true, // Coming soon
    },
    {
      title: "Contract",
      url: "/dociq/contract",
      icon: IconFileText,
      disabled: true, // Coming soon
    },
    {
      title: "Legal",
      url: "/dociq/legal",
      icon: IconScale,
      disabled: true, // Coming soon
    },
  ],
}
```

#### 2. Financial Document Processing Page

**Location**: `frontend/src/pages/DocIQ/Financial/FinancialDocuments.tsx`

**Components**:
- Document upload interface with drag-and-drop
- Processing status dashboard
- Results viewer with tabbed interface (Balance Sheet, Income Statement, Cash Flow)
- Change detection comparison view
- Q&A interface with chat-like experience

#### 3. Document Upload Component

**Location**: `frontend/src/components/DocIQ/DocumentUpload.tsx`

**Features**:
- Multi-file drag-and-drop upload
- File type validation (PDF, DOCX, etc.)
- Upload progress tracking
- Document type detection and categorization

#### 4. Financial Results Viewer

**Location**: `frontend/src/components/DocIQ/FinancialResultsViewer.tsx`

**Features**:
- Tabbed interface for different financial statements
- Multi-period data visualization
- Data export functionality
- Source document linking

#### 5. Change Detection Interface

**Location**: `frontend/src/components/DocIQ/ChangeDetection.tsx`

**Features**:
- Side-by-side document comparison
- Highlighted changes with color coding
- Change summary dashboard
- Drill-down capabilities for detailed analysis

#### 6. Q&A Interface

**Location**: `frontend/src/components/DocIQ/QAInterface.tsx`

**Features**:
- Chat-like interface for natural language queries
- Source citation with document references
- Follow-up question suggestions
- Query history and bookmarking

### Backend Components

#### 1. DocIQ Orchestrator Agent

**Location**: `app/agents/dociq_orchestrator.py`

**Purpose**: Coordinates the complete DocIQ workflow using PydanticAI for intelligent orchestration

**Key Methods**:
```python
from pydantic_ai import Agent
from pydantic_ai.tools import Tool
from app.models.pydantic.dociq_financial_models import DocIQJobResult
from app.config.settings import settings

class DocIQOrchestrator(BaseAgent):
    def __init__(self):
        # Initialize PydanticAI agent with configuration from environment
        self.pydantic_agent = Agent(
            model=settings.dociq.dociq_llm_model,
            result_type=DocIQJobResult,
            system_prompt=self._get_orchestration_prompt(),
            tools=[
                self._create_document_processing_tool(),
                self._create_extraction_tool(),
                self._create_embedding_tool(),
                self._create_change_detection_tool()
            ]
        )
        
        # Store configuration
        self.max_concurrent_jobs = settings.dociq.dociq_max_concurrent_jobs
        self.extraction_timeout = settings.dociq.dociq_extraction_timeout
        self.retry_attempts = settings.dociq.dociq_retry_attempts
    
    async def execute(self, job_config: Dict[str, Any]) -> DocIQJobResult:
        # Use PydanticAI for intelligent workflow orchestration
        result = await self.pydantic_agent.run(
            user_prompt=f"Process DocIQ job with config: {job_config}",
            message_history=[],
            deps={'job_config': job_config}
        )
        return result.data
    
    def _create_document_processing_tool(self) -> Tool:
        @Tool
        async def process_document(file_path: str, document_type: str) -> Dict[str, Any]:
            """Process uploaded document and extract content"""
            # Implementation for document processing
            pass
        return process_document
    
    def _create_extraction_tool(self) -> Tool:
        @Tool
        async def extract_financial_data(document_id: str) -> Dict[str, Any]:
            """Extract structured financial data from document"""
            # Implementation using DocIQFinancialExtractionAgent
            pass
        return extract_financial_data
    
    def _create_embedding_tool(self) -> Tool:
        @Tool
        async def generate_embeddings(document_id: str) -> Dict[str, Any]:
            """Generate and store document embeddings"""
            # Implementation using EmbeddingAgent
            pass
        return generate_embeddings
    
    def _create_change_detection_tool(self) -> Tool:
        @Tool
        async def detect_changes(document_ids: List[str]) -> Dict[str, Any]:
            """Detect changes between document versions"""
            # Implementation using ChangeDetectionAgent
            pass
        return detect_changes
```

#### 2. Enhanced Financial Extraction Agent

**Location**: `app/agents/dociq_financial_extraction_agent.py`

**Enhancement**: Extends existing `FinancialExtractionAgent` using PydanticAI for structured LLM interactions:
- PydanticAI agent with structured output validation
- Multi-document processing with tool calling
- Improved error handling and retry logic
- Integration with ChromaDB for embedding storage

**Key Features**:
```python
from pydantic_ai import Agent
from pydantic_ai.tools import Tool
from app.models.pydantic.dociq_financial_models import DocIQExtractionResult
from app.config.settings import settings

class DocIQFinancialExtractionAgent(BaseAgent):
    def __init__(self):
        # Initialize PydanticAI agent with configuration from environment
        self.pydantic_agent = Agent(
            model=settings.dociq.dociq_llm_model,
            result_type=DocIQExtractionResult,
            system_prompt=self._get_financial_extraction_prompt(),
            tools=[
                self._create_balance_sheet_tool(),
                self._create_income_statement_tool(),
                self._create_cash_flow_tool(),
                self._create_validation_tool()
            ]
        )
        
        # Store configuration for use in methods
        self.llm_provider = settings.dociq.dociq_llm_provider
        self.temperature = settings.dociq.dociq_llm_temperature
        self.max_tokens = settings.dociq.dociq_llm_max_tokens
        self.timeout = settings.dociq.dociq_llm_timeout
        self.strict_validation = settings.dociq.dociq_strict_validation
        
    async def extract_with_validation(self, document_path: str) -> DocIQExtractionResult:
        # Use PydanticAI for structured extraction with automatic validation
        result = await self.pydantic_agent.run(
            user_prompt=f"Extract financial data from document: {document_path}",
            message_history=[]
        )
        return result.data
        
    def _create_balance_sheet_tool(self) -> Tool:
        # PydanticAI tool for balance sheet extraction
        @Tool
        async def extract_balance_sheet(content: str) -> BalanceSheetSchema:
            """Extract balance sheet data from document content"""
            # Implementation using structured extraction
            pass
        return extract_balance_sheet
        
    def _create_income_statement_tool(self) -> Tool:
        # PydanticAI tool for income statement extraction
        @Tool
        async def extract_income_statement(content: str) -> IncomeStatementSchema:
            """Extract income statement data from document content"""
            # Implementation using structured extraction
            pass
        return extract_income_statement
        
    def _create_cash_flow_tool(self) -> Tool:
        # PydanticAI tool for cash flow extraction
        @Tool
        async def extract_cash_flow(content: str) -> CashFlowStatementSchema:
            """Extract cash flow statement data from document content"""
            # Implementation using structured extraction
            pass
        return extract_cash_flow
        
    def _create_validation_tool(self) -> Tool:
        # PydanticAI tool for data validation
        @Tool
        async def validate_financial_data(data: Dict) -> Dict[str, Any]:
            """Validate extracted financial data for consistency"""
            # Implementation for cross-statement validation
            pass
        return validate_financial_data
```

#### 3. Embedding Generation Agent

**Location**: `app/agents/embedding_agent.py`

**Purpose**: Generate and store vector embeddings using ChromaDB with configuration from environment variables

**Key Features**:
```python
from app.config.settings import settings

class EmbeddingAgent(BaseAgent):
    def __init__(self, chromadb_client: ChromaClient):
        # Initialize with ChromaDB client and config from environment
        self.embedding_model = settings.dociq_embedding_model
        self.embedding_provider = settings.dociq_embedding_provider
        self.chunk_size = settings.dociq_chunk_size
        self.chunk_overlap = settings.dociq_chunk_overlap
        
    async def generate_document_embeddings(self, document_id: str, content: str) -> Dict[str, Any]:
        # Generate embeddings using configured model and provider
        
    async def store_embeddings(self, document_id: str, embeddings: List[float], metadata: Dict) -> str:
        # Store embeddings in ChromaDB with metadata
        
    async def create_collection(self, collection_name: str) -> str:
        # Create ChromaDB collection for document type
```

#### 4. Change Detection Agent

**Location**: `app/agents/change_detection_agent.py`

**Purpose**: Detect and analyze changes between document versions using PydanticAI

**Key Features**:
```python
from pydantic_ai import Agent
from pydantic_ai.tools import Tool
from app.models.pydantic.dociq_financial_models import ChangeDetectionResult
from app.config.settings import settings

class ChangeDetectionAgent(BaseAgent):
    def __init__(self):
        # Initialize PydanticAI agent with configuration from environment
        self.pydantic_agent = Agent(
            model=settings.dociq.dociq_llm_model,
            result_type=ChangeDetectionResult,
            system_prompt=self._get_change_detection_prompt(),
            tools=[
                self._create_comparison_tool(),
                self._create_significance_analysis_tool(),
                self._create_summary_generation_tool()
            ]
        )
        
        # Store change detection configuration
        self.change_threshold = settings.dociq.dociq_change_threshold
        self.significance_levels = settings.dociq.dociq_significance_levels
        self.enable_trend_analysis = settings.dociq.dociq_enable_trend_analysis
    
    async def compare_financial_statements(self, doc1_id: str, doc2_id: str) -> ChangeDetectionResult:
        # Use PydanticAI for intelligent change detection
        result = await self.pydantic_agent.run(
            user_prompt=f"Compare financial documents {doc1_id} and {doc2_id}",
            message_history=[],
            deps={'doc1_id': doc1_id, 'doc2_id': doc2_id}
        )
        return result.data
    
    def _create_comparison_tool(self) -> Tool:
        @Tool
        async def compare_financial_data(old_data: Dict, new_data: Dict) -> List[Dict]:
            """Compare financial metrics between two datasets"""
            # Implementation for detailed financial comparison
            pass
        return compare_financial_data
    
    def _create_significance_analysis_tool(self) -> Tool:
        @Tool
        async def analyze_change_significance(changes: List[Dict]) -> List[Dict]:
            """Analyze the significance level of detected changes"""
            # Implementation for significance analysis
            pass
        return analyze_change_significance
    
    def _create_summary_generation_tool(self) -> Tool:
        @Tool
        async def generate_change_summary(changes: List[Dict]) -> Dict[str, Any]:
            """Generate human-readable summary of changes"""
            # Implementation for summary generation
            pass
        return generate_change_summary
```

#### 5. Q&A Agent

**Location**: `app/agents/qa_agent.py`

**Purpose**: Handle natural language queries using vector search and PydanticAI

**Key Features**:
```python
from pydantic_ai import Agent
from pydantic_ai.tools import Tool
from app.models.pydantic.dociq_financial_models import QAAnswer
from app.config.settings import settings

class QAAgent(BaseAgent):
    def __init__(self, chromadb_client: ChromaClient):
        # Initialize PydanticAI agent with configuration from environment
        self.pydantic_agent = Agent(
            model=settings.dociq.dociq_llm_model,
            result_type=QAAnswer,
            system_prompt=self._get_qa_system_prompt(),
            tools=[
                self._create_vector_search_tool(chromadb_client),
                self._create_citation_tool(),
                self._create_follow_up_tool()
            ]
        )
        
        # Store Q&A specific configuration
        self.max_context_length = settings.dociq.dociq_qa_max_context_length
        self.similarity_threshold = settings.dociq.dociq_qa_similarity_threshold
        self.max_results = settings.dociq.dociq_qa_max_results
        self.enable_follow_ups = settings.dociq.dociq_qa_enable_follow_ups
        
    async def answer_question(self, question: str, document_ids: List[str]) -> QAAnswer:
        # Use PydanticAI for structured Q&A with automatic citation
        result = await self.pydantic_agent.run(
            user_prompt=question,
            message_history=[],
            deps={'document_ids': document_ids}
        )
        return result.data
        
    def _create_vector_search_tool(self, chromadb_client: ChromaClient) -> Tool:
        @Tool
        async def search_documents(query: str, document_ids: List[str]) -> List[Dict]:
            """Search relevant content in documents using vector similarity"""
            # ChromaDB vector search implementation
            collection = chromadb_client.get_collection("financial_documents")
            results = collection.query(
                query_texts=[query],
                where={"document_id": {"$in": document_ids}},
                n_results=10
            )
            return results
        return search_documents
        
    def _create_citation_tool(self) -> Tool:
        @Tool
        async def generate_citations(content: List[Dict], answer: str) -> List[Dict]:
            """Generate proper citations for answer sources"""
            # Implementation for citation generation
            pass
        return generate_citations
        
    def _create_follow_up_tool(self) -> Tool:
        @Tool
        async def suggest_follow_ups(question: str, answer: str) -> List[str]:
            """Suggest relevant follow-up questions"""
            # Implementation for follow-up question generation
            pass
        return suggest_follow_ups
```

### API Endpoints

The DocIQ™ API endpoints are organized under a dedicated `app/api/dociq/` folder structure for better organization and maintainability.

#### API Structure

```
app/api/dociq/
├── __init__.py
├── main.py              # DocIQ router registration
├── documents.py         # Document management endpoints
├── extraction.py        # Financial extraction endpoints
├── comparison.py        # Change detection endpoints
├── qa.py               # Q&A endpoints
└── dependencies.py      # DocIQ-specific dependencies
```

#### 1. Document Management API

**Location**: `app/api/dociq/documents.py`

```python
from fastapi import APIRouter, UploadFile, Depends
from typing import Optional, List

router = APIRouter(prefix="/dociq/documents", tags=["DocIQ Documents"])

@router.post("/upload")
async def upload_document(file: UploadFile, document_type: str = "financial")

@router.get("/")
async def list_documents(document_type: Optional[str] = None)

@router.get("/{document_id}")
async def get_document(document_id: str)

@router.delete("/{document_id}")
async def delete_document(document_id: str)

@router.get("/{document_id}/status")
async def get_processing_status(document_id: str)
```

#### 2. Financial Extraction API

**Location**: `app/api/dociq/extraction.py`

```python
from fastapi import APIRouter, Depends
from typing import List

router = APIRouter(prefix="/dociq/extraction", tags=["DocIQ Extraction"])

@router.post("/")
async def extract_financial_data(document_id: str, extraction_config: ExtractionConfig)

@router.get("/{job_id}")
async def get_extraction_status(job_id: str)

@router.get("/{job_id}/results")
async def get_extraction_results(job_id: str)

@router.post("/{job_id}/export")
async def export_extraction_results(job_id: str, format: str = "json")

@router.get("/{job_id}/validation")
async def get_validation_results(job_id: str)
```

#### 3. Change Detection API

**Location**: `app/api/dociq/comparison.py`

```python
from fastapi import APIRouter, Depends
from typing import List

router = APIRouter(prefix="/dociq/comparison", tags=["DocIQ Comparison"])

@router.post("/")
async def compare_documents(document_ids: List[str])

@router.get("/{comparison_id}")
async def get_comparison_results(comparison_id: str)

@router.get("/{comparison_id}/summary")
async def get_change_summary(comparison_id: str)

@router.get("/{comparison_id}/export")
async def export_comparison_results(comparison_id: str, format: str = "json")
```

#### 4. Q&A API

**Location**: `app/api/dociq/qa.py`

```python
from fastapi import APIRouter, Depends
from typing import List

router = APIRouter(prefix="/dociq/qa", tags=["DocIQ Q&A"])

@router.post("/ask")
async def ask_question(question: str, document_ids: List[str])

@router.get("/history")
async def get_qa_history(user_id: str)

@router.post("/feedback")
async def provide_feedback(question_id: str, feedback: QAFeedback)

@router.get("/questions/{question_id}")
async def get_question_details(question_id: str)

@router.delete("/questions/{question_id}")
async def delete_question(question_id: str)
```

#### 5. DocIQ Main Router

**Location**: `app/api/dociq/main.py`

```python
from fastapi import APIRouter
from app.api.dociq import documents, extraction, comparison, qa

# Create main DocIQ router
dociq_router = APIRouter(prefix="/api/dociq", tags=["DocIQ"])

# Include all DocIQ sub-routers
dociq_router.include_router(documents.router)
dociq_router.include_router(extraction.router)
dociq_router.include_router(comparison.router)
dociq_router.include_router(qa.router)
```

#### 6. Integration with Main API

**Location**: `app/api/main.py` (Enhanced)

```python
from app.api.dociq.main import dociq_router

# Add to existing FastAPI app
app.include_router(dociq_router)
```

#### 7. DocIQ Dependencies

**Location**: `app/api/dociq/dependencies.py`

```python
from fastapi import Depends, HTTPException
from app.db.mongodb import mongodb_client
from app.services.dociq_service import DocIQService
from app.agents.dociq_orchestrator import DocIQOrchestrator

async def get_dociq_service() -> DocIQService:
    """Dependency to get DocIQ service instance"""
    return DocIQService(mongodb_client)

async def get_dociq_orchestrator() -> DocIQOrchestrator:
    """Dependency to get DocIQ orchestrator instance"""
    return DocIQOrchestrator()

async def validate_document_access(document_id: str, user_id: str = Depends(get_current_user)):
    """Validate user has access to document"""
    # Implementation for document access validation
    pass
```

## Data Models

### Enhanced Pydantic Schemas

#### 1. Comprehensive Financial Statement Schemas

**Location**: `app/models/pydantic/dociq_financial_models.py`

```python
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, List, Union
from decimal import Decimal
from datetime import date

class BalanceSheetSchema(BaseModel):
    """Comprehensive Balance Sheet schema with validation"""
    
    # Assets
    current_assets: Optional[Dict[str, Union[Decimal, str]]] = Field(default_factory=dict)
    cash_and_equivalents: Optional[Decimal] = None
    accounts_receivable: Optional[Decimal] = None
    inventory: Optional[Decimal] = None
    prepaid_expenses: Optional[Decimal] = None
    total_current_assets: Optional[Decimal] = None
    
    non_current_assets: Optional[Dict[str, Union[Decimal, str]]] = Field(default_factory=dict)
    property_plant_equipment: Optional[Decimal] = None
    intangible_assets: Optional[Decimal] = None
    goodwill: Optional[Decimal] = None
    investments: Optional[Decimal] = None
    total_non_current_assets: Optional[Decimal] = None
    
    total_assets: Optional[Decimal] = None
    
    # Liabilities
    current_liabilities: Optional[Dict[str, Union[Decimal, str]]] = Field(default_factory=dict)
    accounts_payable: Optional[Decimal] = None
    short_term_debt: Optional[Decimal] = None
    accrued_liabilities: Optional[Decimal] = None
    total_current_liabilities: Optional[Decimal] = None
    
    non_current_liabilities: Optional[Dict[str, Union[Decimal, str]]] = Field(default_factory=dict)
    long_term_debt: Optional[Decimal] = None
    deferred_tax_liabilities: Optional[Decimal] = None
    total_non_current_liabilities: Optional[Decimal] = None
    
    total_liabilities: Optional[Decimal] = None
    
    # Equity
    shareholders_equity: Optional[Dict[str, Union[Decimal, str]]] = Field(default_factory=dict)
    common_stock: Optional[Decimal] = None
    retained_earnings: Optional[Decimal] = None
    additional_paid_in_capital: Optional[Decimal] = None
    total_shareholders_equity: Optional[Decimal] = None
    
    # Metadata
    period_end_date: Optional[date] = None
    currency: Optional[str] = "USD"
    reporting_standard: Optional[str] = None  # GAAP, IFRS, etc.
    
    @validator('total_assets', 'total_liabilities', 'total_shareholders_equity')
    def validate_balance_equation(cls, v, values):
        """Validate that Assets = Liabilities + Equity"""
        if all(x is not None for x in [values.get('total_assets'), values.get('total_liabilities'), v]):
            if values['total_assets'] != values['total_liabilities'] + v:
                raise ValueError("Balance sheet equation not satisfied: Assets ≠ Liabilities + Equity")
        return v

class IncomeStatementSchema(BaseModel):
    """Comprehensive Income Statement schema with validation"""
    
    # Revenue
    revenue: Optional[Decimal] = None
    cost_of_revenue: Optional[Decimal] = None
    gross_profit: Optional[Decimal] = None
    
    # Operating Expenses
    operating_expenses: Optional[Dict[str, Union[Decimal, str]]] = Field(default_factory=dict)
    research_development: Optional[Decimal] = None
    sales_marketing: Optional[Decimal] = None
    general_administrative: Optional[Decimal] = None
    total_operating_expenses: Optional[Decimal] = None
    
    # Operating Income
    operating_income: Optional[Decimal] = None
    
    # Non-Operating Items
    interest_income: Optional[Decimal] = None
    interest_expense: Optional[Decimal] = None
    other_income: Optional[Decimal] = None
    
    # Pre-tax and Tax
    income_before_tax: Optional[Decimal] = None
    tax_expense: Optional[Decimal] = None
    
    # Net Income
    net_income: Optional[Decimal] = None
    
    # Per Share Data
    basic_eps: Optional[Decimal] = None
    diluted_eps: Optional[Decimal] = None
    weighted_average_shares_basic: Optional[Decimal] = None
    weighted_average_shares_diluted: Optional[Decimal] = None
    
    # Metadata
    period_start_date: Optional[date] = None
    period_end_date: Optional[date] = None
    currency: Optional[str] = "USD"
    reporting_standard: Optional[str] = None

class CashFlowStatementSchema(BaseModel):
    """Comprehensive Cash Flow Statement schema with validation"""
    
    # Operating Activities
    operating_activities: Optional[Dict[str, Union[Decimal, str]]] = Field(default_factory=dict)
    net_income: Optional[Decimal] = None
    depreciation_amortization: Optional[Decimal] = None
    stock_based_compensation: Optional[Decimal] = None
    changes_working_capital: Optional[Decimal] = None
    net_cash_from_operating: Optional[Decimal] = None
    
    # Investing Activities
    investing_activities: Optional[Dict[str, Union[Decimal, str]]] = Field(default_factory=dict)
    capital_expenditures: Optional[Decimal] = None
    acquisitions: Optional[Decimal] = None
    investments: Optional[Decimal] = None
    net_cash_from_investing: Optional[Decimal] = None
    
    # Financing Activities
    financing_activities: Optional[Dict[str, Union[Decimal, str]]] = Field(default_factory=dict)
    debt_issuance: Optional[Decimal] = None
    debt_repayment: Optional[Decimal] = None
    dividends_paid: Optional[Decimal] = None
    share_repurchases: Optional[Decimal] = None
    net_cash_from_financing: Optional[Decimal] = None
    
    # Net Change in Cash
    net_change_in_cash: Optional[Decimal] = None
    cash_beginning_period: Optional[Decimal] = None
    cash_end_period: Optional[Decimal] = None
    
    # Metadata
    period_start_date: Optional[date] = None
    period_end_date: Optional[date] = None
    currency: Optional[str] = "USD"
    reporting_standard: Optional[str] = None

class DocIQExtractionResult(BaseModel):
    """Complete DocIQ extraction result with all financial statements"""
    
    document_id: str
    document_type: str
    company_name: Optional[str] = None
    filing_date: Optional[date] = None
    period_end_date: Optional[date] = None
    
    balance_sheet: Optional[BalanceSheetSchema] = None
    income_statement: Optional[IncomeStatementSchema] = None
    cash_flow_statement: Optional[CashFlowStatementSchema] = None
    
    extraction_metadata: Dict[str, Any] = Field(default_factory=dict)
    validation_errors: List[str] = Field(default_factory=list)
    confidence_scores: Dict[str, float] = Field(default_factory=dict)
    
    created_at: Optional[date] = None
    updated_at: Optional[date] = None
```

#### 2. Change Detection Models

```python
class FinancialChange(BaseModel):
    """Represents a change in financial data"""
    
    metric_name: str
    old_value: Optional[Union[Decimal, str]] = None
    new_value: Optional[Union[Decimal, str]] = None
    change_type: str  # "added", "modified", "deleted"
    change_amount: Optional[Decimal] = None
    change_percentage: Optional[float] = None
    significance_level: str  # "low", "medium", "high"

class ChangeDetectionResult(BaseModel):
    """Complete change detection result"""
    
    comparison_id: str
    document1_id: str
    document2_id: str
    changes: List[FinancialChange]
    summary: Dict[str, Any]
    created_at: date
```

#### 3. Q&A Models

```python
class QAQuestion(BaseModel):
    """Q&A question model"""
    
    question_id: str
    question_text: str
    document_ids: List[str]
    user_id: str
    created_at: date

class QAAnswer(BaseModel):
    """Q&A answer model with citations"""
    
    answer_id: str
    question_id: str
    answer_text: str
    confidence_score: float
    sources: List[Dict[str, Any]]  # Document references and page numbers
    created_at: date

class QAFeedback(BaseModel):
    """User feedback on Q&A responses"""
    
    question_id: str
    rating: int  # 1-5 scale
    feedback_text: Optional[str] = None
    user_id: str
```

### Database Schemas

#### 1. MongoDB Collections

**Documents Collection**:
```python
{
    "_id": ObjectId,
    "document_id": str,
    "filename": str,
    "document_type": str,  # "financial", "healthcare", etc.
    "file_path": str,
    "file_size": int,
    "upload_date": datetime,
    "processing_status": str,  # "uploaded", "processing", "completed", "failed"
    "metadata": {
        "company_name": str,
        "filing_date": date,
        "document_subtype": str,  # "10-K", "10-Q", "annual-report"
    },
    "created_at": datetime,
    "updated_at": datetime
}
```

**Extractions Collection**:
```python
{
    "_id": ObjectId,
    "extraction_id": str,
    "document_id": str,
    "extraction_type": str,  # "financial"
    "extraction_result": DocIQExtractionResult,
    "processing_time": float,
    "agent_version": str,
    "created_at": datetime,
    "updated_at": datetime
}
```

**Comparisons Collection**:
```python
{
    "_id": ObjectId,
    "comparison_id": str,
    "document_ids": List[str],
    "comparison_result": ChangeDetectionResult,
    "created_at": datetime
}
```

**QA History Collection**:
```python
{
    "_id": ObjectId,
    "question_id": str,
    "user_id": str,
    "question": QAQuestion,
    "answer": QAAnswer,
    "feedback": Optional[QAFeedback],
    "created_at": datetime
}
```

#### 2. ChromaDB Collections

**Financial Documents Collection**:
- Collection Name: `financial_documents`
- Embedding Model: `text-embedding-ada-002` or similar
- Metadata Fields:
  - `document_id`: str
  - `company_name`: str
  - `document_type`: str
  - `section_type`: str (e.g., "balance_sheet", "income_statement")
  - `page_number`: int
  - `filing_date`: str

## Error Handling

### Validation Error Handling

1. **Schema Validation Errors**:
   - Capture Pydantic validation errors
   - Provide detailed error messages with field-specific feedback
   - Implement retry logic with corrected prompts

2. **Data Consistency Errors**:
   - Validate financial statement relationships (e.g., balance sheet equation)
   - Flag inconsistencies for manual review
   - Implement confidence scoring for extracted data

3. **Processing Errors**:
   - Handle document parsing failures gracefully
   - Implement fallback extraction methods
   - Provide detailed error logs for troubleshooting

### Agent Error Handling

1. **Agent Failure Recovery**:
   - Implement retry logic with exponential backoff
   - Graceful degradation when agents fail
   - Comprehensive error logging and monitoring

2. **LLM Provider Failures**:
   - Fallback to alternative LLM providers
   - Rate limiting and quota management
   - Error classification and appropriate responses

## Testing Strategy

### Unit Testing

1. **Pydantic Schema Testing**:
   - Test schema validation with valid and invalid data
   - Test field constraints and validators
   - Test serialization and deserialization

2. **Agent Testing**:
   - Mock external dependencies (LLM, ChromaDB, MongoDB)
   - Test agent execution flows
   - Test error handling and recovery

3. **API Testing**:
   - Test all endpoint functionality
   - Test authentication and authorization
   - Test error responses and edge cases

### Integration Testing

1. **End-to-End Workflow Testing**:
   - Test complete document processing pipeline
   - Test multi-agent orchestration
   - Test data consistency across components

2. **Database Integration Testing**:
   - Test MongoDB operations
   - Test ChromaDB vector operations
   - Test data migration and backup procedures

3. **Frontend Integration Testing**:
   - Test React component interactions
   - Test API integration
   - Test user workflows and edge cases

### Performance Testing

1. **Load Testing**:
   - Test system performance under high document volume
   - Test concurrent user scenarios
   - Test database query performance

2. **Scalability Testing**:
   - Test horizontal scaling capabilities
   - Test resource utilization and optimization
   - Test system limits and bottlenecks

This design provides a comprehensive foundation for implementing the DocIQ™ Financial Extraction module while maintaining consistency with the existing platform architecture and ensuring high-quality, validated financial data extraction.