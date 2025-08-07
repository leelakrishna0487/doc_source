# Document Sourcing & Comparison Platform

## Overview

This is a comprehensive, AI-powered document processing platform that combines web crawling, document extraction, and financial intelligence through DocIQ™ integration. The platform features a modular API architecture with specialized services for different document processing workflows.

### Key Features

- **Modular API Architecture** with domain-specific endpoints (CrawlMaster, DocIQ, Integration)
- **Advanced Web Crawling** with intelligent document discovery and classification
- **DocIQ™ Financial Intelligence** for automated financial document processing
- **React Frontend** with modern UI components and real-time updates
- **Multi-provider LLM Support** (OpenAI, Gemini, Anthropic, OpenRouter, VertexAI)
- **Vector Search & Embeddings** for semantic document analysis
- **Change Detection & Monitoring** for document updates
- **Q&A Interface** for natural language document queries
- **Export & Reporting** capabilities for processed documents

## Architecture

### API Structure

The platform is organized into three main API domains:

#### 1. CrawlMaster API (`/api/crawlmaster/`)
- **Jobs Management**: Create, monitor, and manage crawling jobs
- **Execution Engine**: Advanced crawling with intelligent document discovery
- **Configuration**: Flexible crawling parameters and filters

#### 2. DocIQ API (`/api/dociq/`)
- **Document Processing**: Upload and process financial documents
- **Financial Extraction**: AI-powered extraction of financial data
- **Q&A Interface**: Natural language queries on processed documents
- **Change Detection**: Monitor document changes and updates
- **Export Services**: Generate reports and export processed data
- **Vector Search**: Semantic search across document collections

#### 3. Integration API (`/api/integration/`)
- **Workflow Management**: Orchestrate multi-step document processing
- **Cross-System Jobs**: Combine crawling and DocIQ processing
- **Monitoring**: Real-time status and performance metrics

### Frontend Architecture

- **React Application** with TypeScript and modern UI components
- **shadcn/ui Components** for consistent, accessible interface
- **Real-time Updates** via WebSocket connections
- **Responsive Design** optimized for desktop and mobile
- **State Management** with Zustand and React Query

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- MongoDB
- ChromaDB (for vector storage)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd document-sourcing-platform
   ```

2. **Backend Setup**
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Copy environment template
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **Start the Backend**
   ```bash
   # From project root
   python -m uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
   ```

### API Endpoints

#### CrawlMaster Endpoints
- `POST /api/crawlmaster/jobs` - Create crawling job
- `GET /api/crawlmaster/jobs` - List crawling jobs
- `GET /api/crawlmaster/jobs/{job_id}` - Get job details
- `POST /api/crawlmaster/jobs/{job_id}/execute` - Execute job

#### DocIQ Endpoints
- `POST /api/dociq/documents` - Upload document
- `GET /api/dociq/extraction/{job_id}` - Get extraction results
- `POST /api/dociq/qa` - Ask questions about documents
- `GET /api/dociq/comparison` - Compare document versions
- `POST /api/dociq/export` - Export processed data

#### Integration Endpoints
- `POST /api/integration/jobs` - Create integration workflow
- `GET /api/integration/workflows` - List active workflows
- `GET /api/integration/monitoring` - System monitoring

## Configuration

### Environment Variables

Create a `.env` file with the following configuration:

```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=true

# Database Configuration
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=document_platform

# ChromaDB Configuration
CHROMADB_HOST=localhost
CHROMADB_PORT=8001
CHROMADB_PERSIST_DIRECTORY=./chromadb_data

# LLM Provider API Keys
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key
GOOGLE_API_KEY=your_google_key
OPENROUTER_API_KEY=your_openrouter_key

# Feature Flags
ENABLE_CRAWLING=true
ENABLE_DOCIQ=true
ENABLE_PDF_EXTRACTION=true
ENABLE_FINANCIAL_EXTRACTION=true
ENABLE_EMBEDDINGS=true
ENABLE_CHANGE_DETECTION=true
ENABLE_QA=true
ENABLE_MONITORING=true
```

### Development

#### Running Tests
```bash
# Backend tests
pytest tests/

# Frontend tests
cd frontend
npm test
```

#### Code Quality
```bash
# Python linting
flake8 app/
black app/

# TypeScript linting
cd frontend
npm run lint
npm run type-check
```

## Project Structure

```
project-root/
├── app/                          # Backend application
│   ├── api/                      # API endpoints
│   │   ├── crawlmaster/          # Crawling API
│   │   ├── dociq/                # DocIQ API
│   │   └── integration/          # Integration API
│   ├── agents/                   # AI agents
│   ├── models/                   # Data models
│   │   └── pydantic/             # Pydantic models
│   ├── services/                 # Business logic
│   └── utils/                    # Utilities
├── frontend/                     # React frontend
│   ├── src/
│   │   ├── components/           # UI components
│   │   ├── pages/                # Page components
│   │   ├── services/             # API services
│   │   └── types/                # TypeScript types
└── docs/                         # Documentation
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow the established API structure with domain-specific endpoints
- Use centralized Pydantic models in `app/models/pydantic/`
- Implement comprehensive error handling and logging
- Write tests for new features
- Update documentation for API changes

## Troubleshooting

### Common Issues

1. **Database Connection**: Ensure MongoDB is running and accessible
2. **ChromaDB Issues**: Check ChromaDB service status and port availability
3. **API Key Errors**: Verify all required API keys are set in `.env`
4. **Frontend Build Issues**: Clear node_modules and reinstall dependencies

### Getting Help

- Check the [API documentation](http://localhost:8000/docs) when running locally
- Review the migration guide in `docs/api-reorganization-migration-guide.md`
- Open an issue for bugs or feature requests

## License

MIT License - see LICENSE file for details
