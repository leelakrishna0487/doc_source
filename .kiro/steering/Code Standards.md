---
inclusion: manual
---

# 🧑‍💻 Code Standards & Engineering Practices

## 🎯 Core Principles

### Code Quality First

- Write code that is readable, maintainable, and self-documenting
- Prioritize clarity over cleverness
- Follow established conventions for the language/framework being used
- Keep functions focused and under 50 lines when possible

### Security by Design

- Never hardcode secrets or sensitive data
- Validate all inputs at system boundaries
- Use principle of least privilege
- Implement proper error handling without exposing internal details

### Performance Awareness

- Write efficient code but optimize only when necessary
- Cache expensive operations appropriately
- Consider memory usage and resource constraints
- Profile before optimizing

## 🐍 Python Standards

### Code Style

- Follow PEP 8 style guidelines with 4-space indentation
- Use descriptive variable names with snake_case
- Include docstrings for all public functions and classes
- Use type hints for function parameters and return values
- Use Pydantic models for data validation and type safety
- Prefer list comprehensions over loops when readable

### Example Function Structure

```python
from typing import List, Optional
from pydantic import BaseModel

def process_financial_document(
    document_path: str,
    extraction_config: ExtractionConfig,
    output_format: str = "json"
) -> Optional[FinancialData]:
    """
    Process a financial document and extract structured data.

    Args:
        document_path: Path to the document file
        extraction_config: Configuration for extraction process
        output_format: Output format (json, xml, csv)

    Returns:
        Extracted financial data or None if processing fails

    Raises:
        DocumentProcessingError: If document cannot be processed
        ValidationError: If extracted data fails validation
    """
    # Implementation here
    pass
```

### Import Organization

```python
# Standard library imports
import os
import sys
from typing import List, Dict, Optional

# Third-party imports
import pandas as pd
from pydantic import BaseModel
from fastapi import FastAPI

# Local application imports
from app.models.pydantic.financial_models import FinancialData
from app.services.extraction_service import ExtractionService
from app.utils.logger import get_logger
```

## 🌐 JavaScript/TypeScript Standards

### Code Style

- Use consistent indentation (2 or 4 spaces)
- Prefer const/let over var
- Use meaningful variable names with camelCase
- Include JSDoc comments for complex functions
- Use async/await over Promise chains when possible

### Example Function Structure

```typescript
/**
 * Processes financial document data and returns structured results
 * @param documentData - Raw document data to process
 * @param options - Processing configuration options
 * @returns Promise resolving to processed financial data
 */
async function processFinancialData(
  documentData: DocumentData,
  options: ProcessingOptions = {}
): Promise<FinancialResult> {
  // Implementation here
}
```

## 🚨 MANDATORY: shadcn/ui Frontend Standards

### Critical Component Development Rules

#### shadcn/ui Component Usage (ENFORCED)
- **ALWAYS use shadcn/ui components** for ALL UI elements
- **NEVER create custom Button, Input, Card, etc.** when shadcn/ui provides them
- **Use lowercase import paths**: `@/components/ui/button` (NOT `@/components/ui/Button`)
- **Follow shadcn/ui composition patterns** for complex components
- **Use shadcn/ui blocks** for dashboard, form, and table layouts

#### Required Import Pattern
```typescript
// ✅ CORRECT - Always use this pattern
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { 
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'

// ❌ FORBIDDEN - Never use these patterns
import { Button } from '@/components/ui/Button' // Capital B is wrong
import { Card } from '@/components/ui/Card'     // Capital C is wrong
const CustomButton = () => <button>...</button> // Custom components forbidden
```

#### Component Development Standards
```typescript
// ✅ CORRECT - Compose business logic with shadcn/ui
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'

interface JobCardProps {
  job: Job
  onView: (id: string) => void
}

const JobCard: React.FC<JobCardProps> = ({ job, onView }) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
      <CardTitle className="text-sm font-medium">{job.name}</CardTitle>
      <Badge variant={job.status === 'running' ? 'default' : 'secondary'}>
        {job.status}
      </Badge>
    </CardHeader>
    <CardContent>
      <div className="space-y-2">
        <Progress value={job.progress} className="w-full" />
        <div className="flex justify-between text-sm text-muted-foreground">
          <span>{job.progress}% complete</span>
          <span>{job.documentsProcessed} docs</span>
        </div>
        <Button 
          onClick={() => onView(job.id)} 
          variant="outline" 
          size="sm"
          className="w-full"
        >
          View Details
        </Button>
      </div>
    </CardContent>
  </Card>
)

// ❌ FORBIDDEN - Never create custom UI components
const CustomJobCard = ({ job }) => (
  <div className="custom-card">
    <button className="custom-button">View</button>
  </div>
)
```

