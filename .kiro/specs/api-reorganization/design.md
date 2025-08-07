# API Reorganization Design

## Overview

This design document outlines the reorganization of the API structure to address the current issues with duplicate endpoints, mixed responsibilities, and inconsistent organization. The new structure will provide clear separation of concerns, consistent patterns, and better developer experience.

## Architecture

### New API Directory Structure

```
app/api/
├── main.py                     # FastAPI app with router includes
├── health.py                   # System health endpoints
├── analytics.py                # System analytics endpoints
├── search.py                   # Global search endpoints
│
├── crawlmaster/                # Crawling domain APIs
│   ├── __init__.py
│   ├── jobs.py                 # Crawling job management
│   ├── execution.py            # Job execution and monitoring
│   ├── configuration.py        # Crawling configuration management
│   └── legacy.py               # Legacy endpoint compatibility
│
├── dociq/                      # DocIQ domain APIs (existing)
│   ├── __init__.py
│   ├── settings.py
│   ├── documents.py
│   ├── extraction.py
│   ├── qa.py
│   ├── comparison.py
│   ├── workflow.py
│   ├── export.py
│   ├── chromadb_status.py
│   └── jobs.py                 # NEW: DocIQ-specific job management
│
├── integration/                # Cross-domain integration APIs
│   ├── __init__.py
│   ├── workflows.py            # Integrated crawl + DocIQ workflows
│   ├── jobs.py                 # Integration job management
│   └── monitoring.py           # Cross-system monitoring
│
└── v1/                         # Versioned API structure (future)
    ├── __init__.py
    └── dependencies.py
```

### URL Structure Design

#### Current Issues
- `/api/crawl/*` - Basic crawling endpoints
- `/api/crawl/*` - Enhanced crawling endpoints (duplicate prefix)
- `/api/jobs/*` - Mixed crawl and DocIQ jobs
- `/api/dociq/*` - DocIQ endpoints (well organized)

#### New URL Structure
```
# Crawling Domain
/api/crawlmaster/jobs                    # Crawling job management
/api/crawlmaster/jobs/{job_id}           # Specific crawling job
/api/crawlmaster/jobs/{job_id}/execute   # Execute crawling job
/api/crawlmaster/jobs/{job_id}/status    # Crawling job status
/api/crawlmaster/config                  # Crawling configuration
/api/crawlmaster/health                  # Crawling service health

# DocIQ Domain (existing + new job management)
/api/dociq/jobs                          # DocIQ job management
/api/dociq/jobs/{job_id}                 # Specific DocIQ job
/api/dociq/jobs/{job_id}/execute         # Execute DocIQ job
/api/dociq/jobs/{job_id}/status          # DocIQ job status
/api/dociq/settings                      # DocIQ settings (existing)
/api/dociq/documents                     # Document management (existing)
/api/dociq/extraction                    # Extraction endpoints (existing)
/api/dociq/qa                            # Q&A endpoints (existing)
/api/dociq/comparison                    # Comparison endpoints (existing)
/api/dociq/workflow                      # Workflow management (existing)
/api/dociq/export                        # Export functionality (existing)
/api/dociq/chromadb                      # ChromaDB status (existing)

# Integration Domain
/api/integration/workflows               # Integrated workflows
/api/integration/jobs                    # Integration jobs (crawl + DocIQ)
/api/integration/jobs/{job_id}           # Specific integration job
/api/integration/jobs/{job_id}/status    # Integration job status
/api/integration/monitoring              # Cross-system monitoring

# Legacy Compatibility (with deprecation warnings)
/api/crawl/*                             # Redirects to /api/crawlmaster/*
/api/jobs/*                              # Redirects based on job type
```

## Components and Interfaces

### 1. Crawlmaster Module (`app/api/crawlmaster/`)

#### jobs.py - Crawling Job Management
```python
# Endpoints:
POST   /api/crawlmaster/jobs              # Create crawling job
GET    /api/crawlmaster/jobs              # List crawling jobs
GET    /api/crawlmaster/jobs/{job_id}     # Get crawling job details
PUT    /api/crawlmaster/jobs/{job_id}     # Update crawling job
DELETE /api/crawlmaster/jobs/{job_id}     # Delete crawling job
POST   /api/crawlmaster/jobs/{job_id}/duplicate  # Duplicate job

# Batch operations
POST   /api/crawlmaster/jobs/batch/delete # Batch delete jobs
POST   /api/crawlmaster/jobs/batch/run    # Batch run jobs
```

