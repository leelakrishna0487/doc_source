---
inclusion: manual
---

# 🛠️ Technology Stack

## Overview

This document defines the core technologies and frameworks used across the Document Sourcing & Comparison Platform. These technology choices support the agent-based architecture and ensure consistency across all components.

## Core Framework & Language

- **Python 3.11+**: Primary development language
- **FastAPI**: REST API framework for high-performance async endpoints
- **Pydantic**: Data validation and settings management with type safety
- **asyncio**: Asynchronous programming for concurrent operations

## Agent & AI Technologies

- **Pydantic AI**: Type-safe agent framework with built-in multi-provider LLM support
- **OpenAI Models**: Primary LLM provider (gpt-4, gpt-3.5-turbo) for document analysis
- **Anthropic Claude**: Alternative LLM provider (claude-3-opus, claude-3-sonnet) for complex reasoning
- **Google Gemini**: Additional LLM provider (gemini-1.5-pro, gemini-1.5-flash) for specific use cases
- **Provider Switching**: Native model switching within Pydantic AI framework

## Document Processing

- **crawl4ai**: Advanced web crawling with JavaScript rendering
- **Tesseract OCR**: Optical character recognition for scanned documents
- **pdfplumber**: PDF text and table extraction
- **BeautifulSoup4**: HTML parsing and content extraction
- **Playwright**: Browser automation for dynamic content

## Data Storage & Management

- **MongoDB**: Primary document database for metadata and structured data
- **ChromaDB**: Vector database for semantic search and embeddings
- **Redis**: Caching layer and session storage
- **File System**: Hierarchical document storage with organized directories

## Development & Testing

- **pytest**: Testing framework with fixtures and async support
- **black**: Code formatting and style enforcement
- **isort**: Import sorting and organization
- **mypy**: Static type checking
- **pre-commit**: Git hooks for code quality

## Deployment & Infrastructure

- **Docker**: Containerization for consistent environments
- **Docker Compose**: Local development orchestration
- **uvicorn**: ASGI server for FastAPI applications
- **nginx**: Reverse proxy and load balancing (production)

## Monitoring & Observability

- **Logfire**: Pydantic's observability platform for structured logging and monitoring
- **Structured Logging**: JSON-formatted logs with correlation IDs via Logfire
- **Prometheus**: Metrics collection and monitoring (complementary to Logfire)
- **Grafana**: Metrics visualization and dashboards
- **Sentry**: Error tracking and performance monitoring (backup/alternative)

## Frontend & User Interface

### Production Stack (React) - MANDATORY shadcn/ui
- **React 18**: Modern React with hooks and concurrent features
- **TypeScript**: Type-safe JavaScript for better development experience
- **Vite**: Lightning-fast build tool and development server
- **Tailwind CSS**: Utility-first CSS framework for rapid styling
- **shadcn/ui**: MANDATORY UI component library - ALL UI components MUST use shadcn/ui
- **Radix UI**: Accessible primitives (via shadcn/ui) - NO direct Radix usage
- **class-variance-authority (CVA)**: Component variants (used by shadcn/ui)

### State Management & Data Fetching
- **React Query (TanStack Query)**: Server state management and caching
- **Zustand**: Lightweight client-side state management
- **React Hook Form**: Performant forms with easy validation
- **Zod**: TypeScript-first schema validation

### UI & Visualization (shadcn/ui ENFORCED)
- **shadcn/ui Components**: MANDATORY for ALL UI elements (Button, Input, Card, etc.)
- **shadcn/ui Blocks**: MANDATORY for complex layouts (dashboard, forms, tables)
- **Recharts**: Composable charting library for React (styled with shadcn/ui)
- **React Router v6**: Declarative routing for React applications
- **Lucide React**: Beautiful & consistent icon library (recommended by shadcn/ui)
- **FORBIDDEN**: Custom UI components when shadcn/ui alternatives exist

### Development & Testing
- **Vitest**: Fast unit testing framework
- **React Testing Library**: Simple and complete testing utilities
- **ESLint**: Code linting and quality enforcement
- **Prettier**: Code formatting and style consistency
- **MSW (Mock Service Worker)**: API mocking for testing

### Build & Deployment
- **Vite Build**: Optimized production builds with code splitting
- **Docker**: Containerized deployment with nginx
- **Environment Variables**: Runtime configuration management

### Legacy/Prototyping
- **Streamlit**: Rapid prototyping and internal tools (being migrated to React)

## External Integrations

- **OpenRouter**: Access to multiple LLM providers
- **Pinecone**: Alternative vector database option
- **AWS S3**: Cloud storage for documents (optional)
- **SendGrid**: Email notifications and alerts

## Development Tools

- **Poetry**: Dependency management and packaging
- **pyproject.toml**: Project configuration and metadata
- **GitHub Actions**: CI/CD pipeline automation
- **VS Code**: Recommended IDE with Python extensions

