# Pydantic Model Files: Detailed Overview

This document provides a comprehensive overview of each Pydantic model file in `/app/models/pydantic/`, explaining their purpose, main models/enums, and how they are used in the backend API and frontend integration.

---

## 1. `job_models.py`
**Purpose:**
- Defines the top-level `Job` model and related job management schemas.
- Contains enums for job type, status, priority, and models for job creation, update, summary, metadata, and notifications.

**Key Models/Enums:**
- `Job`, `JobCreateRequest`, `JobUpdateRequest`, `JobSummary`, `JobType`, `JobStatus`, `JobPriority`, `JobMetadata`, etc.

**Usage:**
- Used in API endpoints for job CRUD (create, read, update, delete).
- Represents the main job document in the database.
- Exposes job data to the frontend for job details, editing, and listing.

---

## 2. `crawl_models.py`
**Purpose:**
- Defines crawl-specific configuration models and enums.
- Contains `CrawlConfig` and related models for crawling strategies, filters, extraction, and scheduling.

**Key Models/Enums:**
- `CrawlConfig`, `CrawlStrategy`, `OutputFormat`, `FilterType`, `PatternType`, `URLPatternFilter`, `DomainFilter`, `ScheduleConfig`, etc.

**Usage:**
- Used as the `crawl_config` field inside the `Job` model for crawl jobs.
- Backend logic for crawl execution, validation, and configuration.
- Provides crawl-specific settings to the frontend for job creation and editing.

---

## 3. `api_models.py`
**Purpose:**
- Contains API request/response models and summaries for various endpoints.

**Key Models/Enums:**
- `JobSummary`, `JobExecutionSummary`, `PaginatedResponse`, etc.

**Usage:**
- Used to serialize/deserialize API payloads.
- Ensures consistent API responses for the frontend.

---

## 4. `config_models.py`
**Purpose:**
- Defines shared configuration models and enums used across job types.
- Includes extraction, scheduling, and notification settings.

**Key Models/Enums:**
- `ExtractionConfig`, `ScheduleConfig`, `NotificationConfig`, `TaskType`, etc.

**Usage:**
- Imported into other model files for shared config fields.
- Used in both backend logic and API schemas.

---

## 5. `event_models.py`
**Purpose:**
- Models for job and crawl event tracking, event data, and event payloads.

**Key Models/Enums:**
- `CrawlJobEventData`, `JobEvent`, `JobEventType`, etc.

**Usage:**
- Used in event-driven backend logic and API event endpoints.
- Provides event data to the frontend for job/crawl progress and history.

---

## 6. `integration_models.py`
**Purpose:**
- Defines models for job integrations (e.g., Crawl-to-DocIQ, batch jobs).

**Key Models/Enums:**
- `IntegrationJobConfiguration`, `BatchIntegrationConfig`, etc.

**Usage:**
- Used for integration job creation, configuration, and management.
- Backend logic for integration workflows and API endpoints.

---

## 7. `change_detection_models.py`
**Purpose:**
- Models for change detection jobs and related configuration.

**Key Models/Enums:**
- `ChangeDetectionConfig`, etc.

**Usage:**
- Used for jobs that monitor and detect changes in data sources.
- Backend and API logic for change detection jobs.

---

## 8. `financial_models.py`
**Purpose:**
- Models for financial extraction jobs, schemas, and validation.

**Key Models/Enums:**
- `FinancialExtractionConfig`, `FinancialJobSchema`, etc.

**Usage:**
- Used for jobs that extract financial data from documents.
- Backend and API logic for financial job types.

---

## 9. `dociq_settings_models.py`
**Purpose:**
- Models for DocIQ-specific settings and configuration.

**Key Models/Enums:**
- `DocIQSettings`, etc.

**Usage:**
- Used for DocIQ job configuration and integration.
- Backend logic for DocIQ-related job settings.

---

## 10. `__init__.py`
**Purpose:**
- Imports and exposes key models from the package for easier access.

**Usage:**
- Used to simplify imports elsewhere in the backend codebase.

---

# Usage in API & Frontend
- **API:** All endpoints use these models for request validation and response serialization.
- **Frontend:** Expects data shapes defined by these models, especially for job details, creation, editing, execution history, and configuration forms.

---

# Refactoring Suggestions
- Clarify and decouple job type vs. config models.
- Use discriminated unions or subclasses for extensibility (Pydantic v2 recommended).
- Ensure all API responses match frontend expectations for field names and value enums.

---

*This document should be kept up to date as models evolve.*
