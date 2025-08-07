---
inclusion: always
---

# Pydantic Model Architecture Guidelines

## Overview

This document establishes mandatory guidelines for organizing and implementing Pydantic models across the DocIQ-Crawling Integration system. These rules ensure consistent data structures, enable model reuse, and maintain clean separation of concerns.

## Core Principles

### 1. Centralized Model Organization

**MANDATORY**: All Pydantic models MUST be organized in the `app/models/pydantic/` directory structure:

```
app/models/pydantic/
├── api_models.py          # API request/response models
├── job_models.py          # Job management models
├── integration_models.py  # Integration-specific models
├── crawl_models.py        # Crawling-specific models
├── financial_models.py    # Financial data models
└── dociq_settings_models.py # DocIQ configuration models
```

### 2. No Models in Service Files

**FORBIDDEN**: Defining Pydantic models directly in service files

```python
# ❌ FORBIDDEN - Models in service files
# app/services/dociq_job_service.py
class JobSummary(BaseModel):
    job_id: str
    # ... other fields

# ✅ REQUIRED - Import from centralized models
# app/services/dociq_job_service.py
from app.models.pydantic.api_models import JobSummary
```

### 3. Model Reusability

**MANDATORY**: Models MUST be designed for reuse across multiple services and API endpoints

```python
# ✅ CORRECT - Reusable across services
from app.models.pydantic.api_models import JobSummary

# Used in multiple services
def get_crawl_job_status(job_id: str) -> JobSummary: ...
def get_dociq_job_status(job_id: str) -> JobSummary: ...
```

## Model Organization Rules

### API Models (`api_models.py`)

**Purpose**: Models for API request/response serialization

**MUST contain**:
- `JobSummary` - Standard job status response
- `SearchResult` - Search result items
- `SearchResults` - Paginated search responses
- `APIError` - Standardized error responses
- `SystemHealthMetrics` - Health check responses
- `PaginatedResponse` - Generic pagination wrapper

**Example**:
```python
class JobSummary(BaseModel):
    job_id: str
    job_name: str
    job_type: str
    status: JobStatus
    priority: JobPriority
    created_at: datetime
    updated_at: datetime
    progress_percentage: float = Field(ge=0.0, le=1.0)
    
    class Config:
        use_enum_values = True
```

### Job Models (`job_models.py`)

**Purpose**: Models for job lifecycle management

**MUST contain**:
- `JobConfiguration` - Base job configuration
- `JobResult` - Job execution results
- `JobProgress` - Job progress tracking
- Factory functions for common job types

**Example**:
```python
def create_crawl_job_config(
    job_name: str,
    urls: List[str],
    **kwargs
) -> JobConfiguration:
    """Factory function for crawl job configuration"""
    return JobConfiguration(
        job_name=job_name,
        job_type=JobType.CRAWL_JOB,
        metadata={"urls": urls, **kwargs.get("metadata", {})},
        **{k: v for k, v in kwargs.items() if k != "metadata"}
    )
```

### Integration Models (`integration_models.py`)

**Purpose**: Models specific to service integration

**MUST contain**:
- Cross-service workflow configurations
- Integration job configurations
- Multi-source document processing models

### Domain-Specific Models

**Financial Models** (`financial_models.py`): Financial document structures
**Crawl Models** (`crawl_models.py`): Crawling-specific configurations
**DocIQ Settings** (`dociq_settings_models.py`): DocIQ configuration models

## Validation Requirements

### 1. Comprehensive Field Validation

**MANDATORY**: All model fields MUST include appropriate validation

```python
class JobMetrics(BaseModel):
    processing_time_seconds: float = Field(ge=0.0)
    documents_processed: int = Field(ge=0)
    success_rate: float = Field(ge=0.0, le=100.0)
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage"""
        total = self.documents_processed + self.documents_failed
        return (self.documents_processed / total) * 100.0 if total > 0 else 0.0
```

### 2. Enum Usage

**MANDATORY**: Use enums for status, type, and priority fields

```python
class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class JobSummary(BaseModel):
    status: JobStatus  # ✅ Use enum
    # NOT: status: str  # ❌ Avoid plain strings
```

### 3. Custom Validators

**REQUIRED**: Implement custom validators for complex business rules

```python
@field_validator('completed_steps')
@classmethod
def validate_completed_steps(cls, v, info):
    """Ensure completed steps doesn't exceed total steps"""
    if 'total_steps' in info.data and v > info.data['total_steps']:
        raise ValueError('completed_steps cannot exceed total_steps')
    return v
```

## Documentation Requirements

### 1. Model Documentation

**MANDATORY**: All models MUST include comprehensive docstrings

```python
class JobSummary(BaseModel):
    """
    Job summary model for API responses.
    
    Provides standardized job status information across all services
    including crawling, DocIQ processing, and integration workflows.
    """
    job_id: str = Field(description="Unique job identifier")
    status: JobStatus = Field(description="Current job execution status")
```

### 2. Field Descriptions

**REQUIRED**: All fields MUST include descriptions

```python
class SearchQuery(BaseModel):
    query: str = Field(description="Search query text")
    limit: int = Field(
        default=20,
        ge=1,
        le=100,
        description="Maximum number of results to return"
    )
```

## Factory Functions

### 1. Common Configuration Patterns

**RECOMMENDED**: Provide factory functions for common model creation patterns