#### Form Development Standards
```typescript
// ✅ CORRECT - Use shadcn/ui with react-hook-form
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { 
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

const jobSchema = z.object({
  name: z.string().min(1, 'Job name is required'),
  priority: z.enum(['low', 'medium', 'high']),
  description: z.string().optional(),
})

type JobFormData = z.infer<typeof jobSchema>

const JobForm: React.FC = () => {
  const { register, handleSubmit, formState: { errors } } = useForm<JobFormData>({
    resolver: zodResolver(jobSchema)
  })

  const onSubmit = (data: JobFormData) => {
    // Handle form submission
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Create Job</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="name">Job Name</Label>
            <Input 
              id="name" 
              {...register('name')}
              placeholder="Enter job name"
              className={errors.name ? 'border-red-500' : ''}
            />
            {errors.name && (
              <p className="text-sm text-red-500">{errors.name.message}</p>
            )}
          </div>
          
          <div className="space-y-2">
            <Label>Priority</Label>
            <Select>
              <SelectTrigger>
                <SelectValue placeholder="Select priority" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="low">Low</SelectItem>
                <SelectItem value="medium">Medium</SelectItem>
                <SelectItem value="high">High</SelectItem>
              </SelectContent>
            </Select>
          </div>
          
          <Button type="submit" className="w-full">
            Create Job
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
```

#### Data Table Standards
```typescript
// ✅ CORRECT - Use shadcn/ui Table components
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

interface JobsTableProps {
  jobs: Job[]
  onViewJob: (id: string) => void
}

const JobsTable: React.FC<JobsTableProps> = ({ jobs, onViewJob }) => (
  <Card>
    <CardHeader>
      <CardTitle>Recent Jobs</CardTitle>
    </CardHeader>
    <CardContent>
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Name</TableHead>
            <TableHead>Status</TableHead>
            <TableHead>Progress</TableHead>
            <TableHead>Actions</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {jobs.map((job) => (
            <TableRow key={job.id}>
              <TableCell className="font-medium">{job.name}</TableCell>
              <TableCell>
                <Badge variant={job.status === 'running' ? 'default' : 'secondary'}>
                  {job.status}
                </Badge>
              </TableCell>
              <TableCell>{job.progress}%</TableCell>
              <TableCell>
                <Button 
                  onClick={() => onViewJob(job.id)} 
                  variant="outline" 
                  size="sm"
                >
                  View
                </Button>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </CardContent>
  </Card>
)

// ❌ FORBIDDEN - Never create custom table components
const CustomTable = ({ data }) => (
  <table className="custom-table">
    <thead>
      <tr>
        <th>Name</th>
      </tr>
    </thead>
  </table>
)
```

#### TypeScript Integration with shadcn/ui
```typescript
// ✅ CORRECT - Use shadcn/ui component prop types
import { ButtonProps } from '@/components/ui/button'
import { CardProps } from '@/components/ui/card'

// Extend shadcn/ui component props when needed
interface CustomButtonProps extends ButtonProps {
  loading?: boolean
  icon?: React.ReactNode
}

const LoadingButton: React.FC<CustomButtonProps> = ({ 
  loading, 
  icon, 
  children, 
  disabled,
  ...props 
}) => (
  <Button 
    {...props} 
    disabled={disabled || loading}
    className={`${props.className} ${loading ? 'opacity-50' : ''}`}
  >
    {loading ? (
      <div className="animate-spin mr-2">⏳</div>
    ) : icon ? (
      <span className="mr-2">{icon}</span>
    ) : null}
    {children}
  </Button>
)
```

#### Styling Guidelines with shadcn/ui
```typescript
// ✅ CORRECT - Use Tailwind for layout, shadcn/ui for components
const Dashboard = () => (
  <div className="container mx-auto p-6 space-y-6"> {/* Layout with Tailwind */}
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4"> {/* Grid layout */}
      <Card> {/* shadcn/ui component */}
        <CardHeader>
          <CardTitle>Metrics</CardTitle>
        </CardHeader>
        <CardContent>
          <Button variant="default" size="sm"> {/* shadcn/ui variants */}
            View Details
          </Button>
        </CardContent>
      </Card>
    </div>
  </div>
)

// ❌ FORBIDDEN - Never override shadcn/ui component styles
const BadDashboard = () => (
  <div>
    <Button className="bg-red-500 hover:bg-red-600"> {/* Overriding shadcn/ui styles */}
      Bad Button
    </Button>
  </div>
)
```

