from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config.settings import settings
from app.startup import startup_event, shutdown_event, get_startup_manager
from app.api import extraction, analytics, health
from app.api.dociq import (
    settings as dociq_settings,
    documents as dociq_documents,
    extraction as dociq_extraction,
    qa as dociq_qa,
    comparison as dociq_comparison,
    workflow as dociq_workflow,
    export as dociq_export,
    chromadb_status,
    jobs as dociq_jobs
)
from app.api.crawlmaster import (
    jobs as crawlmaster_jobs,
    execution as crawlmaster_execution
)
from app.api.integration import (
    jobs as integration_jobs,
    workflows as integration_workflows,
    monitoring as integration_monitoring
)

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format=settings.log_format
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """FastAPI lifespan context manager for startup and shutdown events"""
    # Startup
    logger.info("Starting DocIQ-Crawling Integration System...")
    await startup_event()
    
    yield
    
    # Shutdown
    logger.info("Shutting down DocIQ-Crawling Integration System...")
    await shutdown_event()


# Create FastAPI app with lifespan management
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered document crawling and processing system with DocIQ™ integration for comprehensive financial document intelligence",
    debug=settings.debug,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include core API routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(extraction.router, prefix="/api", tags=["extraction"])
app.include_router(analytics.router, prefix="/api", tags=["analytics"])

# Include enhanced integration routers
from app.api import search
app.include_router(search.router, prefix="/api", tags=["search"])

# Include crawlmaster routers
app.include_router(crawlmaster_jobs.router, prefix="/api", tags=["crawlmaster-jobs"])
app.include_router(crawlmaster_execution.router, prefix="/api", tags=["crawlmaster-execution"])

# Include DocIQ routers
app.include_router(dociq_settings.router, prefix="/api")
app.include_router(dociq_documents.router, prefix="/api")
app.include_router(dociq_extraction.router, prefix="/api")
app.include_router(dociq_qa.router, prefix="/api")
app.include_router(dociq_comparison.router, prefix="/api")
app.include_router(dociq_workflow.router, prefix="/api")
app.include_router(dociq_export.router, prefix="/api")
app.include_router(chromadb_status.router, prefix="/api")
app.include_router(dociq_jobs.router, prefix="/api")

# Include integration routers
app.include_router(integration_jobs.router, prefix="/api", tags=["integration-jobs"])
app.include_router(integration_workflows.router, prefix="/api", tags=["integration-workflows"])
app.include_router(integration_monitoring.router, prefix="/api", tags=["integration-monitoring"])


@app.get("/")
async def root():
    """Root endpoint with system information"""
    startup_manager = get_startup_manager()
    startup_info = startup_manager.get_startup_info() if startup_manager else {}
    
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "environment": settings.environment,
        "status": "initialized" if startup_manager and startup_manager.is_initialized else "initializing",
        "uptime_seconds": startup_info.get("uptime_seconds", 0),
        "features": {
            "crawling": settings.enable_crawling,
            "dociq": settings.enable_dociq,
            "pdf_extraction": settings.enable_pdf_extraction,
            "financial_extraction": settings.enable_financial_extraction,
            "embeddings": settings.enable_embeddings,
            "change_detection": settings.enable_change_detection,
            "qa": settings.enable_qa,
            "monitoring": settings.enable_monitoring
        },
        "endpoints": {
            "docs": "/docs",
            "health": "/api/health",
            "crawlmaster": "/api/crawlmaster",
            "dociq": "/api/dociq",
            "integration": "/api/integration"
        }
    }


@app.get("/api/info")
async def system_info():
    """Detailed system information endpoint"""
    startup_manager = get_startup_manager()
    startup_info = startup_manager.get_startup_info() if startup_manager else {}
    
    return {
        "system": {
            "app_name": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment,
            "debug_mode": settings.debug,
            "startup_time": startup_info.get("startup_time"),
            "uptime_seconds": startup_info.get("uptime_seconds", 0),
            "initialization_complete": startup_info.get("initialization_complete", False)
        },
        "api": {
            "host": settings.api_host,
            "port": settings.api_port,
            "prefix": settings.api_prefix,
            "cors_origins": settings.get_cors_origins(),
            "structure": {
                "crawlmaster": {
                    "jobs": "/api/crawlmaster/jobs",
                    "execution": "/api/crawlmaster/jobs/{job_id}/execute",
                    "health": "/api/crawlmaster/health"
                },
                "dociq": {
                    "jobs": "/api/dociq/jobs",
                    "settings": "/api/dociq/settings",
                    "documents": "/api/dociq/documents",
                    "extraction": "/api/dociq/extraction",
                    "qa": "/api/dociq/qa",
                    "comparison": "/api/dociq/comparison",
                    "workflow": "/api/dociq/workflow",
                    "export": "/api/dociq/export",
                    "chromadb": "/api/dociq/chromadb"
                },
                "integration": {
                    "jobs": "/api/integration/jobs",
                    "workflows": "/api/integration/workflows",
                    "monitoring": "/api/integration/monitoring"
                }
            }
        },
        "databases": {
            "mongodb": {
                "database": settings.mongodb_database,
                "max_connections": settings.mongodb_max_connections
            },
            "chromadb": {
                "host": settings.chromadb_host,
                "port": settings.chromadb_port,
                "persist_directory": settings.chromadb_persist_directory
            }
        },
        "llm": {
            "provider": settings.llm_provider.value,
            "model": settings.llm_model,
            "temperature": settings.llm_temperature,
            "max_tokens": settings.llm_max_tokens
        },
        "embedding": {
            "provider": settings.embedding_provider.value,
            "model": settings.embedding_model,
            "chunk_size": settings.chunk_size,
            "chunk_overlap": settings.chunk_overlap
        },
        "processing": {
            "max_concurrent_jobs": settings.max_concurrent_jobs,
            "max_file_size_mb": settings.max_file_size_mb,
            "processing_timeout": settings.processing_timeout,
            "retry_attempts": settings.retry_attempts
        },
        "features": {
            "crawling": settings.enable_crawling,
            "dociq": settings.enable_dociq,
            "pdf_extraction": settings.enable_pdf_extraction,
            "financial_extraction": settings.enable_financial_extraction,
            "embeddings": settings.enable_embeddings,
            "change_detection": settings.enable_change_detection,
            "qa": settings.enable_qa,
            "monitoring": settings.enable_monitoring,
            "backup": settings.enable_backup,
            "integration": True
        },
        "modules": {
            "crawlmaster": {
                "description": "Crawling job management and execution",
                "endpoints": ["jobs", "execution", "configuration"],
                "status": "active"
            },
            "dociq": {
                "description": "Document intelligence and processing",
                "endpoints": ["jobs", "settings", "documents", "extraction", "qa", "comparison", "workflow", "export", "chromadb"],
                "status": "active"
            },
            "integration": {
                "description": "Cross-system integration and workflows",
                "endpoints": ["jobs", "workflows", "monitoring"],
                "status": "active"
            }
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    # Log startup information
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(f"API will be available at: http://{settings.api_host}:{settings.api_port}")
    
    uvicorn.run(
        "app.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
        log_level=settings.log_level.lower(),
        access_log=True
    )