# Implementation Plan

- [x] 1. Create new API directory structure and base modules

  - Create `app/api/crawlmaster/` directory with `__init__.py`
  - Create `app/api/integration/` directory with `__init__.py`
  - Create placeholder files for new modules
  - _Requirements: 1.1, 3.1_

- [x] 2. Analyze and merge crawl.py and enhanced_crawl.py functionality

  - [x] 2.1 Compare endpoints between crawl.py and enhanced_crawl.py

    - Identify duplicate functionality and overlapping endpoints
    - Document unique features in each file
    - Create mapping of endpoints to consolidate
    - _Requirements: 1.4_

  - [x] 2.2 Create unified crawlmaster jobs module

    - Implement `app/api/crawlmaster/jobs.py` with consolidated job management
    - Merge job creation, listing, and management endpoints
    - Ensure all unique functionality from both files is preserved
    - _Requirements: 1.1, 1.2, 1.3_

  - [x] 2.3 Create crawlmaster execution module
    - Implement `app/api/crawlmaster/execution.py` for job execution and monitoring
    - Move execution-related endpoints from both original files
    - Add consistent status reporting and progress tracking
    - _Requirements: 1.1, 6.2, 6.3_

- [x] 3. Refactor existing jobs.py to separate concerns

  - [x] 3.1 Analyze current jobs.py functionality

    - Identify which endpoints handle crawling jobs vs DocIQ jobs
    - Document mixed responsibilities and separation points
    - Plan data model updates needed
    - _Requirements: 2.1, 2.2_

  - [x] 3.2 Extract crawling job functionality to crawlmaster

    - Move crawling-specific job endpoints to `app/api/crawlmaster/jobs.py`
    - Update job models to use domain-specific types
    - Ensure proper separation of crawling vs DocIQ job logic
    - _Requirements: 2.1, 6.1_

  - [x] 3.3 Create DocIQ jobs module
    - Implement `app/api/dociq/jobs.py` for DocIQ-specific job management
    - Move DocIQ job endpoints from original jobs.py
    - Ensure consistent interface patterns with crawlmaster jobs
    - _Requirements: 2.2, 6.1, 6.2_

- [x] 4. Create integration module for cross-domain workflows

  - [x] 4.1 Implement integration workflows module

    - Create `app/api/integration/workflows.py` for integrated crawl + DocIQ workflows
    - Design workflow configuration and execution patterns
    - Implement workflow status tracking across systems
    - _Requirements: 7.1, 7.2_

  - [x] 4.2 Implement integration jobs module

    - Create `app/api/integration/jobs.py` for integration job management
    - Handle jobs that coordinate between crawlmaster and DocIQ
    - Implement comprehensive status reporting for integrated jobs
    - _Requirements: 7.1, 7.2, 7.3_

  - [x] 4.3 Create integration monitoring module
    - Implement `app/api/integration/monitoring.py` for cross-system monitoring
    - Add health checks and metrics aggregation
    - Provide unified view of system status
    - _Requirements: 7.2, 7.4_

- [x] 5. Update Pydantic models for new API structure

  - [x] 5.1 Create domain-specific job models

    - Update `app/models/pydantic/job_models.py` with domain-specific job types
    - Ensure proper inheritance and polymorphism for different job types
    - Add integration job models for cross-domain workflows
    - _Requirements: 6.1, 6.2_

  - [x] 5.2 Update API response models

    - Update `app/models/pydantic/api_models.py` with new response structures
    - Ensure consistent status reporting across all domains
    - Add integration-specific response models
    - _Requirements: 6.2, 6.3_

  - [x] 5.3 Create configuration models for new modules
    - Add crawlmaster configuration models
    - Add integration workflow configuration models
    - Ensure proper validation and factory functions
    - _Requirements: 6.1_

- [x] 6. Update main.py to use new API structure

  - [x] 6.1 Remove old router includes

    - Remove imports for crawl.py, enhanced_crawl.py, and jobs.py
    - Clean up router registrations for removed modules
    - Update import statements for new module structure
    - _Requirements: 3.2_

  - [x] 6.2 Add new router includes

    - Add router includes for crawlmaster modules
    - Add router includes for integration modules
    - Add router include for DocIQ jobs module
    - Update URL prefixes to match new structure
    - _Requirements: 3.1, 3.2_

  - [x] 6.3 Update system info endpoints
    - Update root endpoint to reflect new API structure
    - Update system info endpoint with new module information
    - Update endpoint documentation in responses
    - _Requirements: 5.3_

- [x] 7. Update all code references to old API modules

  - [x] 7.1 Find and update service layer references

    - Search for imports of old API modules in services
    - Update service code to work with new API structure
    - Ensure proper dependency injection for new modules
    - _Requirements: 4.1, 4.2_

  - [x] 7.2 Update test files

    - Update all test files that import old API modules
    - Modify test endpoints to use new URL structure
    - Update test data models to match new API responses
    - _Requirements: 4.1, 4.2_

  - [x] 7.3 Update frontend API client

    - Update frontend service files to use new API endpoints
    - Modify API client to handle new URL structure
    - Update TypeScript types to match new API responses
    - _Requirements: 4.1, 4.2_

  - [x] 7.4 Update documentation and configuration
    - Update any documentation that references old API endpoints
    - Update configuration files that specify API endpoints
    - Update example code and scripts
    - _Requirements: 5.1, 5.2_

- [x] 8. Remove old API files and clean up

  - [x] 8.1 Delete old API files

    - Remove `app/api/crawl.py`
    - Remove `app/api/enhanced_crawl.py`
    - Remove `app/api/jobs.py`
    - _Requirements: 1.4, 2.1_

  - [x] 8.2 Clean up unused imports and dependencies

    - Remove unused imports from remaining files
    - Clean up any unused utility functions
    - Remove deprecated model definitions
    - _Requirements: 4.3_

  - [x] 8.3 Update project documentation
    - Update README.md with new API structure
    - Update API documentation to reflect new organization
    - Create migration notes for the reorganization
    - _Requirements: 5.1, 5.2, 5.3_

- [x] 9. Test the reorganized API structure

  - [x] 9.1 Run existing tests with new structure

    - Execute all existing tests to ensure functionality is preserved
    - Fix any test failures due to structural changes
    - Verify that all endpoints work correctly
    - _Requirements: 4.1, 4.2, 4.3_

  - [x] 9.2 Test new integration functionality

    - Test cross-domain workflow creation and execution
    - Verify integration job status reporting
    - Test error handling across integrated systems
    - _Requirements: 7.1, 7.2, 7.3, 7.4_

  - [x] 9.3 Validate API documentation
    - Ensure OpenAPI documentation reflects new structure
    - Test API documentation examples
    - Verify that all endpoints are properly documented
    - _Requirements: 5.1, 5.2, 5.3_

- [ ] 10. Performance and monitoring validation

  - [x] 10.1 Validate system performance

    - Run performance tests on new API structure
    - Ensure response times are maintained or improved
    - Test concurrent job execution across domains
    - _Requirements: 6.4_

  - [x] 10.2 Test monitoring and health checks

    - Verify health check endpoints for all modules
    - Test cross-system monitoring functionality
    - Validate metrics collection and reporting
    - _Requirements: 7.2_

  - [x] 10.3 Validate error handling and logging
    - Test error scenarios across all new modules
    - Verify consistent error response formats
    - Ensure proper logging for debugging and monitoring
    - _Requirements: 6.4_
