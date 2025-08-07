---
inclusion: always
---

# � Prooject Directory Structure & Organization

## Overview

This document defines the standard directory structure and core architectural principles for the Document Sourcing & Comparison Platform. The structure and principles are designed to support scalability, maintainability, and clear separation of concerns in an agent-based financial document processing system.

This document covers:

- **Directory Structure**: Standard project organization and file layout
- **Core Principles**: Essential architectural guidelines for all development
- **File Organization**: Naming conventions and structure rules

**Additional Context Available (reference when needed):**

- **#[[file:Tech Stack.md]]**: For technology decisions, dependency choices, or tool selection questions
- **#[[file:Architecture Principles.md]]**: For system design, scalability patterns, or architectural decisions
- **#[[file:Code Standards.md]]**: For implementation details, coding practices, or code quality questions

_Note: These documents provide comprehensive details and should be referenced automatically when the context requires deeper technical guidance._

## 📁 Standard Directory Layout

The project follows this structure to support the agent-based financial document processing architecture:

```
project-root/
├── README.md                       # Project overview and setup
├── requirements.txt                # Python dependencies
├── pyproject.toml                  # Python project configuration
├── .env.template                   # Environment variable template
├── .env                            # Local environment variables (gitignored)
├── main.py                         # Optional root entry point (CLI or fallback)
├── streamlit_app.py                # Streamlit POC interface (root level for easy access)
│
├── frontend/                       # React frontend application
│   ├── public/                     # Static assets and HTML template
│   │   ├── index.html              # Main HTML template
│   │   └── favicon.ico             # Application favicon
│   ├── src/                        # React source code
│   │   ├── components/             # Reusable UI components
│   │   │   ├── ui/                 # shadcn/ui components
│   │   │   ├── forms/              # Form-specific components
│   │   │   ├── charts/             # Chart and visualization components
│   │   │   └── layout/             # Layout and navigation components
│   │   ├── pages/                  # Page components
│   │   │   ├── Dashboard/          # Dashboard page and components
│   │   │   ├── CreateJob/          # Job creation page and forms
│   │   │   ├── JobDetails/         # Job details and management
│   │   │   ├── Analytics/          # Analytics and reporting
│   │   │   └── Settings/           # Application settings
│   │   ├── services/               # API and external services
│   │   │   ├── api.ts              # Main API service class
│   │   │   ├── websocket.ts        # WebSocket service for real-time updates
│   │   │   └── storage.ts          # Local storage utilities
│   │   ├── hooks/                  # Custom React hooks
│   │   │   ├── useJobs.ts          # Job-related data fetching hooks
│   │   │   ├── useWebSocket.ts     # WebSocket connection hooks
│   │   │   └── useLocalStorage.ts  # Local storage hooks
│   │   ├── store/                  # State management
│   │   │   ├── app-store.ts        # Main Zustand store
│   │   │   └── query-client.ts     # React Query configuration
│   │   ├── types/                  # TypeScript type definitions
│   │   │   ├── job.ts              # Job-related types
│   │   │   ├── api.ts              # API response types
│   │   │   └── forms.ts            # Form validation schemas
│   │   ├── utils/                  # Utility functions
│   │   │   ├── formatters.ts       # Data formatting utilities
│   │   │   ├── validators.ts       # Input validation helpers
│   │   │   └── constants.ts        # Application constants
│   │   ├── lib/                    # Third-party library configurations
│   │   │   ├── react-query.ts      # React Query setup
│   │   │   └── axios.ts            # Axios configuration
│   │   ├── styles/                 # Global styles and Tailwind config
│   │   │   └── globals.css         # Global CSS and Tailwind imports
│   │   ├── App.tsx                 # Main React application component
│   │   └── main.tsx                # React application entry point
│   ├── package.json                # Frontend dependencies and scripts
│   ├── vite.config.ts              # Vite build configuration
│   ├── tailwind.config.js          # Tailwind CSS configuration
│   ├── tsconfig.json               # TypeScript configuration
│   ├── components.json             # shadcn/ui configuration
│   ├── .eslintrc.json              # ESLint configuration
│   ├── .prettierrc                 # Prettier configuration
│   └── vitest.config.ts            # Vitest testing configuration
│
├── app/                            # Core application package
│   ├── __init__.py
│   │
│   ├── agents/                     # Agent-based architecture components
│   │   ├── __init__.py
│   │   ├── base.py                 # Abstract agent definitions and interfaces
│   │   ├── crawling_agent.py       # Web crawling agent (crawl4ai integration)
│   │   ├── download_agent.py       # File download and storage agent
│   │   ├── extraction_agent.py     # Document content extraction agent
│   │   ├── pdf_extraction_agent.py # Specialized PDF financial data extraction
│   │   ├── comparison_agent.py     # Document comparison and diff analysis
│   │   ├── embedding_agent.py      # Vector embedding generation agent
│   │   ├── alerting_agent.py       # Change detection and notification agent
│   │   └── orchestrator.py         # Multi-agent workflow orchestration
│   │
│   ├── api/                        # FastAPI REST API implementation
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI app entry point
│   │   ├── crawl.py                # Crawling endpoints
│   │   ├── extraction.py           # Document extraction endpoints
│   │   ├── comparison.py           # Document comparison endpoints
│   │   └── v1/                     # Versioned API structure (future)
│   │       ├── __init__.py
│   │       ├── endpoints/
│   │       └── dependencies.py
│   │
│   ├── config/                     # Configuration management
│   │   ├── __init__.py
│   │   ├── settings.py             # Pydantic-based application settings
│   │   ├── crawling_config.py      # Crawling-specific configuration
│   │   └── llm_config.py           # LLM provider configurations
│   │
│   ├── db/                         # Database and storage integrations
│   │   ├── __init__.py
│   │   ├── mongodb.py              # MongoDB client and operations
│   │   ├── vector_store.py         # Vector database integration (ChromaDB/Pinecone)
│   │   └── file_storage.py         # File system and cloud storage management
│   │
│   ├── models/                     # Data models and schemas
│   │   ├── __init__.py
│   │   ├── pydantic/               # API and configuration schemas
│   │   │   ├── __init__.py
│   │   │   ├── financial_models.py # Financial document data models
│   │   │   ├── crawl_models.py     # Crawling request/response models
│   │   │   └── comparison_models.py # Document comparison models
│   │   └── database/               # Database/ORM models
│   │       ├── __init__.py
│   │       ├── document_model.py   # Document metadata and storage
│   │       └── job_model.py        # Crawling job configurations
│   │
│   ├── services/                   # Business logic and service layer
│   │   ├── __init__.py
│   │   ├── crawling_service.py     # Crawling orchestration service
│   │   ├── extraction_service.py   # Document processing service
│   │   ├── comparison_service.py   # Document comparison service
│   │   ├── indexing_service.py     # Vector indexing and search service
│   │   └── notification_service.py # Alert and notification service
│   │
│   ├── tools/                      # Agent support utilities and tools
│   │   ├── __init__.py
│   │   ├── file_downloader.py      # File download and deduplication
│   │   ├── html_parser.py          # HTML parsing and cleaning
│   │   ├── pdf_processor.py        # PDF processing utilities
│   │   ├── text_processor.py       # Text cleaning and normalization
│   │   ├── embedder.py             # Text embedding generation
│   │   └── scorer.py               # Document relevance scoring
│   │
│   └── utils/                      # Generic helper functions
│       ├── __init__.py
│       ├── logger.py               # Structured logging configuration
│       ├── error_handler.py        # Error handling and exceptions
│       ├── validators.py           # Input validation utilities
│       └── helpers.py              # General utility functions
│
├── downloads/                      # Document storage hierarchy
│   ├── raw/                        # Original downloaded files (PDF, DOCX, HTML)
│   ├── processed/                  # Extracted and processed content
│   ├── failed/                     # Failed downloads and error logs
│   └── metadata/                   # Crawl metadata and tracking info
│
├── prompts/                        # LLM prompt templates and management
│   ├── __init__.py
│   ├── extraction/                 # Document extraction prompts
│   │   ├── financial_extraction.py
│   │   └── general_extraction.py
│   ├── comparison/                 # Document comparison prompts
│   │   └── diff_analysis.py
│   └── crawling/                   # Crawling-related prompts
│       └── relevance_scoring.py
│
├── scripts/                        # Standalone scripts and utilities
│   ├── setup_database.py          # Database initialization
│   ├── seed_test_data.py           # Test data seeding
│   ├── run_pipeline.py             # Full pipeline execution
│   ├── migrate_data.py             # Data migration utilities
│   └── performance_test.py         # Performance testing scripts
│
├── tests/                          # Test suite organization
│   ├── __init__.py
│   ├── unit/                       # Unit tests
│   │   ├── __init__.py
│   │   ├── test_agents/            # Agent-specific tests
│   │   ├── test_services/          # Service layer tests
│   │   └── test_utils/             # Utility function tests
│   ├── integration/                # Integration tests
│   │   ├── __init__.py
│   │   ├── test_crawl_flow.py      # End-to-end crawling tests
│   │   └── test_extraction_flow.py # Document processing tests
│   └── fixtures/                   # Test data and fixtures
│       ├── sample_documents/
│       └── mock_responses/
│
├── docs/                           # Project documentation
│   ├── README.md                   # Documentation index
│   ├── setup/                      # Setup and installation guides
│   │   ├── installation.md
│   │   ├── configuration.md
│   │   └── deployment.md
│   ├── api/                        # API documentation
│   │   ├── endpoints.md
│   │   └── examples.md
│   ├── architecture/               # System design documentation
│   │   ├── overview.md
│   │   ├── agents.md
│   │   └── data_flow.md
│   ├── guides/                     # User and developer guides
│   │   ├── getting-started.md
│   │   ├── adding-sources.md
│   │   └── troubleshooting.md
│   └── changehistory/              # Implementation history
│       └── migration-notes.md
│
├── ProjectPlan/                    # Product planning and specifications
│   ├── PRD.md                      # Product Requirements Document
│   ├── Architecture.md             # System architecture overview
│   ├── Plan.md                     # Development timeline and milestones
│   └── TASK.md                     # Task breakdown and tracking
│
└── .kiro/                          # Kiro IDE configuration
    ├── settings/                   # IDE-specific settings
    │   └── mcp.json               # Model Context Protocol configuration
    ├── steering/                   # AI assistant steering rules
    │   ├── Global Engineering Rules.md  # This file
    │   └── Code Standards.md       # Coding standards and practices
    └── specs/                      # Feature specifications and planning
        └── [feature-name]/         # Individual feature spec directories
```