## 📝 General Naming Conventions

### Variables and Functions

- Use descriptive names that explain purpose
- Avoid abbreviations unless they're widely understood
- Use verbs for functions, nouns for variables

```python
# Good
def extract_financial_metrics(document: Document) -> FinancialMetrics:
    quarterly_revenue = document.get_revenue_data()
    return process_metrics(quarterly_revenue)

# Avoid
def ext_fin_met(doc):
    qr = doc.get_rev()
    return proc_met(qr)
```

### Constants and Configuration

- Use UPPER_SNAKE_CASE for true constants
- Group related constants in configuration classes

```python
# Constants
MAX_RETRY_ATTEMPTS = 3
DEFAULT_TIMEOUT_SECONDS = 30

# Configuration classes
class CrawlingConfig(BaseModel):
    max_depth: int = 3
    max_pages: int = 100
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS
```

### Classes and Types

- Use PascalCase for classes
- Use descriptive names that indicate purpose

```python
class FinancialDocumentProcessor:
    """Processes financial documents and extracts structured data."""

class DocumentExtractionResult(BaseModel):
    """Result of document extraction process."""
```

## 🔒 Security Guidelines

### Environment Variables and Secrets

```python
import os
from typing import Optional

# Good - Use environment variables
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///default.db")

# Never do this
# OPENAI_API_KEY = "sk-1234567890abcdef"  # Hardcoded secret
```

### Input Validation

```python
from pydantic import BaseModel, validator
from typing import List

class CrawlRequest(BaseModel):
    urls: List[str]
    max_depth: int = 3

    @validator('urls')
    def validate_urls(cls, v):
        if not v:
            raise ValueError('At least one URL is required')
        for url in v:
            if not url.startswith(('http://', 'https://')):
                raise ValueError(f'Invalid URL format: {url}')
        return v

    @validator('max_depth')
    def validate_max_depth(cls, v):
        if v < 1 or v > 10:
            raise ValueError('Max depth must be between 1 and 10')
        return v
```

### Error Handling

```python
import logging
from typing import Optional

logger = logging.getLogger(__name__)

def safe_document_processing(document_path: str) -> Optional[ProcessedDocument]:
    """
    Safely process a document with proper error handling.
    """
    try:
        # Process document
        result = process_document(document_path)
        logger.info(f"Successfully processed document: {document_path}")
        return result

    except FileNotFoundError:
        logger.error(f"Document not found: {document_path}")
        return None

    except ValidationError as e:
        logger.error(f"Validation failed for {document_path}: {e}")
        return None

    except Exception as e:
        logger.error(f"Unexpected error processing {document_path}: {e}")
        return None
```

## 🧪 Testing Standards

### Python Test Structure

```python
import pytest
from unittest.mock import Mock, patch
from app.agents.crawling_agent import CrawlingAgent

class TestCrawlingAgent:
    """Test suite for CrawlingAgent."""

    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.agent = CrawlingAgent(base_urls=["https://example.com"])

    def test_crawl_single_page_success(self):
        """Test successful single page crawling."""
        # Arrange
        expected_result = {"url": "https://example.com", "content": "test"}

        # Act
        with patch('app.agents.crawling_agent.AsyncWebCrawler') as mock_crawler:
            mock_crawler.return_value.__aenter__.return_value.arun.return_value.success = True
            result = self.agent.crawl()

        # Assert
        assert result is not None
        assert len(result) > 0

    def test_crawl_handles_network_error(self):
        """Test that crawling handles network errors gracefully."""
        # Test implementation
        pass

    @pytest.mark.asyncio
    async def test_async_crawl_method(self):
        """Test async crawling method."""
        # Test implementation
        pass
```

### Frontend Testing with shadcn/ui (MANDATORY)