## Security & Configuration

- **python-dotenv**: Environment variable management
- **cryptography**: Encryption and security utilities
- **JWT**: Authentication token management
- **CORS**: Cross-origin resource sharing configuration

## Technology Decision Rationale

### Why FastAPI?

- **High Performance**: Async support with excellent performance
- **Type Safety**: Built-in Pydantic integration for request/response validation
- **Auto Documentation**: Automatic OpenAPI/Swagger documentation generation
- **Modern Python**: Leverages Python 3.6+ type hints and async/await

### Why Pydantic AI?

- **Type Safety**: Built on Pydantic for complete type safety and validation
- **Seamless Integration**: Perfect integration with FastAPI and existing Pydantic models
- **Agent Orchestration**: Clean, pythonic approach to agent workflows
- **Performance**: Lightweight and fast compared to heavier frameworks
- **Structured Outputs**: Native support for structured LLM responses with validation

### Why Logfire?

- **Pydantic Native**: Built by the Pydantic team for seamless integration
- **Structured Observability**: Combines logging, metrics, and tracing in one platform
- **Type-Safe Logging**: Leverages Pydantic models for structured log data
- **Real-time Monitoring**: Live dashboard and alerting capabilities
- **Cost Effective**: More affordable than traditional APM solutions

### Why crawl4ai?

- **JavaScript Rendering**: Handles modern SPAs and dynamic content
- **Performance**: Optimized for large-scale crawling operations
- **Filtering**: Built-in content filtering and relevance scoring
- **Python Native**: Seamless integration with Python ecosystem

### Why MongoDB + ChromaDB?

- **Document Storage**: MongoDB excels at storing document metadata and structured data
- **Vector Search**: ChromaDB optimized for semantic search and similarity matching
- **Complementary**: Each database serves its specific use case effectively
- **Scalability**: Both databases scale horizontally for growing data volumes

### Why Streamlit for Prototyping?

- **Rapid Development**: Quick iteration on UI concepts and workflows
- **Python Native**: No context switching between languages
- **Interactive**: Built-in widgets for data exploration and testing
- **Deployment**: Easy deployment for internal tools and demos

### Technology Integration Strategy

#### Pydantic AI Native Model Support

- **Built-in Providers**: Native support for OpenAI, Anthropic, Google, Groq, Mistral, and more
- **Simple Model Switching**: Change providers with just a model name string (e.g., 'openai:gpt-4', 'anthropic:claude-3-opus')
- **Type Safety**: Structured responses with automatic Pydantic model validation
- **Configuration**: Environment-based model selection and API key management
- **No Additional Dependencies**: Eliminates need for separate LLM abstraction layers or provider SDKs
- **Internal SDK Management**: Pydantic AI handles all provider SDKs internally

#### Logfire + FastAPI Integration

- **Automatic Instrumentation**: Logfire automatically instruments FastAPI applications
- **Request Tracing**: Complete request lifecycle tracking from API to agent execution
- **Pydantic Model Logging**: Structured logging of all Pydantic model operations
- **Performance Monitoring**: Real-time API performance and agent execution metrics

#### Agent Architecture with Pydantic AI

```python
# Example agent structure with Pydantic AI
from pydantic_ai import Agent
from pydantic import BaseModel
import os

class DocumentExtractionResult(BaseModel):
    revenue: float
    expenses: float
    filing_date: str

# Simple model switching - no additional abstraction needed
extraction_agent = Agent(
    'openai:gpt-4',  # or 'anthropic:claude-3-opus', 'gemini:gemini-1.5-pro'
    result_type=DocumentExtractionResult,
    system_prompt="Extract financial data from documents"
)

# Environment-based model selection for different environments
model_name = os.getenv('EXTRACTION_MODEL', 'openai:gpt-4')
extraction_agent = Agent(model_name, result_type=DocumentExtractionResult)

# Configuration via environment variables only:
# OPENAI_API_KEY=your_openai_key
# ANTHROPIC_API_KEY=your_anthropic_key
# GEMINI_API_KEY=your_gemini_key
# No need to install separate openai, anthropic, or google packages!
```

## Version Requirements

```toml
# Core dependencies with minimum versions
fastapi = ">=0.104.0"
pydantic = ">=2.0.0"
pydantic-ai = ">=0.0.1"
logfire = ">=0.1.0"
crawl4ai = ">=0.3.0"
pymongo = ">=4.0.0"
chromadb = ">=0.4.0"
redis = ">=4.0.0"
pytest = ">=7.0.0"
# Note: LLM provider SDKs are handled internally by Pydantic AI
# Only environment variables needed (OPENAI_API_KEY, ANTHROPIC_API_KEY, etc.)
```

## Frontend Architecture Integration

