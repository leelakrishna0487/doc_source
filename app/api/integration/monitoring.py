"""
Integration Monitoring API

This module provides cross-system monitoring endpoints including:
- Overall system health checks
- Cross-system metrics aggregation
- Unified view of system status
- Active job monitoring across all domains

URL Structure:
- GET    /api/integration/monitoring/health         # Overall system health
- GET    /api/integration/monitoring/metrics        # Cross-system metrics
- GET    /api/integration/monitoring/jobs/active    # All active jobs
- GET    /api/integration/monitoring/jobs/summary   # Job summary statistics
- GET    /api/integration/monitoring/system/status  # System component status
- GET    /api/integration/monitoring/performance    # Performance metrics
- GET    /api/integration/monitoring/alerts         # System alerts and warnings
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from enum import Enum
import logging
from pydantic import BaseModel, Field

from app.models.pydantic.job_models import (
    JobStatus,
    JobType,
    JobPriority
)
from app.models.pydantic.api_models import (
    JobSummary,
    SystemHealthMetrics
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/integration/monitoring", tags=["integration-monitoring"])


# Monitoring Models
class SystemComponentStatus(str, Enum):
    """System component status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class AlertSeverity(str, Enum):
    """Alert severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class SystemHealthResponse(BaseModel):
    """Response model for system health"""
    overall_status: SystemComponentStatus
    components: Dict[str, Dict[str, Any]]
    last_updated: datetime
    uptime_seconds: int
    version: str = "1.0.0"


class SystemMetricsResponse(BaseModel):
    """Response model for system metrics"""
    timestamp: datetime
    crawlmaster_metrics: Dict[str, Any]
    dociq_metrics: Dict[str, Any]
    integration_metrics: Dict[str, Any]
    resource_usage: Dict[str, Any]
    performance_metrics: Dict[str, Any]


class ActiveJobsResponse(BaseModel):
    """Response model for active jobs across all systems"""
    total_active_jobs: int
    jobs_by_type: Dict[str, int]
    jobs_by_status: Dict[str, int]
    jobs_by_priority: Dict[str, int]
    active_jobs: List[JobSummary]
    last_updated: datetime


class JobSummaryStatsResponse(BaseModel):
    """Response model for job summary statistics"""
    total_jobs: int
    jobs_last_24h: int
    jobs_last_7d: int
    jobs_last_30d: int
    success_rate_24h: float
    success_rate_7d: float
    success_rate_30d: float
    average_execution_time_minutes: float
    jobs_by_type: Dict[str, int]
    jobs_by_status: Dict[str, int]
    top_error_types: List[Dict[str, Any]]


class SystemAlert(BaseModel):
    """System alert model"""
    alert_id: str
    severity: AlertSeverity
    component: str
    message: str
    details: Optional[Dict[str, Any]] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None
    is_resolved: bool = False


class SystemAlertsResponse(BaseModel):
    """Response model for system alerts"""
    active_alerts: List[SystemAlert]
    resolved_alerts: List[SystemAlert]
    alert_summary: Dict[str, int]
    last_updated: datetime


class PerformanceMetricsResponse(BaseModel):
    """Response model for performance metrics"""
    timestamp: datetime
    response_times: Dict[str, float]
    throughput: Dict[str, float]
    error_rates: Dict[str, float]
    resource_utilization: Dict[str, float]
    queue_sizes: Dict[str, int]
    active_connections: Dict[str, int]


# Mock data storage (replace with actual monitoring system in production)
system_start_time = datetime.utcnow()
mock_alerts: List[SystemAlert] = []


@router.get("/health", response_model=SystemHealthResponse)
async def get_system_health():
    """
    Get overall system health status
    
    Provides unified view of system status across all components
    including crawlmaster, DocIQ, and integration services.
    """
    try:
        # Mock health check for all components
        components = {
            "crawlmaster": {
                "status": SystemComponentStatus.HEALTHY.value,
                "last_check": datetime.utcnow().isoformat(),
                "response_time_ms": 45,
                "active_jobs": 3,
                "queue_size": 12,
                "details": {
                    "api_status": "operational",
                    "database_status": "operational",
                    "worker_status": "operational"
                }
            },
            "dociq": {
                "status": SystemComponentStatus.HEALTHY.value,
                "last_check": datetime.utcnow().isoformat(),
                "response_time_ms": 67,
                "active_jobs": 2,
                "queue_size": 8,
                "details": {
                    "api_status": "operational",
                    "chromadb_status": "operational",
                    "llm_status": "operational",
                    "extraction_service": "operational"
                }
            },
            "integration": {
                "status": SystemComponentStatus.HEALTHY.value,
                "last_check": datetime.utcnow().isoformat(),
                "response_time_ms": 32,
                "active_jobs": 1,
                "queue_size": 5,
                "details": {
                    "workflow_engine": "operational",
                    "job_coordinator": "operational",
                    "monitoring_service": "operational"
                }
            },
            "database": {
                "status": SystemComponentStatus.HEALTHY.value,
                "last_check": datetime.utcnow().isoformat(),
                "response_time_ms": 15,
                "connections": 25,
                "max_connections": 100,
                "details": {
                    "mongodb_status": "operational",
                    "chromadb_status": "operational",
                    "connection_pool": "healthy"
                }
            },
            "external_services": {
                "status": SystemComponentStatus.HEALTHY.value,
                "last_check": datetime.utcnow().isoformat(),
                "response_time_ms": 120,
                "details": {
                    "llm_provider": "operational",
                    "embedding_service": "operational",
                    "notification_service": "operational"
                }
            }
        }
        
        # Determine overall status
        component_statuses = [comp["status"] for comp in components.values()]
        if all(status == SystemComponentStatus.HEALTHY.value for status in component_statuses):
            overall_status = SystemComponentStatus.HEALTHY
        elif any(status == SystemComponentStatus.UNHEALTHY.value for status in component_statuses):
            overall_status = SystemComponentStatus.UNHEALTHY
        else:
            overall_status = SystemComponentStatus.DEGRADED
        
        # Calculate uptime
        uptime_seconds = int((datetime.utcnow() - system_start_time).total_seconds())
        
        return SystemHealthResponse(
            overall_status=overall_status,
            components=components,
            last_updated=datetime.utcnow(),
            uptime_seconds=uptime_seconds
        )
        
    except Exception as e:
        logger.error(f"Failed to get system health: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get system health: {str(e)}"
        )


@router.get("/metrics", response_model=SystemMetricsResponse)
async def get_system_metrics():
    """
    Get cross-system metrics aggregation
    
    Provides comprehensive metrics from all system components
    for monitoring and performance analysis.
    """
    try:
        # Mock metrics data
        crawlmaster_metrics = {
            "total_jobs": 1250,
            "active_jobs": 3,
            "completed_jobs_24h": 45,
            "failed_jobs_24h": 2,
            "average_job_duration_minutes": 12.5,
            "urls_processed_24h": 2340,
            "documents_discovered_24h": 890,
            "success_rate_24h": 95.6,
            "queue_size": 12,
            "worker_utilization": 0.75
        }
        
        dociq_metrics = {
            "total_extractions": 3450,
            "active_extractions": 2,
            "completed_extractions_24h": 67,
            "failed_extractions_24h": 3,
            "average_extraction_time_minutes": 8.2,
            "documents_processed_24h": 67,
            "confidence_score_average": 0.92,
            "success_rate_24h": 95.5,
            "chromadb_documents": 15670,
            "embedding_queue_size": 8
        }
        
        integration_metrics = {
            "total_integration_jobs": 234,
            "active_integration_jobs": 1,
            "completed_integrations_24h": 12,
            "failed_integrations_24h": 1,
            "average_integration_time_minutes": 25.3,
            "end_to_end_success_rate": 92.3,
            "workflow_queue_size": 5,
            "coordination_overhead_seconds": 45.2
        }
        
        resource_usage = {
            "cpu_usage_percent": 45.2,
            "memory_usage_percent": 67.8,
            "disk_usage_percent": 34.1,
            "network_io_mbps": 12.5,
            "database_connections": 25,
            "active_threads": 48,
            "queue_memory_mb": 156.7
        }
        
        performance_metrics = {
            "api_response_time_ms": {
                "crawlmaster": 45.2,
                "dociq": 67.1,
                "integration": 32.8,
                "monitoring": 15.3
            },
            "throughput_per_minute": {
                "crawl_jobs": 3.2,
                "dociq_extractions": 4.8,
                "integration_jobs": 0.8
            },
            "error_rates_percent": {
                "crawlmaster": 2.1,
                "dociq": 1.8,
                "integration": 3.2
            }
        }
        
        return SystemMetricsResponse(
            timestamp=datetime.utcnow(),
            crawlmaster_metrics=crawlmaster_metrics,
            dociq_metrics=dociq_metrics,
            integration_metrics=integration_metrics,
            resource_usage=resource_usage,
            performance_metrics=performance_metrics
        )
        
    except Exception as e:
        logger.error(f"Failed to get system metrics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get system metrics: {str(e)}"
        )


@router.get("/jobs/active", response_model=ActiveJobsResponse)
async def get_active_jobs():
    """
    Get all active jobs across all systems
    
    Provides unified view of all currently running jobs
    from crawlmaster, DocIQ, and integration systems.
    """
    try:
        # Mock active jobs data
        active_jobs = [
            JobSummary(
                job_id="crawl_001",
                job_name="Financial Reports Crawl",
                job_type=JobType.CRAWL_JOB.value,
                status=JobStatus.RUNNING,
                priority=JobPriority.HIGH,
                created_at=datetime.utcnow() - timedelta(minutes=15),
                updated_at=datetime.utcnow() - timedelta(minutes=2),
                progress_percentage=0.65,
                documents_processed=45,
                documents_total=70
            ),
            JobSummary(
                job_id="dociq_002",
                job_name="Q3 Earnings Extraction",
                job_type=JobType.DOCIQ_EXTRACTION.value,
                status=JobStatus.RUNNING,
                priority=JobPriority.NORMAL,
                created_at=datetime.utcnow() - timedelta(minutes=8),
                updated_at=datetime.utcnow() - timedelta(minutes=1),
                progress_percentage=0.32,
                documents_processed=12,
                documents_total=38
            ),
            JobSummary(
                job_id="integration_003",
                job_name="Full Pipeline - Tech Sector",
                job_type=JobType.INTEGRATION_JOB.value,
                status=JobStatus.RUNNING,
                priority=JobPriority.HIGH,
                created_at=datetime.utcnow() - timedelta(minutes=25),
                updated_at=datetime.utcnow() - timedelta(seconds=30),
                progress_percentage=0.78,
                documents_processed=89,
                documents_total=115
            ),
            JobSummary(
                job_id="crawl_004",
                job_name="SEC Filings Update",
                job_type=JobType.CRAWL_JOB.value,
                status=JobStatus.RUNNING,
                priority=JobPriority.NORMAL,
                created_at=datetime.utcnow() - timedelta(minutes=5),
                updated_at=datetime.utcnow() - timedelta(seconds=45),
                progress_percentage=0.15,
                documents_processed=8,
                documents_total=52
            ),
            JobSummary(
                job_id="dociq_005",
                job_name="Balance Sheet Analysis",
                job_type=JobType.DOCIQ_EXTRACTION.value,
                status=JobStatus.RUNNING,
                priority=JobPriority.LOW,
                created_at=datetime.utcnow() - timedelta(minutes=12),
                updated_at=datetime.utcnow() - timedelta(minutes=1),
                progress_percentage=0.58,
                documents_processed=23,
                documents_total=40
            ),
            JobSummary(
                job_id="crawl_006",
                job_name="Quarterly Reports Scan",
                job_type=JobType.CRAWL_JOB.value,
                status=JobStatus.RUNNING,
                priority=JobPriority.NORMAL,
                created_at=datetime.utcnow() - timedelta(minutes=3),
                updated_at=datetime.utcnow() - timedelta(seconds=20),
                progress_percentage=0.08,
                documents_processed=3,
                documents_total=35
            )
        ]
        
        # Calculate statistics
        total_active_jobs = len(active_jobs)
        
        jobs_by_type = {}
        jobs_by_status = {}
        jobs_by_priority = {}
        
        for job in active_jobs:
            # Count by type
            job_type = job.job_type
            jobs_by_type[job_type] = jobs_by_type.get(job_type, 0) + 1
            
            # Count by status
            status = job.status.value
            jobs_by_status[status] = jobs_by_status.get(status, 0) + 1
            
            # Count by priority
            priority = job.priority.value
            jobs_by_priority[priority] = jobs_by_priority.get(priority, 0) + 1
        
        return ActiveJobsResponse(
            total_active_jobs=total_active_jobs,
            jobs_by_type=jobs_by_type,
            jobs_by_status=jobs_by_status,
            jobs_by_priority=jobs_by_priority,
            active_jobs=active_jobs,
            last_updated=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Failed to get active jobs: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get active jobs: {str(e)}"
        )


@router.get("/jobs/summary", response_model=JobSummaryStatsResponse)
async def get_job_summary_stats():
    """
    Get job summary statistics across all systems
    
    Provides comprehensive statistics about job execution
    including success rates, execution times, and trends.
    """
    try:
        # Mock job statistics
        total_jobs = 5678
        jobs_last_24h = 89
        jobs_last_7d = 567
        jobs_last_30d = 2340
        
        # Success rates
        success_rate_24h = 94.4
        success_rate_7d = 95.2
        success_rate_30d = 93.8
        
        # Average execution time
        average_execution_time_minutes = 18.7
        
        # Jobs by type
        jobs_by_type = {
            JobType.CRAWL_JOB.value: 2890,
            JobType.DOCIQ_EXTRACTION.value: 1567,
            JobType.INTEGRATION_JOB.value: 890,
            JobType.FINANCIAL_EXTRACTION.value: 331
        }
        
        # Jobs by status
        jobs_by_status = {
            JobStatus.COMPLETED.value: 5234,
            JobStatus.FAILED.value: 234,
            JobStatus.RUNNING.value: 6,
            JobStatus.PENDING.value: 156,
            JobStatus.CANCELLED.value: 48
        }
        
        # Top error types
        top_error_types = [
            {"error_type": "timeout", "count": 89, "percentage": 38.0},
            {"error_type": "invalid_format", "count": 67, "percentage": 28.6},
            {"error_type": "network_error", "count": 45, "percentage": 19.2},
            {"error_type": "extraction_failed", "count": 33, "percentage": 14.1}
        ]
        
        return JobSummaryStatsResponse(
            total_jobs=total_jobs,
            jobs_last_24h=jobs_last_24h,
            jobs_last_7d=jobs_last_7d,
            jobs_last_30d=jobs_last_30d,
            success_rate_24h=success_rate_24h,
            success_rate_7d=success_rate_7d,
            success_rate_30d=success_rate_30d,
            average_execution_time_minutes=average_execution_time_minutes,
            jobs_by_type=jobs_by_type,
            jobs_by_status=jobs_by_status,
            top_error_types=top_error_types
        )
        
    except Exception as e:
        logger.error(f"Failed to get job summary stats: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get job summary stats: {str(e)}"
        )


@router.get("/system/status", response_model=Dict[str, Any])
async def get_system_component_status():
    """
    Get detailed status of all system components
    
    Provides detailed status information for each system component
    including version, configuration, and operational metrics.
    """
    try:
        # Mock system component status
        system_status = {
            "api_gateway": {
                "status": SystemComponentStatus.HEALTHY.value,
                "version": "1.2.3",
                "uptime_seconds": int((datetime.utcnow() - system_start_time).total_seconds()),
                "requests_per_minute": 145.7,
                "error_rate_percent": 0.8,
                "response_time_p95_ms": 89.2
            },
            "crawlmaster_service": {
                "status": SystemComponentStatus.HEALTHY.value,
                "version": "2.1.0",
                "active_workers": 8,
                "queue_size": 12,
                "jobs_processed_today": 234,
                "success_rate_today": 95.6,
                "average_job_time_minutes": 12.5
            },
            "dociq_service": {
                "status": SystemComponentStatus.HEALTHY.value,
                "version": "1.8.2",
                "active_extractors": 5,
                "queue_size": 8,
                "extractions_today": 156,
                "success_rate_today": 94.2,
                "average_confidence_score": 0.92
            },
            "integration_service": {
                "status": SystemComponentStatus.HEALTHY.value,
                "version": "1.0.5",
                "active_workflows": 3,
                "queue_size": 5,
                "integrations_today": 23,
                "success_rate_today": 91.3,
                "average_workflow_time_minutes": 25.8
            },
            "database_cluster": {
                "status": SystemComponentStatus.HEALTHY.value,
                "mongodb_status": "operational",
                "chromadb_status": "operational",
                "total_connections": 45,
                "max_connections": 200,
                "query_response_time_ms": 15.3,
                "storage_usage_percent": 34.7
            },
            "message_queue": {
                "status": SystemComponentStatus.HEALTHY.value,
                "total_queues": 12,
                "total_messages": 567,
                "processing_rate_per_second": 23.4,
                "dead_letter_queue_size": 2,
                "memory_usage_mb": 234.5
            }
        }
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "overall_status": SystemComponentStatus.HEALTHY.value,
            "components": system_status,
            "system_info": {
                "environment": "production",
                "region": "us-east-1",
                "deployment_version": "v2.1.0",
                "last_deployment": (datetime.utcnow() - timedelta(days=3)).isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get system component status: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get system component status: {str(e)}"
        )


@router.get("/performance", response_model=PerformanceMetricsResponse)
async def get_performance_metrics():
    """
    Get system performance metrics
    
    Provides detailed performance metrics including response times,
    throughput, error rates, and resource utilization.
    """
    try:
        # Mock performance metrics
        response_times = {
            "crawlmaster_api": 45.2,
            "dociq_api": 67.1,
            "integration_api": 32.8,
            "monitoring_api": 15.3,
            "database_queries": 12.7,
            "external_services": 156.4
        }
        
        throughput = {
            "api_requests_per_second": 23.4,
            "crawl_jobs_per_minute": 3.2,
            "dociq_extractions_per_minute": 4.8,
            "integration_jobs_per_minute": 0.8,
            "documents_processed_per_minute": 45.6
        }
        
        error_rates = {
            "crawlmaster_api": 2.1,
            "dociq_api": 1.8,
            "integration_api": 3.2,
            "database_errors": 0.5,
            "external_service_errors": 4.7
        }
        
        resource_utilization = {
            "cpu_usage_percent": 45.2,
            "memory_usage_percent": 67.8,
            "disk_io_percent": 23.4,
            "network_io_percent": 34.1,
            "database_cpu_percent": 56.7,
            "cache_hit_rate_percent": 89.3
        }
        
        queue_sizes = {
            "crawl_job_queue": 12,
            "dociq_extraction_queue": 8,
            "integration_workflow_queue": 5,
            "notification_queue": 23,
            "dead_letter_queue": 2
        }
        
        active_connections = {
            "api_connections": 145,
            "database_connections": 45,
            "websocket_connections": 23,
            "external_service_connections": 12
        }
        
        return PerformanceMetricsResponse(
            timestamp=datetime.utcnow(),
            response_times=response_times,
            throughput=throughput,
            error_rates=error_rates,
            resource_utilization=resource_utilization,
            queue_sizes=queue_sizes,
            active_connections=active_connections
        )
        
    except Exception as e:
        logger.error(f"Failed to get performance metrics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get performance metrics: {str(e)}"
        )


@router.get("/alerts", response_model=SystemAlertsResponse)
async def get_system_alerts(
    severity: Optional[AlertSeverity] = Query(None, description="Filter by severity"),
    component: Optional[str] = Query(None, description="Filter by component"),
    include_resolved: bool = Query(False, description="Include resolved alerts")
):
    """
    Get system alerts and warnings
    
    Provides current system alerts, warnings, and notifications
    with filtering options for severity and component.
    """
    try:
        # Mock alerts data
        all_alerts = [
            SystemAlert(
                alert_id="alert_001",
                severity=AlertSeverity.WARNING,
                component="crawlmaster",
                message="High queue size detected",
                details={
                    "queue_size": 45,
                    "threshold": 30,
                    "recommendation": "Consider scaling up workers"
                },
                created_at=datetime.utcnow() - timedelta(minutes=15),
                is_resolved=False
            ),
            SystemAlert(
                alert_id="alert_002",
                severity=AlertSeverity.INFO,
                component="dociq",
                message="ChromaDB maintenance completed",
                details={
                    "maintenance_type": "index_optimization",
                    "duration_minutes": 12,
                    "documents_reindexed": 15670
                },
                created_at=datetime.utcnow() - timedelta(hours=2),
                resolved_at=datetime.utcnow() - timedelta(hours=1, minutes=48),
                is_resolved=True
            ),
            SystemAlert(
                alert_id="alert_003",
                severity=AlertSeverity.ERROR,
                component="integration",
                message="Integration job failure rate above threshold",
                details={
                    "failure_rate_percent": 8.5,
                    "threshold_percent": 5.0,
                    "failed_jobs_last_hour": 3,
                    "primary_error": "timeout"
                },
                created_at=datetime.utcnow() - timedelta(minutes=8),
                is_resolved=False
            ),
            SystemAlert(
                alert_id="alert_004",
                severity=AlertSeverity.CRITICAL,
                component="database",
                message="Database connection pool exhaustion",
                details={
                    "active_connections": 195,
                    "max_connections": 200,
                    "utilization_percent": 97.5,
                    "recommendation": "Immediate scaling required"
                },
                created_at=datetime.utcnow() - timedelta(minutes=3),
                is_resolved=False
            ),
            SystemAlert(
                alert_id="alert_005",
                severity=AlertSeverity.WARNING,
                component="external_services",
                message="LLM provider response time degraded",
                details={
                    "current_response_time_ms": 2340,
                    "normal_response_time_ms": 450,
                    "degradation_factor": 5.2,
                    "affected_extractions": 12
                },
                created_at=datetime.utcnow() - timedelta(minutes=25),
                is_resolved=False
            )
        ]
        
        # Filter alerts
        filtered_alerts = all_alerts
        
        if severity:
            filtered_alerts = [alert for alert in filtered_alerts if alert.severity == severity]
        
        if component:
            filtered_alerts = [alert for alert in filtered_alerts if alert.component == component]
        
        # Separate active and resolved alerts
        active_alerts = [alert for alert in filtered_alerts if not alert.is_resolved]
        resolved_alerts = [alert for alert in filtered_alerts if alert.is_resolved]
        
        if not include_resolved:
            resolved_alerts = []
        
        # Calculate alert summary
        alert_summary = {
            "total_active": len(active_alerts),
            "critical": len([a for a in active_alerts if a.severity == AlertSeverity.CRITICAL]),
            "error": len([a for a in active_alerts if a.severity == AlertSeverity.ERROR]),
            "warning": len([a for a in active_alerts if a.severity == AlertSeverity.WARNING]),
            "info": len([a for a in active_alerts if a.severity == AlertSeverity.INFO]),
            "resolved_today": len([a for a in resolved_alerts if a.resolved_at and 
                                 a.resolved_at > datetime.utcnow() - timedelta(days=1)])
        }
        
        return SystemAlertsResponse(
            active_alerts=active_alerts,
            resolved_alerts=resolved_alerts,
            alert_summary=alert_summary,
            last_updated=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Failed to get system alerts: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get system alerts: {str(e)}"
        )


# Import required models at the end to avoid circular imports
from pydantic import BaseModel, Field