#### execution.py - Job Execution and Monitoring
```python
# Endpoints:
POST   /api/crawlmaster/jobs/{job_id}/execute     # Execute job
POST   /api/crawlmaster/jobs/{job_id}/stop        # Stop execution
POST   /api/crawlmaster/jobs/{job_id}/pause       # Pause execution
POST   /api/crawlmaster/jobs/{job_id}/resume      # Resume execution
GET    /api/crawlmaster/jobs/{job_id}/status      # Get execution status
GET    /api/crawlmaster/jobs/{job_id}/progress    # Get execution progress
GET    /api/crawlmaster/jobs/{job_id}/logs        # Get execution logs
GET    /api/crawlmaster/jobs/{job_id}/results     # Get execution results
```

#### configuration.py - Crawling Configuration Management
```python
# Endpoints:
POST   /api/crawlmaster/config/generate           # Generate config with AI
POST   /api/crawlmaster/config/validate           # Validate configuration
GET    /api/crawlmaster/config/templates          # Get config templates
GET    /api/crawlmaster/config/presets            # Get configuration presets
```

#### legacy.py - Legacy Compatibility
```python
# Legacy endpoints with deprecation warnings:
POST   /api/crawl                                 # Legacy crawl endpoint
GET    /api/crawl/jobs/{job_id}                   # Legacy job status
# All legacy endpoints include deprecation headers and redirect logic
```

### 2. DocIQ Jobs Module (`app/api/dociq/jobs.py`)

New module to handle DocIQ-specific job management:

```python
# Endpoints:
POST   /api/dociq/jobs                    # Create DocIQ processing job
GET    /api/dociq/jobs                    # List DocIQ jobs
GET    /api/dociq/jobs/{job_id}           # Get DocIQ job details
PUT    /api/dociq/jobs/{job_id}           # Update DocIQ job
DELETE /api/dociq/jobs/{job_id}           # Delete DocIQ job
POST   /api/dociq/jobs/{job_id}/execute   # Execute DocIQ job
GET    /api/dociq/jobs/{job_id}/status    # Get DocIQ job status
GET    /api/dociq/jobs/{job_id}/results   # Get DocIQ processing results
```

### 3. Integration Module (`app/api/integration/`)

#### workflows.py - Integrated Workflows
```python
# Endpoints:
POST   /api/integration/workflows                 # Create integrated workflow
GET    /api/integration/workflows                 # List workflows
GET    /api/integration/workflows/{workflow_id}   # Get workflow details
POST   /api/integration/workflows/{workflow_id}/execute  # Execute workflow
```

#### jobs.py - Integration Job Management
```python
# Endpoints:
POST   /api/integration/jobs                      # Create integration job
GET    /api/integration/jobs                      # List integration jobs
GET    /api/integration/jobs/{job_id}             # Get integration job
GET    /api/integration/jobs/{job_id}/status      # Get comprehensive status
```

#### monitoring.py - Cross-System Monitoring
```python
# Endpoints:
GET    /api/integration/monitoring/health         # Overall system health
GET    /api/integration/monitoring/metrics        # Cross-system metrics
GET    /api/integration/monitoring/jobs/active    # All active jobs
```

## Data Models

### Unified Job Models

#### Base Job Model
```python
class BaseJob(BaseModel):
    job_id: str
    job_name: str
    job_type: JobType  # CRAWL, DOCIQ, INTEGRATION
    status: JobStatus
    priority: JobPriority
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    tags: List[str] = []
    metadata: Dict[str, Any] = {}
```

#### Crawling Job Model
```python
class CrawlingJob(BaseJob):
    job_type: Literal[JobType.CRAWL] = JobType.CRAWL
    urls: List[str]
    crawl_config: CrawlConfiguration
    execution_history: List[CrawlExecution] = []
```

#### DocIQ Job Model
```python
class DocIQJob(BaseJob):
    job_type: Literal[JobType.DOCIQ] = JobType.DOCIQ
    document_sources: List[DocumentSource]
    processing_config: DocIQConfiguration
    extraction_results: Optional[ExtractionResults] = None
```

#### Integration Job Model
```python
class IntegrationJob(BaseJob):
    job_type: Literal[JobType.INTEGRATION] = JobType.INTEGRATION
    crawl_config: CrawlConfiguration
    dociq_config: DocIQConfiguration
    workflow_steps: List[WorkflowStep]
    crawl_job_id: Optional[str] = None
    dociq_job_id: Optional[str] = None
```

### Status Models