## 📂 Directory Purpose Guidelines

### Core Application (`app/`)

#### `agents/` - Agent-Based Architecture

- **Purpose**: Contains all autonomous agents that perform specific tasks in the document processing pipeline
- **Structure**: Each agent should be self-contained with clear interfaces
- **Key Files**:
  - `base.py`: Abstract base classes and common agent interfaces
  - `*_agent.py`: Individual agent implementations
  - `orchestrator.py`: Multi-agent workflow coordination

#### `api/` - REST API Layer

- **Purpose**: FastAPI endpoints and HTTP request handling
- **Structure**: Organize by feature/domain, use versioning for breaking changes
- **Key Files**:
  - `main.py`: FastAPI application entry point
  - `*.py`: Feature-specific endpoint modules
  - `v1/`: Versioned API structure for future compatibility

#### `config/` - Configuration Management

- **Purpose**: Centralized configuration using Pydantic models
- **Structure**: Separate configs by domain/feature
- **Key Files**:
  - `settings.py`: Main application settings
  - `*_config.py`: Feature-specific configurations

#### `models/` - Data Models

- **Purpose**: Data validation and serialization schemas
- **Structure**: Separate Pydantic models from database models
- **CRITICAL**: Follow centralized Pydantic model architecture (see #[[file:Pydantic Model Architecture.md]])
- **Subdirectories**:
  - `pydantic/`: API schemas and validation models (CENTRALIZED - no models in service files)
    - `api_models.py`: API request/response models
    - `job_models.py`: Job management models
    - `integration_models.py`: Integration-specific models
    - `financial_models.py`: Financial data structures
  - `database/`: ORM/database models

#### `services/` - Business Logic Layer

- **Purpose**: Core business logic and orchestration
- **Structure**: Service classes that coordinate agents and handle complex workflows
- **Pattern**: Each service should have a clear single responsibility

#### `tools/` - Agent Support Utilities

- **Purpose**: Reusable tools and utilities used by agents
- **Structure**: Focused, single-purpose utility modules
- **Examples**: File processors, text analyzers, embedding generators

#### `utils/` - Generic Helpers

- **Purpose**: General-purpose utility functions
- **Structure**: Common helpers used across the entire application
- **Key Files**:
  - `logger.py`: Structured logging configuration
  - `error_handler.py`: Exception handling utilities
  - `validators.py`: Input validation helpers

### Frontend Application (`frontend/`)

#### `src/components/` - React Components (MANDATORY shadcn/ui)

- **Purpose**: Reusable UI components organized by functionality
- **Structure**: Hierarchical organization from generic to specific
- **CRITICAL**: ALL UI components MUST use shadcn/ui - NO custom UI components allowed
- **Subdirectories**:
  - `ui/`: shadcn/ui components ONLY (Button, Input, Dialog, etc.)
  - `forms/`: Form-specific components using shadcn/ui form components
  - `charts/`: Data visualization components using Recharts with shadcn/ui styling
  - `layout/`: Navigation, sidebar, header using shadcn/ui layout components

#### `src/pages/` - Page Components

- **Purpose**: Top-level page components that represent routes
- **Structure**: Each page has its own directory with related components
- **Pattern**: Pages orchestrate components and handle data fetching
- **Key Directories**:
  - `Dashboard/`: Main dashboard with job overview
  - `CreateJob/`: Job creation and editing forms
  - `JobDetails/`: Individual job management and monitoring
  - `Analytics/`: System analytics and reporting
  - `Settings/`: Application configuration

#### `src/services/` - External Integrations

- **Purpose**: API communication and external service integration
- **Structure**: Service classes with clear interfaces
- **Key Files**:
  - `api.ts`: Main API service with HTTP client
  - `websocket.ts`: Real-time communication service
  - `storage.ts`: Local storage and caching utilities

#### `src/hooks/` - Custom React Hooks

- **Purpose**: Reusable stateful logic and data fetching
- **Structure**: Focused hooks for specific functionality
- **Pattern**: Use React Query for server state, custom hooks for UI logic
- **Examples**: `useJobs`, `useWebSocket`, `useLocalStorage`

#### `src/store/` - State Management

- **Purpose**: Application state management and configuration
- **Structure**: Separate server state (React Query) from client state (Zustand)
- **Key Files**:
  - `app-store.ts`: Global client state with Zustand
  - `query-client.ts`: React Query configuration and cache settings

#### `src/types/` - TypeScript Definitions

- **Purpose**: Type safety and API contract definitions
- **Structure**: Organized by domain and functionality
- **Pattern**: Mirror backend Pydantic models for consistency
- **Key Files**:
  - `job.ts`: Job and execution related types
  - `api.ts`: API request/response types
  - `forms.ts`: Form validation schemas with Zod

### External Directories

#### `downloads/` - Document Storage

- **Purpose**: Hierarchical storage for processed documents
- **Structure**: Organized by processing stage and status
- **Subdirectories**:
  - `raw/`: Original downloaded files
  - `processed/`: Extracted and processed content
  - `failed/`: Failed processing attempts with error logs
  - `metadata/`: Crawl metadata and tracking information

#### `prompts/` - LLM Prompt Management

- **Purpose**: Centralized prompt templates and management
- **Structure**: Organized by agent/feature domain
- **Pattern**: Version control prompts, use template inheritance

#### `scripts/` - Standalone Utilities

- **Purpose**: One-off scripts and maintenance utilities
- **Structure**: Self-contained scripts for setup, migration, and testing
- **Usage**: Should be runnable independently of the main application

#### `tests/` - Test Suite

- **Purpose**: Comprehensive testing coverage
- **Structure**: Mirror the `app/` directory structure
- **Organization**:
  - `unit/`: Fast, isolated tests
  - `integration/`: Cross-component tests
  - `fixtures/`: Test data and mock objects

#### `docs/` - Documentation

- **Purpose**: Project documentation and guides
- **Structure**: Organized by audience and purpose
- **Key Sections**:
  - `setup/`: Installation and configuration
  - `api/`: API documentation and examples
  - `architecture/`: System design documentation
  - `guides/`: User and developer guides

## 🗂️ File Organization Rules

### Naming Conventions

#### Backend (Python)
- **Python files**: Use `snake_case.py`
- **Configuration files**: Descriptive names (`settings.py`, `crawling_config.py`)
- **Test files**: Prefix with `test_` for automatic discovery

#### Frontend (TypeScript/React)
- **Component files**: Use `PascalCase.tsx` for components
- **Hook files**: Use `camelCase.ts` with `use` prefix (`useJobs.ts`)
- **Service files**: Use `camelCase.ts` (`api.ts`, `websocket.ts`)
- **Type files**: Use `camelCase.ts` (`job.ts`, `forms.ts`)
- **Test files**: Use `ComponentName.test.tsx` or `hookName.test.ts`

#### General
- **Documentation**: Use `kebab-case.md` or descriptive names
- **Configuration files**: Use appropriate extension (`.json`, `.js`, `.ts`)

### File Size Guidelines

- **Keep focused**: Single responsibility per file
- **Split large files**: Break files over 500 lines into smaller modules
- **Logical grouping**: Group related functions and classes together

### Import Organization

#### Backend (Python)
- **Absolute imports**: Use absolute imports from project root
- **Clear dependencies**: Make module dependencies explicit
- **Avoid circular imports**: Structure modules to prevent circular dependencies

#### Frontend (TypeScript/React)
- **Import order**: External libraries, internal modules, relative imports
- **Path aliases**: Use `@/` for src directory imports (configured in Vite)
- **Type imports**: Use `import type` for TypeScript type-only imports
- **Component imports**: Group related imports and use named exports

Example frontend import structure:
```typescript
// External libraries
import React from 'react';
import { useQuery } from '@tanstack/react-query';

// Internal services and types
import { apiService } from '@/services/api';
import type { Job } from '@/types/job';

// Components
import { Button } from '@/components/ui/button';
import { JobCard } from '@/components/JobCard';

// Relative imports (if needed)
import './ComponentName.css';
```

### Path Resolution Pattern

Scripts should use proper path resolution:

```python
# Add project root to Python path
import os
import sys
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
```

## � Core Principles

### Agent-Based Architecture

- Each agent has a single, focused responsibility
- Agents are autonomous and communicate through well-defined interfaces
- Use the orchestrator for complex multi-agent workflows

### Separation of Concerns

#### Backend Architecture
- **API Layer**: Request handling and validation
- **Service Layer**: Business logic orchestration
- **Agent Layer**: Specialized processing tasks
- **Model Layer**: Data validation and serialization
- **Tool Layer**: Reusable utilities

#### Frontend Architecture
- **Page Layer**: Route-level components and data orchestration
- **Component Layer**: Reusable UI components and business logic
- **Service Layer**: API communication and external integrations
- **Hook Layer**: Stateful logic and data fetching abstractions
- **Store Layer**: Application state management

### Configuration Management

- Centralized configuration in `app/config/`
- Use Pydantic models for type-safe configuration
- Environment-specific settings externalized

### Error Handling

#### Backend Error Handling
- Structured error handling with custom exceptions
- Proper logging with correlation IDs
- Graceful degradation and fault tolerance

#### Frontend Error Handling
- Global error boundary for React component errors
- API error handling with user-friendly messages
- Loading states and skeleton screens for better UX
- Toast notifications for user feedback

## 🚨 MANDATORY: shadcn/ui Component Enforcement

### Critical Frontend Development Rules

#### ✅ ALWAYS REQUIRED
- **Use shadcn/ui components** for ALL UI elements
- **Import with lowercase paths**: `@/components/ui/button` (NOT `@/components/ui/Button`)
- **Use shadcn/ui blocks** for complex layouts (dashboard, forms, tables)
- **Follow shadcn/ui composition patterns** for component architecture
- **Use shadcn/ui form components** with react-hook-form integration

#### ❌ STRICTLY FORBIDDEN
- Creating custom Button, Input, Card, Select, Table, or any UI components
- Using capital letters in shadcn/ui import paths
- Overriding shadcn/ui component styles with custom CSS
- Building forms without shadcn/ui form components
- Creating custom layout components when shadcn/ui alternatives exist

#### Required shadcn/ui Installation Commands
```bash
# Core Components (MANDATORY)
npx shadcn@latest add button input label textarea
npx shadcn@latest add card badge progress tabs
npx shadcn@latest add select checkbox radio-group switch

# Layout Components (MANDATORY)
npx shadcn@latest add table separator breadcrumb
npx shadcn@latest add dropdown-menu sheet dialog
npx shadcn@latest add sidebar navigation-menu

# shadcn/ui Blocks (HIGHLY RECOMMENDED)
npx shadcn@latest add dashboard-01    # Complete dashboard layout
npx shadcn@latest add sidebar-02      # Advanced sidebar layout
npx shadcn@latest add authentication-01  # Auth forms

# Form Components (MANDATORY)
npx shadcn@latest add form calendar date-picker
npx shadcn@latest add slider toggle accordion

# Feedback Components (MANDATORY)
npx shadcn@latest add toast alert skeleton
npx shadcn@latest add collapsible
```

#### Correct shadcn/ui Usage Pattern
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

const MyComponent = () => (
  <Card>
    <CardHeader>
      <CardTitle>User Form</CardTitle>
    </CardHeader>
    <CardContent className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="name">Name</Label>
        <Input id="name" placeholder="Enter name" />
      </div>
      <Button type="submit">Submit</Button>
    </CardContent>
  </Card>
)

// ❌ FORBIDDEN - Never create these
const CustomButton = () => <button>...</button>
const CustomInput = () => <input>...</input>
const CustomCard = () => <div className="card">...</div>
```

### Frontend-Backend Integration

#### API Communication Pattern
```typescript
// Frontend service mirrors backend API structure
class ApiService {
  // Maps to FastAPI endpoint: GET /api/jobs
  async getJobs(filters?: JobFilters): Promise<Job[]>
  
  // Maps to FastAPI endpoint: POST /api/jobs
  async createJob(config: JobConfig): Promise<Job>
  
  // Maps to FastAPI endpoint: GET /api/jobs/{job_id}
  async getJob(id: string): Promise<Job>
}
```

#### Real-time Updates
- WebSocket connection to FastAPI WebSocket endpoints
- React Query cache invalidation on real-time updates
- Optimistic updates for better user experience

#### Type Safety
- Frontend TypeScript types mirror backend Pydantic models
- Shared type definitions ensure API contract consistency
- Zod schemas for runtime validation match backend validation

## 🔗 Context-Aware References

When working on specific aspects of the system, the following steering documents provide comprehensive guidance:

### For Technology Decisions

- **When to reference #[[file:Tech Stack.md]]**:
  - Choosing between different LLM providers
  - Adding new dependencies or tools
  - Understanding technology migration paths
  - Making infrastructure decisions

### For Architectural Design

- **When to reference #[[file:Architecture Principles.md]]**:
  - Designing new agents or services
  - Planning system scalability improvements
  - Implementing security or monitoring features
  - Designing integration patterns

### For Implementation Details

- **When to reference #[[file:Code Standards.md]]**:
  - Writing new code or refactoring existing code
  - Setting up testing frameworks
  - Implementing error handling patterns
  - Following coding conventions and best practices

- **When to reference #[[file:Pydantic Model Architecture.md]]**:
  - Creating new Pydantic models or data structures
  - Refactoring existing models from service files
  - Implementing API request/response models
  - Setting up model validation and factory functions

### Smart Context Loading

The AI assistant should automatically reference these documents when:

- Questions involve specific technology choices or comparisons
- Architectural decisions or system design discussions arise
- Code implementation details or best practices are needed
- Complex integration or scalability topics are discussed

## 🔒 ENFORCEMENT RULES (NON-NEGOTIABLE)

### Pydantic Model Architecture Enforcement

**These rules are MANDATORY and will be enforced in ALL code reviews:**

#### Code Review Rejection Criteria
**Pull requests will be IMMEDIATELY REJECTED if they contain:**
- Pydantic models defined in service files (`app/services/*.py`)
- Duplicate model definitions across multiple files
- Models not following centralized architecture in `app/models/pydantic/`
- Missing field validation with Pydantic `Field()` constraints
- Plain string fields instead of proper enums for status/type fields
- Models without comprehensive docstrings and field descriptions

#### Pre-Development Checklist
**Before creating ANY new Pydantic model, developers MUST:**
1. Check existing models in `app/models/pydantic/` for reusability
2. Determine appropriate module based on model purpose
3. Follow naming conventions and validation patterns
4. Include factory functions for common creation patterns
5. Add comprehensive tests for model validation
6. Document all fields with descriptions

### shadcn/ui Component Enforcement

**These rules are MANDATORY and will be enforced in ALL code reviews:**

#### Code Review Rejection Criteria
**Pull requests will be IMMEDIATELY REJECTED if they contain:**
- Custom UI components when shadcn/ui alternatives exist
- Incorrect import paths using capital letters (`@/components/ui/Button`)
- Custom styling that overrides shadcn/ui components
- Forms not using shadcn/ui form components
- Tables not using shadcn/ui Table components
- Layouts not using shadcn/ui blocks where applicable
- Any custom Button, Input, Card, Select, Dialog, or other UI components

#### Pre-Development Checklist
**Before writing ANY frontend code, developers MUST:**
1. Check https://ui.shadcn.com/docs/components for available components
2. Install required shadcn/ui components: `npx shadcn@latest add [component-name]`
3. Use shadcn/ui blocks for complex layouts: https://ui.shadcn.com/blocks
4. Verify all imports use lowercase paths
5. Ensure forms use shadcn/ui form components with react-hook-form

#### Code Review Checklist
**Reviewers MUST verify:**
- [ ] No custom UI components created when shadcn/ui alternative exists
- [ ] All imports use lowercase paths (`@/components/ui/button`)
- [ ] Components follow shadcn/ui composition patterns
- [ ] Forms use shadcn/ui form components with react-hook-form
- [ ] Tables use shadcn/ui Table components
- [ ] Layouts use shadcn/ui blocks where applicable
- [ ] No custom styling overrides shadcn/ui components
- [ ] Proper TypeScript types used with shadcn/ui components
- [ ] Accessibility maintained through shadcn/ui components

#### Exception Process (RARE)
**If shadcn/ui doesn't provide a needed component:**
1. **Verify** component doesn't exist in shadcn/ui documentation
2. **Check** if it can be composed from existing shadcn/ui components
3. **Search** shadcn/ui roadmap for planned components
4. **Create** GitHub issue requesting the component
5. **Get approval** from tech lead before creating custom component
6. **Follow** shadcn/ui design patterns in custom component
7. **Plan** migration when shadcn/ui adds the component

### Developer Onboarding Requirements
**All developers MUST complete before contributing:**
1. Read shadcn/ui documentation: https://ui.shadcn.com
2. Understand shadcn/ui component composition patterns
3. Learn shadcn/ui installation and usage: `npx shadcn@latest add`
4. Study shadcn/ui blocks for complex layouts
5. Practice shadcn/ui theming and customization
6. Review existing codebase shadcn/ui usage patterns

### Common shadcn/ui Patterns (MANDATORY REFERENCE)

#### Dashboard Layout Pattern (USE BLOCKS FIRST)

**PREFERRED APPROACH: Use shadcn/ui Blocks**
```bash
# Option 1: Complete dashboard (RECOMMENDED)
npx shadcn@latest add dashboard-01

# Option 2: Sidebar + custom content
npx shadcn@latest add sidebar-02
```

**FALLBACK: Manual composition (only if blocks don't fit)**
```typescript
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Button } from '@/components/ui/button'

const Dashboard = () => (
  <div className="space-y-6">
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">Total Jobs</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">1,234</div>
          <p className="text-xs text-muted-foreground">+20.1% from last month</p>
        </CardContent>
      </Card>
    </div>
  </div>
)
```

#### Form Layout Pattern
```typescript
import { useForm } from 'react-hook-form'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

const JobForm = () => {
  const { register, handleSubmit, formState: { errors } } = useForm()
  
  return (
    <Card>
      <CardHeader>
        <CardTitle>Create Job</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="name">Job Name</Label>
          <Input 
            id="name" 
            {...register('name', { required: true })}
            className={errors.name ? 'border-red-500' : ''}
          />
        </div>
        <Button type="submit" className="w-full">Create Job</Button>
      </CardContent>
    </Card>
  )
}
```

#### Data Table Pattern
```typescript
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

const JobsTable = ({ jobs }) => (
  <Table>
    <TableHeader>
      <TableRow>
        <TableHead>Name</TableHead>
        <TableHead>Status</TableHead>
        <TableHead>Actions</TableHead>
      </TableRow>
    </TableHeader>
    <TableBody>
      {jobs.map((job) => (
        <TableRow key={job.id}>
          <TableCell>{job.name}</TableCell>
          <TableCell><Badge>{job.status}</Badge></TableCell>
          <TableCell><Button size="sm">View</Button></TableCell>
        </TableRow>
      ))}
    </TableBody>
  </Table>
)
```

### Resources (MANDATORY READING)
- **shadcn/ui Documentation**: https://ui.shadcn.com
- **shadcn/ui Components**: https://ui.shadcn.com/docs/components
- **shadcn/ui Blocks**: https://ui.shadcn.com/blocks
- **Radix UI Documentation**: https://www.radix-ui.com
- **Tailwind CSS**: https://tailwindcss.com

---

_This directory structure and reference system supports the scalable, agent-based financial document processing platform. The modular steering documents ensure comprehensive guidance while maintaining optimal performance._

**CRITICAL**: All frontend development MUST use shadcn/ui components. No exceptions without explicit tech lead approval.

_Last Updated: 2025-01-25_
_Version: 4.0.0 - Added Mandatory shadcn/ui Enforcement_