```python
def create_crawl_job_config(
    job_name: str,
    urls: List[str],
    priority: JobPriority = JobPriority.NORMAL,
    **kwargs
) -> JobConfiguration:
    """Create configuration for a crawling job"""
    return JobConfiguration(
        job_name=job_name,
        job_type=JobType.CRAWL_JOB,
        priority=priority,
        metadata={"urls": urls, **kwargs.get("metadata", {})},
        **{k: v for k, v in kwargs.items() if k != "metadata"}
    )
```

### 2. Integration Helpers

**REQUIRED**: Provide helpers for complex integration scenarios

```python
def create_integration_job_config(
    job_name: str,
    crawl_config: Dict[str, Any],
    dociq_config: Dict[str, Any]
) -> JobConfiguration:
    """Create configuration for an integration job"""
    # Implementation details...
```

## Import Guidelines

### 1. Centralized Imports

**MANDATORY**: Import models from centralized locations

```python
# ✅ CORRECT
from app.models.pydantic.api_models import (
    JobSummary,
    SearchResults,
    SystemHealthMetrics
)

# ❌ FORBIDDEN
from app.services.some_service import JobSummary
```

### 2. Grouped Imports

**RECOMMENDED**: Group related model imports

```python
# API models
from app.models.pydantic.api_models import (
    JobSummary,
    SearchResults,
    APIError
)

# Job models
from app.models.pydantic.job_models import (
    JobConfiguration,
    JobResult,
    create_crawl_job_config
)
```

## Testing Requirements

### 1. Model Validation Tests

**MANDATORY**: All models MUST have comprehensive validation tests

```python
def test_job_summary_validation():
    """Test JobSummary model validation"""
    # Valid model
    valid_summary = JobSummary(
        job_id="123e4567-e89b-12d3-a456-426614174000",
        job_name="Test Job",
        status=JobStatus.RUNNING,
        # ... other required fields
    )
    assert valid_summary.job_id == "123e4567-e89b-12d3-a456-426614174000"
    
    # Invalid model
    with pytest.raises(ValidationError):
        JobSummary(
            job_id="",  # Empty job_id should fail
            job_name="Test Job",
            status=JobStatus.RUNNING
        )
```

### 2. Factory Function Tests

**REQUIRED**: Test all factory functions

```python
def test_create_crawl_job_config():
    """Test crawl job configuration factory"""
    config = create_crawl_job_config(
        job_name="Test Crawl",
        urls=["https://example.com"],
        priority=JobPriority.HIGH
    )
    
    assert config.job_name == "Test Crawl"
    assert config.job_type == JobType.CRAWL_JOB
    assert config.priority == JobPriority.HIGH
    assert config.metadata["urls"] == ["https://example.com"]
```

## Migration Guidelines

### 1. Existing Code Migration

When refactoring existing code:

1. **Identify duplicate models** across service files
2. **Create centralized model** in appropriate module
3. **Update all imports** to use centralized model
4. **Remove duplicate definitions**
5. **Add comprehensive tests**

### 2. New Model Creation

For new models:

1. **Determine appropriate module** based on model purpose
2. **Follow naming conventions** (descriptive, consistent)
3. **Add comprehensive validation**
4. **Include factory functions** if applicable
5. **Write tests** before implementation

## Enforcement

### Code Review Checklist

**MANDATORY checks during code review**:

- [ ] No Pydantic models defined in service files
- [ ] All models imported from `app/models/pydantic/`
- [ ] Comprehensive field validation with `Field()` constraints
- [ ] Proper enum usage for status/type fields
- [ ] Complete docstrings and field descriptions
- [ ] Factory functions for common patterns
- [ ] Comprehensive test coverage

### Automated Checks

**RECOMMENDED**: Implement linting rules to enforce:

- No `class.*BaseModel` in service files
- Required imports from model modules
- Proper field validation patterns

## Examples and Patterns

### Complete Model Example

```python
class JobSummary(BaseModel):
    """
    Standardized job summary for API responses.
    
    Used across all services (crawling, DocIQ, integration) to provide
    consistent job status information.
    """
    
    # Identification
    job_id: str = Field(description="Unique job identifier (UUID format)")
    job_name: str = Field(min_length=1, max_length=200, description="Human-readable job name")
    
    # Classification
    job_type: str = Field(description="Type of job (crawl_job, dociq_extraction, etc.)")
    status: JobStatus = Field(description="Current execution status")
    priority: JobPriority = Field(description="Job priority level")
    
    # Timestamps
    created_at: datetime = Field(description="Job creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")
    
    # Progress
    progress_percentage: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Job completion percentage (0.0-1.0)"
    )
    
    # Metrics
    documents_processed: int = Field(default=0, ge=0, description="Number of documents processed")
    documents_total: int = Field(default=0, ge=0, description="Total documents to process")
    
    # Error handling
    error_message: Optional[str] = Field(default=None, description="Error message if job failed")
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    @property
    def is_complete(self) -> bool:
        """Check if job is in a terminal state"""
        return self.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]
    
    @property
    def success_rate(self) -> float:
        """Calculate processing success rate"""
        if self.documents_total == 0:
            return 0.0
        return (self.documents_processed / self.documents_total) * 100.0
```

## References

- **#[[file:Global Engineering Rules.md]]** - Overall project structure guidelines
- **#[[file:Architecture Principles.md]]** - System architecture patterns
- **#[[file:Code Standards.md]]** - General coding standards and practices

---

_This document is automatically included in all AI assistant contexts to ensure consistent Pydantic model architecture across the entire codebase._

_Last Updated: 2025-01-29_
_Version: 1.0.0_