#### Unified Job Status
```python
class JobStatusResponse(BaseModel):
    job_id: str
    job_type: JobType
    status: JobStatus
    progress_percentage: float
    current_step: Optional[str] = None
    steps_completed: int = 0
    total_steps: int = 0
    started_at: Optional[datetime] = None
    estimated_completion: Optional[datetime] = None
    error_message: Optional[str] = None
```

#### Integration Job Status
```python
class IntegrationJobStatus(JobStatusResponse):
    crawl_status: Optional[JobStatusResponse] = None
    dociq_status: Optional[JobStatusResponse] = None
    documents_discovered: int = 0
    documents_processed: int = 0
    documents_failed: int = 0
```

## Error Handling

### Standardized Error Responses

```python
class APIError(BaseModel):
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime
    request_id: str

class ValidationError(APIError):
    error_code: Literal["VALIDATION_ERROR"] = "VALIDATION_ERROR"
    field_errors: List[FieldError]

class JobNotFoundError(APIError):
    error_code: Literal["JOB_NOT_FOUND"] = "JOB_NOT_FOUND"
    job_id: str

class ServiceUnavailableError(APIError):
    error_code: Literal["SERVICE_UNAVAILABLE"] = "SERVICE_UNAVAILABLE"
    service_name: str
```

### Error Handling Patterns

1. **Consistent HTTP Status Codes**
   - 400: Bad Request (validation errors)
   - 404: Not Found (job/resource not found)
   - 409: Conflict (job already running)
   - 422: Unprocessable Entity (business logic errors)
   - 500: Internal Server Error (system errors)
   - 503: Service Unavailable (service down)

2. **Structured Error Responses**
   - All errors return consistent JSON structure
   - Include request ID for tracing
   - Provide actionable error messages
   - Include field-level validation details

3. **Deprecation Warnings**
   - Legacy endpoints include deprecation headers
   - Response includes migration guidance
   - Logging captures usage of deprecated endpoints

## Testing Strategy

### Unit Tests

1. **Endpoint Tests**
   - Test each endpoint independently
   - Mock service dependencies
   - Validate request/response models
   - Test error conditions

2. **Model Tests**
   - Test Pydantic model validation
   - Test model serialization/deserialization
   - Test model inheritance and polymorphism

### Integration Tests

1. **Cross-Module Tests**
   - Test integration between crawlmaster and DocIQ
   - Test job lifecycle across modules
   - Test data consistency between systems

2. **Legacy Compatibility Tests**
   - Test legacy endpoint redirects
   - Validate backward compatibility
   - Test deprecation warning delivery

### API Contract Tests

1. **OpenAPI Specification**
   - Generate OpenAPI specs for each module
   - Validate request/response schemas
   - Test API documentation accuracy

2. **Consumer Contract Tests**
   - Test frontend integration
   - Validate API client compatibility
   - Test breaking change detection

## Migration Strategy

### Phase 1: Create New Structure (Week 1)
1. Create new directory structure
2. Implement crawlmaster module
3. Add DocIQ jobs module
4. Create integration module
5. Maintain existing endpoints

### Phase 2: Implement Legacy Compatibility (Week 2)
1. Add legacy endpoint redirects
2. Implement deprecation warnings
3. Update API documentation
4. Test backward compatibility

### Phase 3: Update Frontend Integration (Week 3)
1. Update frontend to use new endpoints
2. Test new API integration
3. Update API client libraries
4. Validate end-to-end functionality

### Phase 4: Deprecation and Cleanup (Week 4)
1. Add deprecation notices to old endpoints
2. Monitor usage of legacy endpoints
3. Plan removal timeline
4. Update documentation and guides

## Security Considerations

### Authentication and Authorization
- Maintain existing authentication patterns
- Ensure consistent authorization across modules
- Implement role-based access for different job types

### Input Validation
- Validate all input parameters
- Sanitize user-provided data
- Implement rate limiting per module

### Data Privacy
- Ensure job data isolation
- Implement proper data retention policies
- Maintain audit logs for job operations

## Performance Considerations

### Caching Strategy
- Cache job status responses
- Implement Redis caching for frequently accessed data
- Use ETags for conditional requests

### Database Optimization
- Optimize job queries with proper indexing
- Implement pagination for large result sets
- Use database connection pooling

### Monitoring and Metrics
- Track API response times per module
- Monitor job execution performance
- Implement health checks for each module

## Documentation Updates

### API Documentation
- Update OpenAPI specifications
- Create module-specific documentation
- Add migration guides for existing users

### Developer Guides
- Create getting started guides for each module
- Document integration patterns
- Provide code examples and tutorials

### Architecture Documentation
- Update system architecture diagrams
- Document API interaction patterns
- Create troubleshooting guides