### React + FastAPI Architecture
```
Frontend (React/Vite)     Backend (FastAPI)
├── /dashboard           ←→ /api/jobs
├── /jobs/create         ←→ /api/jobs (POST)
├── /jobs/:id            ←→ /api/jobs/:id
├── /analytics           ←→ /api/analytics
└── /settings            ←→ /api/config

WebSocket Connection     ←→ /ws/jobs (real-time updates)
```

### API Integration Pattern
```typescript
// Frontend service layer integrates with FastAPI
class ApiService {
  private client = axios.create({
    baseURL: process.env.VITE_API_BASE_URL, // Points to FastAPI
  });
  
  async getJobs(): Promise<Job[]> {
    return this.client.get('/api/jobs');
  }
}
```

### Frontend Dependencies (shadcn/ui MANDATORY)
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "typescript": "^5.0.0",
    "@tanstack/react-query": "^5.0.0",
    "zustand": "^4.4.0",
    "react-hook-form": "^7.45.0",
    "zod": "^3.22.0",
    "axios": "^1.5.0",
    "react-router-dom": "^6.15.0",
    "tailwindcss": "^3.3.0",
    "recharts": "^2.8.0",
    "lucide-react": "^0.263.0",
    "@radix-ui/react-*": "^1.0.0",
    "class-variance-authority": "^0.7.0",
    "clsx": "^2.0.0",
    "tailwind-merge": "^1.14.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.0.0",
    "vite": "^4.4.0",
    "vitest": "^0.34.0",
    "@testing-library/react": "^13.4.0",
    "eslint": "^8.45.0",
    "prettier": "^3.0.0",
    "msw": "^1.3.0"
  }
}

# MANDATORY shadcn/ui Setup Commands
npx shadcn@latest init
npx shadcn@latest add button input label card table
npx shadcn@latest add select form dialog sheet
npx shadcn@latest add tabs badge progress toast
```

## 🚨 MANDATORY: shadcn/ui Component System

### Critical Frontend Technology Requirements

#### shadcn/ui Component Library (ENFORCED)
- **Primary UI System**: shadcn/ui is the ONLY allowed UI component library
- **Installation**: `npx shadcn@latest init` followed by component-specific installs
- **Import Pattern**: MUST use lowercase paths: `@/components/ui/button`
- **Composition**: Build complex components by composing shadcn/ui primitives
- **Blocks**: Use shadcn/ui blocks for dashboard, form, and table layouts

#### Required shadcn/ui Components
```bash
# Core UI Components (MANDATORY)
npx shadcn@latest add button input label textarea
npx shadcn@latest add card badge progress tabs
npx shadcn@latest add select checkbox radio-group switch

# Layout Components (MANDATORY)
npx shadcn@latest add table separator breadcrumb
npx shadcn@latest add dropdown-menu sheet dialog
npx shadcn@latest add sidebar navigation-menu

# Form Components (MANDATORY)
npx shadcn@latest add form calendar date-picker
npx shadcn@latest add slider toggle accordion

# Feedback Components (MANDATORY)
npx shadcn@latest add toast alert skeleton collapsible

# shadcn/ui Blocks (HIGHLY RECOMMENDED)
npx shadcn@latest add dashboard-01    # Complete dashboard layout
npx shadcn@latest add sidebar-02      # Advanced sidebar layout
npx shadcn@latest add authentication-01  # Auth forms
```

#### Technology Integration Rules
- **React Hook Form**: MUST integrate with shadcn/ui form components
- **Zod Validation**: MUST work with shadcn/ui form validation patterns
- **Tailwind CSS**: ONLY for layout/spacing, NOT for overriding shadcn/ui styles
- **TypeScript**: MUST use shadcn/ui component prop types
- **Testing**: MUST test shadcn/ui component interactions

#### Forbidden Technologies/Practices
- ❌ Custom Button, Input, Card, Select, or any UI components
- ❌ Direct Radix UI usage (use via shadcn/ui only)
- ❌ Material-UI, Ant Design, or other UI libraries
- ❌ Custom CSS that overrides shadcn/ui component styles
- ❌ Capital letter imports: `@/components/ui/Button`

## Technology Migration Path

### Current State (v1.0)

- Basic crawling with crawl4ai
- PDF extraction with LLMs
- Streamlit POC interface
- File-based document storage

### Near Term (v1.5)

- MongoDB integration for metadata
- ChromaDB for vector search
- Redis caching layer
- Pydantic AI agent orchestration
- Logfire observability implementation
- **React frontend migration from Streamlit with MANDATORY shadcn/ui**

### Future State (v2.0)

- Full React production interface using shadcn/ui exclusively
- Advanced monitoring and alerting
- Multi-tenant architecture
- Cloud deployment options
- **Streamlit completely phased out**
- **100% shadcn/ui component coverage**

---

_This technology stack supports the scalable, agent-based financial document processing platform. Reference this document when making technology choices or adding new dependencies._

_Last Updated: 2025-01-25_
_Version: 1.1.0 - Added React Frontend Stack_