#### Component Testing Standards
```typescript
// ✅ CORRECT - Test shadcn/ui component interactions
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { vi } from 'vitest'
import { JobCard } from '@/components/JobCard'
import type { Job } from '@/types/job'

describe('JobCard', () => {
  const mockJob: Job = {
    id: '1',
    name: 'Test Job',
    status: 'running',
    progress: 75,
    documentsProcessed: 10
  }

  const mockOnView = vi.fn()

  beforeEach(() => {
    mockOnView.mockClear()
  })

  it('renders job information correctly', () => {
    render(<JobCard job={mockJob} onView={mockOnView} />)
    
    // Test shadcn/ui Card component content
    expect(screen.getByText('Test Job')).toBeInTheDocument()
    expect(screen.getByText('running')).toBeInTheDocument()
    expect(screen.getByText('75% complete')).toBeInTheDocument()
    expect(screen.getByText('10 docs')).toBeInTheDocument()
  })

  it('calls onView when button is clicked', async () => {
    render(<JobCard job={mockJob} onView={mockOnView} />)
    
    // Test shadcn/ui Button component interaction
    const viewButton = screen.getByRole('button', { name: /view details/i })
    fireEvent.click(viewButton)
    
    await waitFor(() => {
      expect(mockOnView).toHaveBeenCalledWith('1')
    })
  })

  it('displays correct badge variant based on status', () => {
    const runningJob = { ...mockJob, status: 'running' as const }
    const { rerender } = render(<JobCard job={runningJob} onView={mockOnView} />)
    
    // Test shadcn/ui Badge component variants
    let badge = screen.getByText('running')
    expect(badge).toHaveClass('bg-primary') // Default variant
    
    const completedJob = { ...mockJob, status: 'completed' as const }
    rerender(<JobCard job={completedJob} onView={mockOnView} />)
    
    badge = screen.getByText('completed')
    expect(badge).toHaveClass('bg-secondary') // Secondary variant
  })

  it('renders progress bar with correct value', () => {
    render(<JobCard job={mockJob} onView={mockOnView} />)
    
    // Test shadcn/ui Progress component
    const progressBar = screen.getByRole('progressbar')
    expect(progressBar).toHaveAttribute('aria-valuenow', '75')
  })
})
```

#### Form Testing with shadcn/ui
```typescript
// ✅ CORRECT - Test shadcn/ui form components
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { vi } from 'vitest'
import { JobForm } from '@/components/forms/JobForm'

describe('JobForm', () => {
  const mockOnSubmit = vi.fn()

  beforeEach(() => {
    mockOnSubmit.mockClear()
  })

  it('renders all form fields correctly', () => {
    render(<JobForm onSubmit={mockOnSubmit} />)
    
    // Test shadcn/ui form components
    expect(screen.getByLabelText(/job name/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/priority/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /create job/i })).toBeInTheDocument()
  })

  it('validates required fields', async () => {
    render(<JobForm onSubmit={mockOnSubmit} />)
    
    // Test shadcn/ui Input validation
    const submitButton = screen.getByRole('button', { name: /create job/i })
    fireEvent.click(submitButton)
    
    await waitFor(() => {
      expect(screen.getByText('Job name is required')).toBeInTheDocument()
    })
    
    expect(mockOnSubmit).not.toHaveBeenCalled()
  })

  it('submits form with valid data', async () => {
    render(<JobForm onSubmit={mockOnSubmit} />)
    
    // Test shadcn/ui Input interaction
    const nameInput = screen.getByLabelText(/job name/i)
    fireEvent.change(nameInput, { target: { value: 'Test Job' } })
    
    // Test shadcn/ui Select interaction
    const prioritySelect = screen.getByRole('combobox')
    fireEvent.click(prioritySelect)
    
    await waitFor(() => {
      const highOption = screen.getByText('High')
      fireEvent.click(highOption)
    })
    
    // Test shadcn/ui Button submission
    const submitButton = screen.getByRole('button', { name: /create job/i })
    fireEvent.click(submitButton)
    
    await waitFor(() => {
      expect(mockOnSubmit).toHaveBeenCalledWith({
        name: 'Test Job',
        priority: 'high'
      })
    })
  })
})
```

