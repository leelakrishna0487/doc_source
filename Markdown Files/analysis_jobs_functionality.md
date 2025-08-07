# Analysis of Current jobs.py Functionality

## Overview
The current `app/api/jobs.py` file contains mixed responsibilities handling both crawling jobs and potentially DocIQ jobs without clear separation. This analysis identifies the separation points and required refactoring.

## Current Endpoint Analysis

### Job CRUD Operations (Mixed Responsibilities)
- `POST /jobs/` - Creates jobs (currently crawling-focused)
- `GET /jobs/` - Lists jobs with filtering (generic, supports all job types)
- `GET /jobs/{job_id}` - Gets specific job (generic)
- `PUT /jobs/{job_id}` - Updates job (generic)
- `DELETE /jobs/{job_id}` - Deletes job (generic)
- `POST /jobs/{job_id}/duplicate` - Duplicates job (generic)

### Job Execution Operations (Crawling-Specific)
- `POST /jobs/{job_id}/run` - Starts job execution (uses CrawlingAgent)
- `POST /jobs/{job_id}/stop` - Stops job execution
- `POST /jobs/{job_id}/pause` - Pauses job execution
- `POST /jobs/{job_id}/resume` - Resumes job execution
- `GET /jobs/{job_id}/executions` - Gets execution history
- `GET /jobs/{job_id}/executions/{execution_id}` - Gets specific execution
- `GET /jobs/{job_id}/executions/{execution_id}/progress` - Gets execution progress
- `POST /jobs/{job_id}/executions/{execution_id}/cancel` - Cancels execution

### Configuration Operations (Crawling-Specific)
- `POST /jobs/config/generate` - Generates job configuration using AI
- `POST /jobs/config/validate` - Validates job configuration

### Batch Operations (Generic)
- `POST /jobs/batch/delete` - Batch delete jobs
- `POST /jobs/batch/run` - Batch run jobs

## Identified Mixed Responsibilities

### 1. Job Creation and Management
**Current State**: Generic job CRUD operations that work with any job type
**Issue**: No domain-specific validation or handling
**Separation Point**: Job type determines which domain handles the job

### 2. Job Execution
**Current State**: Hardcoded to use CrawlingAgent in `execute_crawling_job` function
**Issue**: Only supports crawling jobs, no DocIQ job execution
**Separation Point**: Job execution logic should be domain-specific

### 3. Configuration Generation
**Current State**: Basic configuration generation focused on crawling
**Issue**: No DocIQ-specific configuration generation
**Separation Point**: Configuration generation should be domain-aware

### 4. Data Models
**Current State**: Uses generic Job model with crawling-specific fields
**Issue**: Mixed crawling and DocIQ fields in same model
**Separation Point**: Domain-specific job models needed

## DocIQ Job Functionality Analysis

### Existing DocIQ Job Endpoints (in dociq/workflow.py)
- `POST /dociq/jobs` - Create DocIQ job
- `GET /dociq/jobs/{job_id}` - Get DocIQ job status
- `GET /dociq/jobs` - List DocIQ jobs
- `POST /dociq/jobs/{job_id}/start` - Start DocIQ job
- `POST /dociq/jobs/{job_id}/cancel` - Cancel DocIQ job
- `POST /dociq/jobs/{job_id}/pause` - Pause DocIQ job
- `POST /dociq/jobs/{job_id}/resume` - Resume DocIQ job

### DocIQ-Specific Models
- `DocIQJobConfig` - DocIQ job configuration
- `DocIQJobType` - DocIQ job types
- `DocIQJobStatus` - DocIQ job status
- `DocIQJobResult` - DocIQ job results
- `DocIQJobProgress` - DocIQ job progress

## Separation Strategy

### 1. Crawling Jobs → crawlmaster/jobs.py
**Endpoints to Move**:
- Job CRUD operations (filtered for crawling jobs)
- Crawling-specific execution operations
- Crawling configuration generation and validation
- Batch operations for crawling jobs

**Models to Use**:
- Crawling-specific job types (CRAWL_JOB, DEEP_CRAWL, SINGLE_PAGE)
- CrawlConfig, FilterChainConfig
- Crawling-specific execution models

