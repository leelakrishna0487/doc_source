import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.analytics import router as analytics_router
from app.api.crawlmaster.jobs import router as crawlmaster_jobs_router
from app.api.crawlmaster.execution import router as crawlmaster_execution_router
from app.api.dociq.jobs import router as dociq_jobs_router
from app.services.database import db_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager with enhanced error handling"""
    # Startup
    logger.info("Starting Document Sourcing & Comparison Platform API")
    
    try:
        # Step 1: Validate environment variables
        logger.info("Validating environment configuration...")
        required_env_vars = ["MONGODB_URL", "MONGODB_DATABASE"]
        missing_vars = []
        
        for var in required_env_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            error_msg = f"Missing required environment variables: {', '.join(missing_vars)}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.info("Environment configuration validated successfully")
        
        # Step 2: Initialize database connection
        logger.info("Initializing database connection...")
        await db_service.connect()
        logger.info("Database connected successfully")
        
        # Step 3: Perform health check
        logger.info("Performing initial health check...")
        health = await db_service.health_check()
        if health["status"] != "healthy":
            error_msg = f"Database health check failed: {health.get('error', 'Unknown error')}"
            logger.error(error_msg)
            raise RuntimeError(error_msg)
        
        logger.info(f"Health check passed - Response time: {health.get('response_time_ms', 0):.1f}ms")
        
        # Step 4: Log startup summary
        logger.info("=" * 50)
        logger.info("APPLICATION STARTUP COMPLETE")
        logger.info("=" * 50)
        logger.info(f"Database: {os.getenv('MONGODB_DATABASE')}")
        logger.info(f"MongoDB URL: {os.getenv('MONGODB_URL')}")
        logger.info(f"API Host: {os.getenv('API_HOST', '0.0.0.0')}")
        logger.info(f"API Port: {os.getenv('API_PORT', '8000')}")
        logger.info("Ready to serve requests!")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        logger.error("Application startup failed - exiting")
        # Clean up any partial connections
        try:
            await db_service.disconnect()
        except:
            pass
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Document Sourcing & Comparison Platform API")
    try:
        await db_service.disconnect()
        logger.info("Database disconnected successfully")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")
    
    logger.info("Application shutdown complete")


app = FastAPI(
    title="Document Sourcing & Comparison Platform",
    description="API for managing document crawling jobs, analytics, and system monitoring",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {
        "message": "Welcome to the Document Sourcing & Comparison Platform API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/analytics/health"
    }


@app.get("/health")
async def health_check():
    """Comprehensive health check endpoint"""
    try:
        # Check database health
        db_health = await db_service.health_check()
        
        # Determine overall status
        overall_status = "healthy"
        if db_health["status"] != "healthy":
            overall_status = "unhealthy"
        
        return {
            "status": overall_status,
            "service": "Document Sourcing API",
            "version": "1.0.0",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "components": {
                "database": {
                    "status": db_health["status"],
                    "response_time_ms": db_health.get("response_time_ms", 0),
                    "database_name": db_health.get("database", "unknown"),
                    "collections": db_health.get("collections", {}),
                    "error": db_health.get("error")
                }
            },
            "environment": {
                "mongodb_url": os.getenv("MONGODB_URL", "not_set"),
                "database_name": os.getenv("MONGODB_DATABASE", "not_set"),
                "debug_mode": os.getenv("DEBUG", "false").lower() == "true"
            }
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "Document Sourcing API",
            "version": "1.0.0",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": str(e),
            "components": {
                "database": {
                    "status": "unhealthy",
                    "error": str(e)
                }
            }
        }


# Include routers
app.include_router(crawlmaster_jobs_router, prefix="/api")
app.include_router(crawlmaster_execution_router, prefix="/api")
app.include_router(dociq_jobs_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
