# 📜 Document Sourcing Project Rules

_This document extends the [global engineering standards](./global.md) with project-specific configurations._

## 🏗️ Project Structure

```
project-root/
├── app/
│   ├── agents/              # AI agent implementations
│   │   ├── base.py         # Base agent classes
│   │   └── crawler/        # Web crawling agents
│   ├── models/             # Data models
│   │   ├── pydantic/       # Pydantic models
│   │   └── database/       # Database models
│   ├── schemas/            # API schemas
│   ├── services/           # Business logic
│   └── tools/              # Agent tools
├── prompts/                # LLM prompt templates
│   ├── crawler/           # Crawling-specific prompts
│   └── general/            # General-purpose prompts
├── tests/                  # Test files
│   ├── unit/              # Unit tests
│   └── integration/       # Integration tests
├── scripts/               # Utility scripts
├── ProjectPlan/              # Project planning and context
│   ├── PRD.md                # Product Requirements Document
│   ├── Plan.md               # Project timeline, milestones, dependencies
│   ├── TASK.md               # Task tracker and descriptions
│   └── Architecture.md       # Technical architecture and design
```

> **Note:** For all planning, requirements, and architecture, refer to the ProjectPlan folder and follow the conventions in [global.md](./global.md).

## 🗂️ Respect Folder Structure

- **Rule: structure-compliance**  
  When generating or writing any code (including but not limited to agentic, backend, frontend, or utility code), **follow the defined folder structure** for the entire codebase.

- Do **not create new folders** for models, prompts, schemas, or other components unless a structural change has been reviewed and approved.

**Examples (Global Standards):**

- Pydantic models must go into `/models/pydantic/` or as defined in project-specific `windsurf-rules.md`.
- Prompt templates must go into the `prompts/` folder and use `.jinja` or `.txt` with a metadata file.
- Tool interfaces should go into `tools/`, not mixed inside workflow, agent, or service files.
- API schemas should go into `/schemas/`.
- Business logic should be separated into `/services/` or `/use_cases/` as appropriate.
- Tests must mirror the structure of the code they test under `/tests/`.

## 🛠️ Tech Stack

### Core Technologies

- **Language**: Python 3.11+
- **Package Manager**: Poetry
- **Containerization**: Docker, Docker Compose
- **Version Control**: Git with GitHub

### AI & ML

- **LLM Integration**: LiteLLM for unified LLM API access
- **Supported Providers**: OpenAI, Anthropic, and other LiteLLM-compatible providers
- **Vector Database**: Chroma DB
- **Embeddings**: Provider-agnostic embeddings via LiteLLM
- **Prompt Management**: Structured prompts with LiteLLM's template system

### Backend

- **Web Framework**: FastAPI
- **API Documentation**: Swagger UI, ReDoc
- **Data Validation**: Pydantic v2
- **Async**: asyncio, httpx

### Data Processing

- **HTML Parsing**: BeautifulSoup4, lxml
- **PDF Processing**: PyPDF2, pdfplumber
- **Data Extraction**: Unstructured.io
- **Caching**: Redis

### Development Tools

- **Linting**: ruff, mypy
- **Formatting**: Black, isort
- **Testing**: pytest, pytest-asyncio
- **CI/CD**: GitHub Actions

### Monitoring & Observability

- **Logging**: structlog
- **Metrics**: Prometheus
- **Tracing**: OpenTelemetry

### Infrastructure

- **Container Orchestration**: Kubernetes (optional)
- **Secrets Management**: Vault (optional)
- **Configuration**: pydantic-settings

## 🐍 Python-Specific Rules

### Code Style

- Follow PEP 8 with Black formatting (line length: 88)
- Use `isort` for imports sorting
- Use `ruff` for linting
- Type hints required for all new code

### Dependencies

- Use `poetry` for dependency management
- Pin all dependencies with exact versions
- Document all dependencies in `pyproject.toml`

## 🤖 AI Agent Development

### Agent Implementation

- All agents must inherit from `app.agents.base.Agent`
- Document agent's purpose, inputs, and outputs in class docstring
- Include example usage in docstring

### Tool Development

- Place tools in `app/tools/`
- Each tool must have:
  - Clear docstring with examples
  - Input/output validation with Pydantic
  - Error handling
  - Unit tests

### Prompt Management

- Store prompts in `prompts/` directory
- Use LiteLLM's template system for consistent prompt handling
- Document prompt variables and expected outputs in docstrings
- Example structure:

  ```python
  from litellm import prompt

  system_prompt = """You are a helpful assistant that..."""

  user_prompt = prompt(
      "You are analyzing {{document_type}} documents. "
      "Extract key information about {{topics}}.",
      document_type="financial",
      topics=["revenue", "expenses", "profit"]
  )
  ```

  version: 1.0.0
  description: What this prompt does
  tags: [tag1, tag2]

  ***

  ```

  ```

## 🧪 Testing

### Test Structure

- Follow `pytest` conventions
- Place test files in `tests/` mirroring the app structure
- Use fixtures for common test data

### Test Coverage

- Aim for 80%+ test coverage
- Critical paths should have 90%+ coverage
- Document any excluded code with `# pragma: no cover`

## 🔄 CI/CD

### Pre-commit Hooks

- Install with `pre-commit install`
- Hooks include:
  - Black formatting
  - isort
  - ruff
  - mypy
  - pytest

### GitHub Actions

- Runs on all pushes and PRs
- Includes:
  - Linting
  - Type checking
  - Unit tests
  - Integration tests
  - Security scanning

## 📚 Documentation

### Code Documentation

- Use Google-style docstrings
- Document all public functions and classes
- Include examples where helpful

### Project Documentation

- Keep `README.md` up to date
- Document setup and usage in `docs/`
- Update `CHANGELOG.md` for all releases

## 🚀 Deployment

### Environment Variables

- Document all required environment variables in `.env.example`
- Never commit `.env` to version control
- Use `pydantic-settings` for configuration

### Docker

- Use multi-stage builds
- Keep images small
- Follow security best practices

---

_Last Updated: 2025-07-07_
_Version: 1.0.0_