#### Table Testing with shadcn/ui
```typescript
// ✅ CORRECT - Test shadcn/ui Table components
import { render, screen, fireEvent } from '@testing-library/react'
import { vi } from 'vitest'
import { JobsTable } from '@/components/JobsTable'
import type { Job } from '@/types/job'

describe('JobsTable', () => {
  const mockJobs: Job[] = [
    { id: '1', name: 'Job 1', status: 'running', progress: 50 },
    { id: '2', name: 'Job 2', status: 'completed', progress: 100 }
  ]

  const mockOnViewJob = vi.fn()

  beforeEach(() => {
    mockOnViewJob.mockClear()
  })

  it('renders table with correct headers', () => {
    render(<JobsTable jobs={mockJobs} onViewJob={mockOnViewJob} />)
    
    // Test shadcn/ui Table structure
    expect(screen.getByRole('columnheader', { name: /name/i })).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: /status/i })).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: /progress/i })).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: /actions/i })).toBeInTheDocument()
  })

  it('renders job data in table rows', () => {
    render(<JobsTable jobs={mockJobs} onViewJob={mockOnViewJob} />)
    
    // Test shadcn/ui TableCell content
    expect(screen.getByRole('cell', { name: 'Job 1' })).toBeInTheDocument()
    expect(screen.getByRole('cell', { name: 'Job 2' })).toBeInTheDocument()
    expect(screen.getByText('50%')).toBeInTheDocument()
    expect(screen.getByText('100%')).toBeInTheDocument()
  })

  it('calls onViewJob when view button is clicked', () => {
    render(<JobsTable jobs={mockJobs} onViewJob={mockOnViewJob} />)
    
    // Test shadcn/ui Button in table
    const viewButtons = screen.getAllByRole('button', { name: /view/i })
    fireEvent.click(viewButtons[0])
    
    expect(mockOnViewJob).toHaveBeenCalledWith('1')
  })
})
```

#### Testing Utilities for shadcn/ui
```typescript
// ✅ CORRECT - Create testing utilities for shadcn/ui components
import { render, RenderOptions } from '@testing-library/react'
import { ReactElement } from 'react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter } from 'react-router-dom'

// Custom render function with providers
const AllTheProviders = ({ children }: { children: React.ReactNode }) => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  })

  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        {children}
      </BrowserRouter>
    </QueryClientProvider>
  )
}

const customRender = (
  ui: ReactElement,
  options?: Omit<RenderOptions, 'wrapper'>
) => render(ui, { wrapper: AllTheProviders, ...options })

// Helper functions for shadcn/ui components
export const getByDataTestId = (testId: string) => 
  screen.getByTestId(testId)

export const findSelectOption = async (selectLabel: string, optionText: string) => {
  const select = screen.getByLabelText(selectLabel)
  fireEvent.click(select)
  return await screen.findByText(optionText)
}

export const fillForm = async (formData: Record<string, string>) => {
  for (const [label, value] of Object.entries(formData)) {
    const input = screen.getByLabelText(new RegExp(label, 'i'))
    fireEvent.change(input, { target: { value } })
  }
}

export * from '@testing-library/react'
export { customRender as render }
```

### Test Naming

- Use descriptive test names that explain what is being tested
- Follow pattern: `test_[method]_[scenario]_[expected_result]`
- Group related tests in classes
- For shadcn/ui components, test component behavior, not implementation

### Mocking and Fixtures

```python
@pytest.fixture
def sample_financial_document():
    """Fixture providing sample financial document data."""
    return {
        "filing_date": "2024-01-15",
        "revenue": 1000000,
        "expenses": 800000
    }

@patch('app.services.llm_service.openai_client')
def test_financial_extraction_with_mock_llm(mock_llm, sample_financial_document):
    """Test financial extraction with mocked LLM service."""
    # Test implementation
    pass
```

```typescript
// Frontend test fixtures for shadcn/ui components
export const mockJob: Job = {
  id: '1',
  name: 'Test Job',
  status: 'running',
  progress: 75,
  documentsProcessed: 10,
  createdAt: '2024-01-15T10:00:00Z'
}

export const mockJobs: Job[] = [
  mockJob,
  { ...mockJob, id: '2', name: 'Job 2', status: 'completed', progress: 100 }
]
```

## 📚 Documentation Standards

### Code Documentation

```python
class FinancialExtractionAgent:
    """
    Agent responsible for extracting structured financial data from documents.

    This agent uses LLMs and OCR to process various document formats including
    PDFs, Word documents, and HTML pages. It extracts key financial metrics
    and validates the results using Pydantic models.

    Attributes:
        config: Configuration for the extraction process
        llm_client: Client for LLM API interactions

    Example:
        >>> agent = FinancialExtractionAgent(config=extraction_config)
        >>> result = agent.extract_from_pdf("financial_report.pdf")
        >>> print(result.revenue)
    """

    def extract_from_pdf(self, pdf_path: str) -> FinancialExtractionResult:
        """
        Extract financial data from a PDF document.

        Args:
            pdf_path: Path to the PDF file to process

        Returns:
            FinancialExtractionResult containing extracted data

        Raises:
            FileNotFoundError: If PDF file doesn't exist
            ExtractionError: If extraction process fails
            ValidationError: If extracted data fails validation
        """
        pass
```

### API Documentation

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="Document Sourcing & Comparison Platform",
    description="API for financial document processing and comparison",
    version="1.0.0"
)

