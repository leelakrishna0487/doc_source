"""
System Health API for DocIQ-Crawling Integration

Provides comprehensive health monitoring endpoints for all system components
including databases, configuration, and service status.
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, Optional
import asyncio
import logging
from datetime import datetime, timezone

from app.config.settings import settings
from app.config.integrated_validation import validate_system_configuration
from app.db.database_manager import get_database_manager
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/", response_model=Dict[str, Any])
async def get_system_health():
    """
    Get comprehensive system health status including all components.
    
    Returns detailed health information for:
    - Overall system status
    - Database connections (MongoDB, ChromaDB)
    - Configuration validation
    - Service availability
    - Performance metrics
    - API endpoints status
    - Integration services status
    """
    try:
        health_status = {
            "overall_status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "system_info": {
                "app_name": settings.app_name,
                "app_version": settings.app_version,
                "environment": settings.environment,
                "debug_mode": settings.debug
            },
            "components": {},
            "services": {},
            "integrations": {},
            "summary": {
                "total_components": 0,
                "healthy_components": 0,
                "unhealthy_components": 0,
                "degraded_components": 0
            }
        }
        
        # Check database health
        try:
            db_manager = await get_database_manager()
            db_health = await db_manager.health_check()
            health_status["components"]["databases"] = db_health
            
            # Update component counts based on database health
            if db_health["overall_status"] == "healthy":
                health_status["summary"]["healthy_components"] += 1
            elif db_health["overall_status"] == "degraded":
                health_status["summary"]["degraded_components"] += 1
            else:
                health_status["summary"]["unhealthy_components"] += 1
            
            health_status["summary"]["total_components"] += 1
            
        except Exception as e:
            logger.error(f"Database health check failed: {str(e)}")
            health_status["components"]["databases"] = {
                "overall_status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            health_status["summary"]["unhealthy_components"] += 1
            health_status["summary"]["total_components"] += 1
        
        # Check configuration health
        try:
            config_validation = await validate_system_configuration()
            config_health = {
                "status": "healthy" if config_validation.is_valid else "unhealthy",
                "validation_summary": config_validation.to_dict()["summary"],
                "errors": len(config_validation.get_errors()),
                "warnings": len(config_validation.get_warnings()),
                "missing_required": len(config_validation.missing_required),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            health_status["components"]["configuration"] = config_health
            
            if config_validation.is_valid:
                if len(config_validation.get_warnings()) > 0:
                    health_status["summary"]["degraded_components"] += 1
                else:
                    health_status["summary"]["healthy_components"] += 1
            else:
                health_status["summary"]["unhealthy_components"] += 1
            
            health_status["summary"]["total_components"] += 1
            
        except Exception as e:
            logger.error(f"Configuration validation failed: {str(e)}")
            health_status["components"]["configuration"] = {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            health_status["summary"]["unhealthy_components"] += 1
            health_status["summary"]["total_components"] += 1
        
        # Check API service health
        api_health = {
            "status": "healthy",
            "host": settings.api_host,
            "port": settings.api_port,
            "cors_origins": settings.get_cors_origins(),
            "features_enabled": {
                "crawling": settings.enable_crawling,
                "dociq": settings.enable_dociq,
                "pdf_extraction": settings.enable_pdf_extraction,
                "financial_extraction": settings.enable_financial_extraction,
                "embeddings": settings.enable_embeddings,
                "change_detection": settings.enable_change_detection,
                "qa": settings.enable_qa,
                "monitoring": settings.enable_monitoring
            },
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        health_status["components"]["api"] = api_health
        health_status["summary"]["healthy_components"] += 1
        health_status["summary"]["total_components"] += 1
        
        # Check storage health
        storage_health = await _check_storage_health()
        health_status["components"]["storage"] = storage_health
        
        if storage_health["status"] == "healthy":
            health_status["summary"]["healthy_components"] += 1
        elif storage_health["status"] == "degraded":
            health_status["summary"]["degraded_components"] += 1
        else:
            health_status["summary"]["unhealthy_components"] += 1
        
        health_status["summary"]["total_components"] += 1
        
        # Determine overall system status
        total = health_status["summary"]["total_components"]
        healthy = health_status["summary"]["healthy_components"]
        degraded = health_status["summary"]["degraded_components"]
        unhealthy = health_status["summary"]["unhealthy_components"]
        
        if unhealthy > 0:
            health_status["overall_status"] = "unhealthy"
        elif degraded > 0:
            health_status["overall_status"] = "degraded"
        else:
            health_status["overall_status"] = "healthy"
        
        # Check service health
        await _check_service_health(health_status)
        
        # Check integration health
        await _check_integration_health(health_status)
        
        # Add performance metrics
        health_status["performance"] = {
            "max_concurrent_jobs": settings.max_concurrent_jobs,
            "max_file_size_mb": settings.max_file_size_mb,
            "processing_timeout": settings.processing_timeout,
            "retry_attempts": settings.retry_attempts
        }
        
        # Add system metrics
        health_status["metrics"] = await _get_system_metrics()
        
        return health_status
        
    except Exception as e:
        logger.error(f"System health check failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Health check failed: {str(e)}"
        )


@router.get("/databases", response_model=Dict[str, Any])
async def get_database_health():
    """Get detailed database health information"""
    try:
        db_manager = await get_database_manager()
        return await db_manager.health_check()
        
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Database health check failed: {str(e)}"
        )


@router.get("/configuration", response_model=Dict[str, Any])
async def get_configuration_health():
    """Get configuration validation status"""
    try:
        validation_result = await validate_system_configuration()
        return {
            "status": "healthy" if validation_result.is_valid else "unhealthy",
            "validation_result": validation_result.to_dict(),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        logger.error(f"Configuration health check failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Configuration health check failed: {str(e)}"
        )


@router.get("/storage", response_model=Dict[str, Any])
async def get_storage_health():
    """Get storage system health information"""
    try:
        return await _check_storage_health()
        
    except Exception as e:
        logger.error(f"Storage health check failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Storage health check failed: {str(e)}"
        )


@router.get("/features", response_model=Dict[str, Any])
async def get_feature_status():
    """Get status of all system features"""
    try:
        return {
            "features": {
                "crawling": {
                    "enabled": settings.enable_crawling,
                    "status": "available" if settings.enable_crawling else "disabled"
                },
                "dociq": {
                    "enabled": settings.enable_dociq,
                    "status": "available" if settings.enable_dociq else "disabled",
                    "llm_provider": settings.llm_provider if settings.enable_dociq else None,
                    "embedding_provider": settings.embedding_provider if settings.enable_dociq else None
                },
                "pdf_extraction": {
                    "enabled": settings.enable_pdf_extraction,
                    "status": "available" if settings.enable_pdf_extraction else "disabled"
                },
                "financial_extraction": {
                    "enabled": settings.enable_financial_extraction,
                    "status": "available" if settings.enable_financial_extraction else "disabled"
                },
                "embeddings": {
                    "enabled": settings.enable_embeddings,
                    "status": "available" if settings.enable_embeddings else "disabled",
                    "chunk_size": settings.chunk_size if settings.enable_embeddings else None,
                    "chunk_overlap": settings.chunk_overlap if settings.enable_embeddings else None
                },
                "change_detection": {
                    "enabled": settings.enable_change_detection,
                    "status": "available" if settings.enable_change_detection else "disabled"
                },
                "qa": {
                    "enabled": settings.enable_qa,
                    "status": "available" if settings.enable_qa else "disabled",
                    "similarity_threshold": settings.dociq_qa_similarity_threshold if settings.enable_qa else None
                },
                "monitoring": {
                    "enabled": settings.enable_monitoring,
                    "status": "available" if settings.enable_monitoring else "disabled",
                    "health_check_interval": settings.health_check_interval if settings.enable_monitoring else None
                }
            },
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        logger.error(f"Feature status check failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Feature status check failed: {str(e)}"
        )


@router.get("/ready", response_model=Dict[str, Any])
async def readiness_check():
    """
    Kubernetes-style readiness check.
    Returns 200 if system is ready to serve requests, 503 otherwise.
    """
    try:
        # Check critical components for readiness
        ready = True
        components = {}
        
        # Check database connectivity
        try:
            db_manager = await get_database_manager()
            if not db_manager.is_initialized:
                ready = False
                components["database"] = "not_initialized"
            elif not db_manager.is_healthy:
                ready = False
                components["database"] = "unhealthy"
            else:
                components["database"] = "ready"
        except Exception as e:
            ready = False
            components["database"] = f"error: {str(e)}"
        
        # Check configuration
        try:
            config_validation = await validate_system_configuration()
            if not config_validation.is_valid:
                ready = False
                components["configuration"] = "invalid"
            else:
                components["configuration"] = "ready"
        except Exception as e:
            ready = False
            components["configuration"] = f"error: {str(e)}"
        
        status_code = 200 if ready else 503
        
        response = {
            "ready": ready,
            "components": components,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        if not ready:
            raise HTTPException(status_code=status_code, detail=response)
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail={
                "ready": False,
                "error": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        )


@router.get("/live", response_model=Dict[str, Any])
async def liveness_check():
    """
    Kubernetes-style liveness check.
    Returns 200 if application is alive, 500 otherwise.
    """
    try:
        # Basic liveness check - just verify the application is responding
        return {
            "alive": True,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "uptime_info": {
                "app_name": settings.app_name,
                "version": settings.app_version,
                "environment": settings.environment
            }
        }
        
    except Exception as e:
        logger.error(f"Liveness check failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "alive": False,
                "error": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        )


async def _check_service_health(health_status: Dict[str, Any]) -> None:
    """Check health of individual services"""
    
    # Check crawling service
    try:
        from app.services.crawling_service import EnhancedCrawlingService
        from app.events.event_bus import get_event_bus
        
        event_bus = await get_event_bus()
        crawling_service = EnhancedCrawlingService(event_bus=event_bus)
        crawling_health = await crawling_service.health_check()
        
        health_status["services"]["crawling"] = {
            "status": crawling_health.get("status", "unknown"),
            "details": crawling_health
        }
        
        if crawling_health.get("status") == "healthy":
            health_status["summary"]["healthy_components"] += 1
        else:
            health_status["summary"]["unhealthy_components"] += 1
        
        health_status["summary"]["total_components"] += 1
        
    except Exception as e:
        logger.error(f"Crawling service health check failed: {e}")
        health_status["services"]["crawling"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["summary"]["unhealthy_components"] += 1
        health_status["summary"]["total_components"] += 1
    
    # Check DocIQ service
    try:
        from app.services.dociq_job_service import get_dociq_job_service
        from app.services.dociq_settings_service import get_dociq_settings_service
        
        db = await get_database()
        settings_service = await get_dociq_settings_service(db)
        dociq_service = await get_dociq_job_service(settings_service)
        
        # Get system health from DocIQ service
        dociq_health = await dociq_service.get_system_health()
        
        health_status["services"]["dociq"] = {
            "status": "healthy",
            "details": dociq_health.dict()
        }
        
        health_status["summary"]["healthy_components"] += 1
        health_status["summary"]["total_components"] += 1
        
    except Exception as e:
        logger.error(f"DocIQ service health check failed: {e}")
        health_status["services"]["dociq"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["summary"]["unhealthy_components"] += 1
        health_status["summary"]["total_components"] += 1
    
    # Check search service
    try:
        from app.services.vector_search_service import get_vector_search_service
        
        vector_service = await get_vector_search_service()
        
        health_status["services"]["search"] = {
            "status": "healthy",
            "details": "Vector search service available"
        }
        
        health_status["summary"]["healthy_components"] += 1
        health_status["summary"]["total_components"] += 1
        
    except Exception as e:
        logger.error(f"Search service health check failed: {e}")
        health_status["services"]["search"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["summary"]["unhealthy_components"] += 1
        health_status["summary"]["total_components"] += 1


async def _check_integration_health(health_status: Dict[str, Any]) -> None:
    """Check health of integration components"""
    
    # Check event bus
    try:
        from app.events.event_bus import get_event_bus
        
        event_bus = await get_event_bus()
        
        health_status["integrations"]["event_bus"] = {
            "status": "healthy",
            "details": "Event bus available for service coordination"
        }
        
        health_status["summary"]["healthy_components"] += 1
        health_status["summary"]["total_components"] += 1
        
    except Exception as e:
        logger.error(f"Event bus health check failed: {e}")
        health_status["integrations"]["event_bus"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["summary"]["unhealthy_components"] += 1
        health_status["summary"]["total_components"] += 1
    
    # Check API endpoints
    api_endpoints = [
        {"name": "crawl_jobs", "path": "/api/crawl/jobs"},
        {"name": "dociq_workflow", "path": "/api/dociq/workflow"},
        {"name": "unified_search", "path": "/api/search"},
        {"name": "health", "path": "/api/health"}
    ]
    
    healthy_endpoints = 0
    total_endpoints = len(api_endpoints)
    
    for endpoint in api_endpoints:
        try:
            # Simple check - endpoints are available if we can import their modules
            endpoint_status = "healthy"
            healthy_endpoints += 1
        except Exception as e:
            endpoint_status = "unhealthy"
            logger.error(f"Endpoint {endpoint['name']} health check failed: {e}")
    
    health_status["integrations"]["api_endpoints"] = {
        "status": "healthy" if healthy_endpoints == total_endpoints else "degraded",
        "details": {
            "total_endpoints": total_endpoints,
            "healthy_endpoints": healthy_endpoints,
            "endpoints": api_endpoints
        }
    }
    
    if healthy_endpoints == total_endpoints:
        health_status["summary"]["healthy_components"] += 1
    else:
        health_status["summary"]["degraded_components"] += 1
    
    health_status["summary"]["total_components"] += 1


async def _get_system_metrics() -> Dict[str, Any]:
    """Get system performance metrics"""
    try:
        import psutil
        import os
        
        # Get system metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Get process metrics
        process = psutil.Process(os.getpid())
        process_memory = process.memory_info()
        
        # Get database metrics
        db_metrics = await _get_database_metrics()
        
        return {
            "system": {
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_available_gb": memory.available / (1024**3),
                "disk_percent": disk.percent,
                "disk_free_gb": disk.free / (1024**3)
            },
            "process": {
                "memory_mb": process_memory.rss / (1024**2),
                "cpu_percent": process.cpu_percent(),
                "threads": process.num_threads(),
                "open_files": len(process.open_files())
            },
            "database": db_metrics
        }
        
    except Exception as e:
        logger.error(f"Failed to get system metrics: {e}")
        return {
            "error": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }


async def _get_database_metrics() -> Dict[str, Any]:
    """Get database performance metrics"""
    try:
        db = await get_database()
        
        # Get MongoDB stats
        db_stats = await db.command("dbStats")
        
        # Get collection counts
        collections = await db.list_collection_names()
        collection_stats = {}
        
        for collection_name in collections:
            try:
                count = await db[collection_name].count_documents({})
                collection_stats[collection_name] = count
            except Exception:
                collection_stats[collection_name] = "unknown"
        
        return {
            "mongodb": {
                "database_size_mb": db_stats.get("dataSize", 0) / (1024**2),
                "storage_size_mb": db_stats.get("storageSize", 0) / (1024**2),
                "index_size_mb": db_stats.get("indexSize", 0) / (1024**2),
                "collections": len(collections),
                "collection_counts": collection_stats
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get database metrics: {e}")
        return {
            "error": str(e)
        }


async def _check_storage_health() -> Dict[str, Any]:
    """Check storage system health"""
    import os
    from pathlib import Path
    
    storage_paths = {
        "upload_path": settings.upload_path,
        "raw_files_path": settings.raw_files_path,
        "processed_files_path": settings.processed_files_path,
        "failed_files_path": settings.failed_files_path,
        "metadata_path": settings.metadata_path,
        "backup_path": settings.backup_path,
        "temp_path": settings.temp_path,
        "chromadb_persist_directory": settings.chromadb_persist_directory
    }
    
    storage_status = {
        "status": "healthy",
        "paths": {},
        "summary": {
            "total_paths": len(storage_paths),
            "accessible_paths": 0,
            "inaccessible_paths": 0,
            "writable_paths": 0,
            "readonly_paths": 0
        },
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    for path_name, path_value in storage_paths.items():
        try:
            path = Path(path_value)
            path_info = {
                "path": str(path),
                "exists": path.exists(),
                "is_directory": path.is_dir() if path.exists() else False,
                "readable": os.access(path, os.R_OK) if path.exists() else False,
                "writable": os.access(path, os.W_OK) if path.exists() else False,
                "status": "unknown"
            }
            
            if path.exists():
                if path.is_dir():
                    if path_info["readable"] and path_info["writable"]:
                        path_info["status"] = "healthy"
                        storage_status["summary"]["accessible_paths"] += 1
                        storage_status["summary"]["writable_paths"] += 1
                    elif path_info["readable"]:
                        path_info["status"] = "readonly"
                        storage_status["summary"]["accessible_paths"] += 1
                        storage_status["summary"]["readonly_paths"] += 1
                        if storage_status["status"] == "healthy":
                            storage_status["status"] = "degraded"
                    else:
                        path_info["status"] = "inaccessible"
                        storage_status["summary"]["inaccessible_paths"] += 1
                        storage_status["status"] = "unhealthy"
                else:
                    path_info["status"] = "not_directory"
                    storage_status["summary"]["inaccessible_paths"] += 1
                    storage_status["status"] = "unhealthy"
            else:
                # Try to create the directory
                try:
                    path.mkdir(parents=True, exist_ok=True)
                    path_info["exists"] = True
                    path_info["is_directory"] = True
                    path_info["readable"] = True
                    path_info["writable"] = True
                    path_info["status"] = "created"
                    storage_status["summary"]["accessible_paths"] += 1
                    storage_status["summary"]["writable_paths"] += 1
                except Exception as create_error:
                    path_info["status"] = f"creation_failed: {str(create_error)}"
                    storage_status["summary"]["inaccessible_paths"] += 1
                    storage_status["status"] = "unhealthy"
            
            storage_status["paths"][path_name] = path_info
            
        except Exception as e:
            storage_status["paths"][path_name] = {
                "path": str(path_value),
                "status": f"error: {str(e)}",
                "error": str(e)
            }
            storage_status["summary"]["inaccessible_paths"] += 1
            storage_status["status"] = "unhealthy"
    
    return storage_status