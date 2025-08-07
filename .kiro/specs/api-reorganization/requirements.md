# API Reorganization Requirements

## Introduction

The current API structure has several organizational issues that need to be addressed for better maintainability, clarity, and developer experience. The main problems are:

1. **Duplicate/Overlapping Endpoints**: `crawl.py` and `enhanced_crawl.py` have similar functionality
2. **Mixed Responsibilities**: `jobs.py` handles both crawl jobs and potentially DocIQ jobs without clear separation
3. **Inconsistent Organization**: DocIQ APIs are properly organized under `api/dociq/` but crawling APIs are scattered
4. **Unclear Naming**: "Enhanced crawl" vs regular "crawl" creates confusion

## Requirements

### Requirement 1: Consolidate Crawling APIs

**User Story:** As a developer, I want all crawling-related APIs organized under a single namespace, so that I can easily find and understand crawling functionality.

#### Acceptance Criteria

1. WHEN I look at the API structure THEN all crawling endpoints SHALL be under `app/api/crawlmaster/`
2. WHEN I examine crawling endpoints THEN there SHALL be no duplicate functionality between files
3. WHEN I access crawling APIs THEN they SHALL follow consistent naming patterns
4. WHEN I review the codebase THEN `crawl.py` and `enhanced_crawl.py` SHALL be merged into a single, well-organized module

### Requirement 2: Separate Job Management by Domain

**User Story:** As a developer, I want job management APIs organized by their domain (crawling vs DocIQ), so that I can understand which jobs belong to which system.

#### Acceptance Criteria

1. WHEN I create a crawling job THEN it SHALL be handled by crawlmaster job endpoints
2. WHEN I create a DocIQ job THEN it SHALL be handled by DocIQ job endpoints
3. WHEN I list jobs THEN I SHALL be able to filter by job domain (crawl vs dociq)
4. WHEN I examine job APIs THEN crawling jobs and DocIQ jobs SHALL have separate but consistent interfaces

### Requirement 3: Implement Consistent API Organization

**User Story:** As a developer, I want all API modules to follow the same organizational pattern, so that I can predict where to find functionality.

#### Acceptance Criteria

1. WHEN I examine API structure THEN each domain SHALL have its own directory (crawlmaster, dociq, jobs)
2. WHEN I look at domain directories THEN they SHALL contain logically grouped endpoint files
3. WHEN I review endpoint files THEN they SHALL have single responsibilities
4. WHEN I access any API THEN the URL structure SHALL be consistent and predictable

### Requirement 4: Maintain Backward Compatibility

**User Story:** As an existing API user, I want my current integrations to continue working, so that I don't need to update my code immediately.

#### Acceptance Criteria

1. WHEN I call existing API endpoints THEN they SHALL continue to work with deprecation warnings
2. WHEN I receive API responses THEN they SHALL maintain the same structure during transition period
3. WHEN I use legacy endpoints THEN they SHALL redirect to new endpoints transparently
4. WHEN I check API documentation THEN it SHALL clearly indicate deprecated endpoints and migration paths

### Requirement 5: Improve API Documentation and Discoverability

**User Story:** As a developer, I want clear API documentation that reflects the new organization, so that I can easily understand and use the APIs.

#### Acceptance Criteria

1. WHEN I access API documentation THEN it SHALL reflect the new organizational structure
2. WHEN I browse API endpoints THEN they SHALL be grouped logically by domain
3. WHEN I read endpoint descriptions THEN they SHALL clearly indicate their purpose and domain
4. WHEN I look for specific functionality THEN the API tags and groupings SHALL guide me to the right endpoints

### Requirement 6: Standardize Job Management Patterns

**User Story:** As a developer, I want consistent job management patterns across all domains, so that I can use similar approaches for different types of jobs.

#### Acceptance Criteria

1. WHEN I create any type of job THEN the request/response patterns SHALL be consistent
2. WHEN I check job status THEN the status reporting SHALL follow the same structure
3. WHEN I manage job lifecycle THEN the operations (start, stop, pause, resume) SHALL be available consistently
4. WHEN I query job history THEN the pagination and filtering SHALL work the same way across domains

### Requirement 7: Enable Cross-Domain Job Integration

**User Story:** As a user, I want to create integrated workflows that combine crawling and DocIQ processing, so that I can automate end-to-end document processing.

#### Acceptance Criteria

1. WHEN I create an integration job THEN it SHALL coordinate between crawlmaster and DocIQ systems
2. WHEN I monitor integration jobs THEN I SHALL see status from both crawling and DocIQ processing
3. WHEN integration jobs complete THEN the results SHALL be properly linked between systems
4. WHEN integration jobs fail THEN I SHALL get clear error information from the failing component