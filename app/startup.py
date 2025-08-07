"""
System Startup and Initialization for DocIQ-Crawling Integration

Handles system startup, database initialization, configuration validation,
and health checks during application bootstrap.
"""

import asyncio
import logging
import sys
from typing import Dict, Any, Optional
from datetime import datetime, timezone
import signal
import os

from app.config.settings import settings
from app.config.integrated_validation import validate_system_configuration
from app.db.database_manager import get_database_manager, close_database_manager
from app.utils.logger import get_logger

logger = get_logger(__name__)


class SystemStartup:
    """
    Manages system startup and initialization process.
    Ensures all components are properly configured and connected before serving requests.
    """
    
    def __init__(self):
        self.startup_time = datetime.now(timezone.utc)
        self.initialization_complete = False
        self.shutdown_handlers = []
        self._setup_signal_handlers()
        
        logger.info(f"System startup initiated at {self.startup_time.isoformat()}")
    
    def _setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, initiating graceful shutdown...")
            asyncio.create_task(self.shutdown())
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    async def initialize_system(self) -> bool:
        """
        Initialize the entire system with comprehensive validation and setup.
        
        Returns:
            bool: True if initialization successful, False otherwise
        """
        try:
            logger.info("Starting system initialization...")
            
            # Step 1: Validate configuration
            logger.info("Step 1: Validating system configuration...")
            config_valid = await self._validate_configuration()
            if not config_valid:
                logger.error("Configuration validation failed - aborting startup")
                return False
            
            # Step 2: Initialize database connections
            logger.info("Step 2: Initializing database connections...")
            db_initialized = await self._initialize_databases()
            if not db_initialized:
                logger.error("Database initialization failed - aborting startup")
                return False
            
            # Step 3: Verify system health
            logger.info("Step 3: Performing initial health check...")
            health_check_passed = await self._perform_health_check()
            if not health_check_passed:
                logger.error("Initial health check failed - aborting startup")
                return False
            
            # Step 4: Initialize monitoring (if enabled)
            if settings.enable_monitoring:
                logger.info("Step 4: Initializing monitoring system...")
                monitoring_initialized = await self._initialize_monitoring()
                if not monitoring_initialized:
                    logger.warning("Monitoring initialization failed - continuing without monitoring")
            
            # Step 5: Log startup summary
            await self._log_startup_summary()
            
            self.initialization_complete = True
            logger.info("System initialization completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"System initialization failed with exception: {str(e)}")
            return False
    
    async def _validate_configuration(self) -> bool:
        """Validate system configuration"""
        try:
            validation_result = await validate_system_configuration()
            
            if validation_result.is_valid:
                logger.info("Configuration validation passed")
                
                # Log warnings if any
                warnings = validation_result.get_warnings()
                if warnings:
                    logger.warning(f"Configuration has {len(warnings)} warnings:")
                    for warning in warnings[:5]:  # Log first 5 warnings
                        logger.warning(f"  - {warning.message}")
                
                return True
            else:
                logger.error("Configuration validation failed")
                
                # Log errors
                errors = validation_result.get_errors()
                logger.error(f"Configuration has {len(errors)} errors:")
                for error in errors:
                    logger.error(f"  - [{error.category}] {error.message}")
                
                # Log missing required variables
                if validation_result.missing_required:
                    logger.error("Missing required environment variables:")
                    for var in validation_result.missing_required:
                        logger.error(f"  - {var}")
                
                return False
                
        except Exception as e:
            logger.error(f"Configuration validation failed: {str(e)}")
            return False
    
    async def _initialize_databases(self) -> bool:
        """Initialize database connections"""
        try:
            # Initialize the comprehensive database manager
            db_manager = await get_database_manager()
            
            if db_manager.is_initialized:
                logger.info("Database manager initialized successfully")
                
                # Log database information
                if db_manager.mongodb_health.is_healthy:
                    logger.info(f"MongoDB connected: {settings.mongodb_database}")
                else:
                    logger.error(f"MongoDB connection failed: {db_manager.mongodb_health.last_error}")
                    return False
                
                if db_manager.chromadb_health.is_healthy:
                    logger.info(f"ChromaDB connected: {settings.chromadb_host}:{settings.chromadb_port}")
                else:
                    logger.error(f"ChromaDB connection failed: {db_manager.chromadb_health.last_error}")
                    return False
            else:
                logger.error("Database manager initialization failed")
                return False
            
            # Also initialize the database service used by APIs
            from app.services.database import db_service
            await db_service.connect()
            logger.info("Database service initialized successfully")
            
            return True
                
        except Exception as e:
            logger.error(f"Database initialization failed: {str(e)}")
            return False
    
    async def _perform_health_check(self) -> bool:
        """Perform initial system health check"""
        try:
            db_manager = await get_database_manager()
            health_status = await db_manager.health_check()
            
            if health_status["overall_status"] in ["healthy", "degraded"]:
                logger.info(f"Initial health check passed: {health_status['overall_status']}")
                
                # Log component status
                for component, status in health_status.get("databases", {}).items():
                    if isinstance(status, dict) and "is_healthy" in status:
                        health_indicator = "✓" if status["is_healthy"] else "✗"
                        logger.info(f"  {health_indicator} {status.get('name', component)}: {status.get('response_time_ms', 0):.1f}ms")
                
                return True
            else:
                logger.error(f"Initial health check failed: {health_status['overall_status']}")
                return False
                
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return False
    
    async def _initialize_monitoring(self) -> bool:
        """Initialize monitoring system"""
        try:
            # This is a placeholder for monitoring system initialization
            # In a real implementation, this would set up metrics collection,
            # health check scheduling, and alerting systems
            
            logger.info(f"Monitoring enabled on port {settings.metrics_port}")
            logger.info(f"Health check interval: {settings.health_check_interval}s")
            
            # Schedule periodic health checks
            asyncio.create_task(self._schedule_health_checks())
            
            return True
            
        except Exception as e:
            logger.error(f"Monitoring initialization failed: {str(e)}")
            return False
    
    async def _schedule_health_checks(self):
        """Schedule periodic health checks"""
        try:
            while True:
                await asyncio.sleep(settings.health_check_interval)
                
                try:
                    db_manager = await get_database_manager()
                    health_status = await db_manager.health_check()
                    
                    if health_status["overall_status"] != "healthy":
                        logger.warning(f"Health check alert: System status is {health_status['overall_status']}")
                        
                        # Log unhealthy components
                        for db_name, db_status in health_status.get("databases", {}).items():
                            if isinstance(db_status, dict) and not db_status.get("is_healthy", True):
                                logger.warning(f"  Unhealthy component: {db_status.get('name', db_name)} - {db_status.get('error', 'Unknown error')}")
                
                except Exception as e:
                    logger.error(f"Scheduled health check failed: {str(e)}")
                    
        except asyncio.CancelledError:
            logger.info("Health check scheduling cancelled")
        except Exception as e:
            logger.error(f"Health check scheduling failed: {str(e)}")
    
    async def _log_startup_summary(self):
        """Log comprehensive startup summary"""
        try:
            startup_duration = (datetime.now(timezone.utc) - self.startup_time).total_seconds()
            
            logger.info("=" * 60)
            logger.info("SYSTEM STARTUP SUMMARY")
            logger.info("=" * 60)
            logger.info(f"Application: {settings.app_name} v{settings.app_version}")
            logger.info(f"Environment: {settings.environment}")
            logger.info(f"Startup Time: {startup_duration:.2f} seconds")
            logger.info(f"Debug Mode: {settings.debug}")
            logger.info("")
            
            logger.info("API Configuration:")
            logger.info(f"  Host: {settings.api_host}")
            logger.info(f"  Port: {settings.api_port}")
            logger.info(f"  CORS Origins: {', '.join(settings.get_cors_origins())}")
            logger.info("")
            
            logger.info("Database Configuration:")
            logger.info(f"  MongoDB: {settings.mongodb_database}")
            logger.info(f"  ChromaDB: {settings.chromadb_host}:{settings.chromadb_port}")
            logger.info("")
            
            logger.info("LLM Configuration:")
            logger.info(f"  Provider: {settings.llm_provider}")
            logger.info(f"  Model: {settings.llm_model}")
            logger.info(f"  Temperature: {settings.llm_temperature}")
            logger.info("")
            
            logger.info("Embedding Configuration:")
            logger.info(f"  Provider: {settings.embedding_provider}")
            logger.info(f"  Model: {settings.embedding_model}")
            logger.info(f"  Chunk Size: {settings.chunk_size}")
            logger.info("")
            
            logger.info("Feature Status:")
            features = {
                "Crawling": settings.enable_crawling,
                "DocIQ": settings.enable_dociq,
                "PDF Extraction": settings.enable_pdf_extraction,
                "Financial Extraction": settings.enable_financial_extraction,
                "Embeddings": settings.enable_embeddings,
                "Change Detection": settings.enable_change_detection,
                "Q&A": settings.enable_qa,
                "Monitoring": settings.enable_monitoring
            }
            
            for feature, enabled in features.items():
                status = "✓ Enabled" if enabled else "✗ Disabled"
                logger.info(f"  {feature}: {status}")
            
            logger.info("")
            logger.info("Processing Configuration:")
            logger.info(f"  Max Concurrent Jobs: {settings.max_concurrent_jobs}")
            logger.info(f"  Max File Size: {settings.max_file_size_mb}MB")
            logger.info(f"  Processing Timeout: {settings.processing_timeout}s")
            logger.info(f"  Retry Attempts: {settings.retry_attempts}")
            logger.info("")
            
            logger.info("Storage Paths:")
            storage_paths = {
                "Upload": settings.upload_path,
                "Raw Files": settings.raw_files_path,
                "Processed Files": settings.processed_files_path,
                "ChromaDB": settings.chromadb_persist_directory
            }
            
            for path_name, path_value in storage_paths.items():
                logger.info(f"  {path_name}: {path_value}")
            
            logger.info("=" * 60)
            logger.info("SYSTEM READY TO SERVE REQUESTS")
            logger.info("=" * 60)
            
        except Exception as e:
            logger.error(f"Failed to log startup summary: {str(e)}")
    
    async def shutdown(self):
        """Graceful system shutdown"""
        try:
            logger.info("Initiating graceful system shutdown...")
            
            # Cancel scheduled tasks
            for task in asyncio.all_tasks():
                if not task.done():
                    task.cancel()
            
            # Close database connections
            await close_database_manager()
            
            # Also close the database service
            from app.services.database import db_service
            await db_service.disconnect()
            
            # Run custom shutdown handlers
            for handler in self.shutdown_handlers:
                try:
                    await handler()
                except Exception as e:
                    logger.error(f"Shutdown handler failed: {str(e)}")
            
            shutdown_duration = (datetime.now(timezone.utc) - self.startup_time).total_seconds()
            logger.info(f"System shutdown completed after {shutdown_duration:.2f} seconds uptime")
            
        except Exception as e:
            logger.error(f"Error during shutdown: {str(e)}")
        finally:
            # Force exit if needed
            sys.exit(0)
    
    def add_shutdown_handler(self, handler):
        """Add custom shutdown handler"""
        self.shutdown_handlers.append(handler)
    
    @property
    def is_initialized(self) -> bool:
        """Check if system is fully initialized"""
        return self.initialization_complete
    
    def get_startup_info(self) -> Dict[str, Any]:
        """Get startup information"""
        return {
            "startup_time": self.startup_time.isoformat(),
            "initialization_complete": self.initialization_complete,
            "uptime_seconds": (datetime.now(timezone.utc) - self.startup_time).total_seconds(),
            "app_name": settings.app_name,
            "app_version": settings.app_version,
            "environment": settings.environment
        }


# Global startup manager instance
_startup_manager: Optional[SystemStartup] = None


async def initialize_system() -> bool:
    """Initialize the system and return success status"""
    global _startup_manager
    
    if _startup_manager is None:
        _startup_manager = SystemStartup()
    
    return await _startup_manager.initialize_system()


async def shutdown_system():
    """Shutdown the system gracefully"""
    global _startup_manager
    
    if _startup_manager is not None:
        await _startup_manager.shutdown()


def get_startup_manager() -> Optional[SystemStartup]:
    """Get the startup manager instance"""
    return _startup_manager


def is_system_initialized() -> bool:
    """Check if system is initialized"""
    return _startup_manager is not None and _startup_manager.is_initialized


# FastAPI lifespan event handlers
async def startup_event():
    """FastAPI startup event handler"""
    success = await initialize_system()
    if not success:
        logger.error("System initialization failed - application will not start")
        sys.exit(1)


async def shutdown_event():
    """FastAPI shutdown event handler"""
    await shutdown_system()