@app.post("/crawl", response_model=CrawlResponse)
async def crawl_documents(request: CrawlRequest):
    """
    Crawl websites for financial documents.

    This endpoint initiates a crawling process for the specified URLs,
    filtering for relevant financial documents based on the provided criteria.

    - **urls**: List of URLs to crawl
    - **deep_crawl**: Enable multi-page crawling
    - **max_depth**: Maximum crawl depth (1-10)

    Returns a list of discovered documents with metadata.
    """
    pass
```

## 🔄 Version Control Standards

### Commit Messages

Use conventional commit format:

```
type(scope): description

feat(crawling): add support for deep crawling with custom filters
fix(extraction): handle PDF parsing errors gracefully
docs(api): update crawling endpoint documentation
test(agents): add unit tests for comparison agent
refactor(models): simplify financial data model structure
```

### Branch Naming

- `feature/feature-name`: New features
- `fix/bug-description`: Bug fixes
- `docs/documentation-update`: Documentation changes
- `refactor/component-name`: Code refactoring

### Code Review Checklist

- [ ] Code follows established style guidelines
- [ ] All functions have appropriate documentation
- [ ] Tests are included for new functionality
- [ ] No hardcoded secrets or sensitive data
- [ ] Error handling is implemented properly
- [ ] Performance implications are considered

## 📦 Dependency Management

### Python Dependencies

```toml
# pyproject.toml
[project]
dependencies = [
    "fastapi>=0.104.0",
    "pydantic>=2.0.0",
    "crawl4ai>=0.3.0",
    "litellm>=1.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "black>=23.0.0",
    "isort>=5.0.0",
    "mypy>=1.0.0",
]
```

### Dependency Guidelines

- Pin major versions to avoid breaking changes
- Use optional dependencies for development tools
- Regularly audit dependencies for security vulnerabilities
- Document why each dependency is needed

## ⚡ Performance Guidelines

### Async/Await Usage

```python
import asyncio
from typing import List

async def process_documents_concurrently(document_paths: List[str]) -> List[ProcessedDocument]:
    """Process multiple documents concurrently for better performance."""
    tasks = [process_single_document(path) for path in document_paths]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    # Handle exceptions and filter successful results
    successful_results = [
        result for result in results
        if not isinstance(result, Exception)
    ]

    return successful_results
```

### Caching Strategies

```python
from functools import lru_cache
from typing import Dict, Any

@lru_cache(maxsize=128)
def get_extraction_config(config_name: str) -> Dict[str, Any]:
    """Cache extraction configurations to avoid repeated file reads."""
    # Load and return configuration
    pass

# For async functions, use async-lru or similar
from async_lru import alru_cache

@alru_cache(maxsize=64)
async def get_document_embeddings(document_id: str) -> List[float]:
    """Cache document embeddings to avoid recomputation."""
    # Generate and return embeddings
    pass
```

## 🚨 Error Handling & Logging

### Structured Logging

```python
import logging
import json
from typing import Dict, Any

class StructuredLogger:
    """Structured logger for consistent log formatting."""

    def __init__(self, name: str):
        self.logger = logging.getLogger(name)

    def log_event(self, level: str, event: str, **kwargs):
        """Log structured event with additional context."""
        log_data = {
            "event": event,
            "timestamp": datetime.utcnow().isoformat(),
            **kwargs
        }

        getattr(self.logger, level.lower())(json.dumps(log_data))

# Usage
logger = StructuredLogger(__name__)
logger.log_event("info", "document_processed",
                 document_id="doc123",
                 processing_time=1.5,
                 extracted_fields=["revenue", "expenses"])
```

### Exception Handling

```python
class DocumentProcessingError(Exception):
    """Custom exception for document processing errors."""

    def __init__(self, message: str, document_path: str, error_code: str = None):
        super().__init__(message)
        self.document_path = document_path
        self.error_code = error_code

def handle_processing_error(func):
    """Decorator for consistent error handling."""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except DocumentProcessingError:
            # Re-raise custom exceptions
            raise
        except Exception as e:
            # Convert generic exceptions to custom ones
            raise DocumentProcessingError(
                f"Unexpected error in {func.__name__}: {str(e)}",
                document_path=kwargs.get('document_path', 'unknown')
            )
    return wrapper
```

---

_These standards ensure consistent, maintainable, and secure code across the Document Sourcing & Comparison Platform._

_Last Updated: 2025-01-21_
_Version: 1.0.0_