### 2. DocIQ Jobs → dociq/jobs.py
**Endpoints to Create**:
- DocIQ job CRUD operations
- DocIQ-specific execution operations
- DocIQ configuration management
- Batch operations for DocIQ jobs

**Models to Use**:
- DocIQ-specific job types (DOCIQ_EXTRACTION, DOCIQ_WORKFLOW, FINANCIAL_EXTRACTION)
- DocIQJobConfig, DocIQJobType
- DocIQ-specific execution models

### 3. Generic Operations → Keep in Original Location
**Endpoints to Keep**:
- Cross-domain job listing with type filtering
- System-wide job statistics
- Generic batch operations that work across domains

## Data Model Updates Needed

### 1. Job Type Separation
```python
# Crawling Job Types
class CrawlingJobType(str, Enum):
    CRAWL_JOB = "crawl_job"
    DEEP_CRAWL = "deep_crawl"
    SINGLE_PAGE = "single_page"

# DocIQ Job Types  
class DocIQJobType(str, Enum):
    DOCIQ_EXTRACTION = "dociq_extraction"
    DOCIQ_WORKFLOW = "dociq_workflow"
    FINANCIAL_EXTRACTION = "financial_extraction"
    QA_PROCESSING = "qa_processing"
```

### 2. Domain-Specific Job Models
```python
# Crawling Job Model
class CrawlingJob(BaseJob):
    job_type: CrawlingJobType
    urls: List[str]
    crawl_config: CrawlConfig
    filter_chain: Optional[FilterChainConfig]

# DocIQ Job Model
class DocIQJob(BaseJob):
    job_type: DocIQJobType
    document_sources: List[DocumentSource]
    processing_config: DocIQProcessingConfig
```

### 3. Execution Model Updates
```python
# Domain-specific execution models
class CrawlingExecution(BaseExecution):
    crawling_progress: CrawlingProgress
    crawling_results: CrawlingResults

class DocIQExecution(BaseExecution):
    dociq_progress: DocIQProgress
    dociq_results: DocIQResults
```

## Implementation Plan

### Phase 1: Create Domain-Specific Models
1. Create crawling-specific job models in `job_models.py`
2. Create DocIQ-specific job models in `job_models.py`
3. Update existing models to use domain-specific types

### Phase 2: Extract Crawling Functionality
1. Create `app/api/crawlmaster/jobs.py`
2. Move crawling-specific endpoints from `jobs.py`
3. Update endpoints to use crawling-specific models
4. Update execution logic to be crawling-specific

### Phase 3: Create DocIQ Jobs Module
1. Create `app/api/dociq/jobs.py`
2. Consolidate DocIQ job endpoints from `workflow.py`
3. Add missing DocIQ job management endpoints
4. Ensure consistent interface with crawlmaster

### Phase 4: Update Original jobs.py
1. Remove moved endpoints
2. Keep cross-domain functionality
3. Add routing logic for domain-specific operations
4. Update imports and dependencies

## Requirements Mapping

### Requirement 2.1: Separate Job Management by Domain
- ✅ Crawling jobs handled by crawlmaster endpoints
- ✅ DocIQ jobs handled by DocIQ endpoints
- ✅ Domain-specific job models and validation

### Requirement 2.2: Consistent Interface Patterns
- ✅ Similar CRUD operations across domains
- ✅ Consistent execution lifecycle management
- ✅ Unified status reporting patterns

### Requirement 6.1: Standardize Job Management Patterns
- ✅ Consistent request/response patterns
- ✅ Unified status reporting structure
- ✅ Common job lifecycle operations

### Requirement 6.2: Job Status Reporting
- ✅ Domain-specific progress tracking
- ✅ Consistent status enumeration
- ✅ Unified error handling patterns

## Next Steps

1. **Complete this analysis** ✅
2. **Extract crawling functionality** to crawlmaster/jobs.py
3. **Create DocIQ jobs module** with consolidated endpoints
4. **Update data models** for domain separation
5. **Test integration** and ensure backward compatibility