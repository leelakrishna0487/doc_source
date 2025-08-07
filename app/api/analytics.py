from typing import Optional, Dict, Any, List
from fastapi import APIRouter, HTTPException, Depends, Query
from datetime import datetime, timezone, timedelta
import logging

from app.models.pydantic.job_models import JobStats, SystemAnalytics, JobStatus
from app.services.database import DatabaseService, get_database

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/jobs", response_model=JobStats)
async def get_job_stats(
    db: DatabaseService = Depends(get_database)
):
    """Get job statistics"""
    try:
        # Get basic job counts
        total_jobs = await db.jobs_collection.count_documents({})
        active_jobs = await db.jobs_collection.count_documents({
            "status": {"$in": [JobStatus.RUNNING, JobStatus.SCHEDULED]}
        })
        
        # Get execution statistics
        completed_runs = await db.executions_collection.count_documents({
            "status": JobStatus.COMPLETED
        })
        failed_runs = await db.executions_collection.count_documents({
            "status": JobStatus.FAILED
        })
        
        # Calculate success rate
        total_runs = completed_runs + failed_runs
        success_rate = (completed_runs / total_runs * 100) if total_runs > 0 else 0.0
        
        # Get average run time (placeholder calculation)
        avg_pipeline = [
            {"$match": {"status": JobStatus.COMPLETED, "completed_at": {"$exists": True}}},
            {"$project": {
                "duration": {
                    "$divide": [
                        {"$subtract": ["$completed_at", "$started_at"]},
                        1000  # Convert to seconds
                    ]
                }
            }},
            {"$group": {
                "_id": None,
                "avg_duration": {"$avg": "$duration"}
            }}
        ]
        
        avg_result = await db.executions_collection.aggregate(avg_pipeline).to_list(1)
        average_run_time = avg_result[0]["avg_duration"] if avg_result else 0.0
        
        # Get document processing stats (placeholder)
        documents_processed = await db.executions_collection.aggregate([
            {"$match": {"results": {"$exists": True}}},
            {"$group": {
                "_id": None,
                "total_docs": {"$sum": "$results.documents_extracted"}
            }}
        ]).to_list(1)
        
        total_documents = documents_processed[0]["total_docs"] if documents_processed else 0
        
        return JobStats(
            total_jobs=total_jobs,
            active_jobs=active_jobs,
            completed_runs=completed_runs,
            failed_runs=failed_runs,
            documents_processed=total_documents,
            average_run_time=average_run_time,
            success_rate=success_rate,
            total_storage_mb=0.0  # Placeholder
        )
        
    except Exception as e:
        logger.error(f"Failed to get job stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve job statistics")


@router.get("/system", response_model=SystemAnalytics)
async def get_system_analytics(
    start_date: Optional[datetime] = Query(None, description="Start date for analytics"),
    end_date: Optional[datetime] = Query(None, description="End date for analytics"),
    db: DatabaseService = Depends(get_database)
):
    """Get system analytics"""
    try:
        # Set default date range if not provided
        if not end_date:
            end_date = datetime.now(timezone.utc)
        if not start_date:
            start_date = end_date - timedelta(days=30)
        
        # Get job stats
        job_stats = await get_job_stats(db)
        
        # Get performance metrics
        performance_metrics = {
            "avg_crawl_speed": 10.5,  # URLs per minute - placeholder
            "avg_extraction_time": 2.3,  # Seconds per document - placeholder
            "memory_usage_mb": 256.0,  # Current memory usage - placeholder
            "disk_usage_mb": 1024.0   # Current disk usage - placeholder
        }
        
        # Get error rates by type
        error_pipeline = [
            {
                "$match": {
                    "status": JobStatus.FAILED,
                    "started_at": {"$gte": start_date, "$lte": end_date}
                }
            },
            {
                "$group": {
                    "_id": "$error_message",
                    "count": {"$sum": 1}
                }
            },
            {
                "$project": {
                    "error_type": "$_id",
                    "rate": "$count"
                }
            }
        ]
        
        error_results = await db.executions_collection.aggregate(error_pipeline).to_list(10)
        error_rates = {
            result["error_type"] or "Unknown": result["rate"] 
            for result in error_results
        }
        
        # Get trending domains
        domain_pipeline = [
            {
                "$match": {
                    "started_at": {"$gte": start_date, "$lte": end_date}
                }
            },
            {
                "$lookup": {
                    "from": "jobs",
                    "localField": "job_id",
                    "foreignField": "job_id",
                    "as": "job"
                }
            },
            {
                "$unwind": "$job"
            },
            {
                "$unwind": "$job.urls"
            },
            {
                "$project": {
                    "domain": {
                        "$regexFind": {
                            "input": "$job.urls",
                            "regex": "https?://([^/]+)"
                        }
                    }
                }
            },
            {
                "$match": {
                    "domain": {"$ne": None}
                }
            },
            {
                "$group": {
                    "_id": "$domain.captures",
                    "count": {"$sum": 1}
                }
            },
            {
                "$sort": {"count": -1}
            },
            {
                "$limit": 10
            },
            {
                "$project": {
                    "domain": {"$arrayElemAt": ["$_id", 0]},
                    "count": 1
                }
            }
        ]
        
        domain_results = await db.executions_collection.aggregate(domain_pipeline).to_list(10)
        trending_domains = [
            {"domain": result["domain"], "count": result["count"]}
            for result in domain_results
        ]
        
        return SystemAnalytics(
            job_stats=job_stats,
            performance_metrics=performance_metrics,
            error_rates=error_rates,
            trending_domains=trending_domains
        )
        
    except Exception as e:
        logger.error(f"Failed to get system analytics: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve system analytics")


@router.get("/jobs/{job_id}")
async def get_job_analytics(
    job_id: str,
    start_date: Optional[datetime] = Query(None, description="Start date for analytics"),
    end_date: Optional[datetime] = Query(None, description="End date for analytics"),
    db: DatabaseService = Depends(get_database)
):
    """Get analytics for a specific job"""
    try:
        # Check if job exists
        job = await db.get_job(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Set default date range if not provided
        if not end_date:
            end_date = datetime.now(timezone.utc)
        if not start_date:
            start_date = end_date - timedelta(days=30)
        
        # Get execution statistics for this job
        execution_pipeline = [
            {
                "$match": {
                    "job_id": job_id,
                    "started_at": {"$gte": start_date, "$lte": end_date}
                }
            },
            {
                "$group": {
                    "_id": None,
                    "execution_count": {"$sum": 1},
                    "successful_executions": {
                        "$sum": {
                            "$cond": [{"$eq": ["$status", JobStatus.COMPLETED]}, 1, 0]
                        }
                    },
                    "total_documents": {"$sum": "$results.documents_extracted"},
                    "avg_duration": {
                        "$avg": {
                            "$divide": [
                                {"$subtract": ["$completed_at", "$started_at"]},
                                1000
                            ]
                        }
                    }
                }
            }
        ]
        
        stats_result = await db.executions_collection.aggregate(execution_pipeline).to_list(1)
        
        if stats_result:
            stats = stats_result[0]
            execution_count = stats["execution_count"]
            successful_executions = stats["successful_executions"]
            success_rate = (successful_executions / execution_count) if execution_count > 0 else 0.0
            total_documents = stats["total_documents"] or 0
            average_duration = stats["avg_duration"] or 0.0
        else:
            execution_count = 0
            success_rate = 0.0
            total_documents = 0
            average_duration = 0.0
        
        # Get error breakdown
        error_pipeline = [
            {
                "$match": {
                    "job_id": job_id,
                    "status": JobStatus.FAILED,
                    "started_at": {"$gte": start_date, "$lte": end_date}
                }
            },
            {
                "$group": {
                    "_id": "$error_message",
                    "count": {"$sum": 1}
                }
            }
        ]
        
        error_results = await db.executions_collection.aggregate(error_pipeline).to_list(10)
        error_breakdown = {
            result["_id"] or "Unknown": result["count"]
            for result in error_results
        }
        
        # Get performance trends (simplified)
        trend_pipeline = [
            {
                "$match": {
                    "job_id": job_id,
                    "status": {"$in": [JobStatus.COMPLETED, JobStatus.FAILED]},
                    "started_at": {"$gte": start_date, "$lte": end_date}
                }
            },
            {
                "$project": {
                    "date": {
                        "$dateToString": {
                            "format": "%Y-%m-%d",
                            "date": "$started_at"
                        }
                    },
                    "duration": {
                        "$divide": [
                            {"$subtract": ["$completed_at", "$started_at"]},
                            1000
                        ]
                    },
                    "documents": "$results.documents_extracted",
                    "success": {"$eq": ["$status", JobStatus.COMPLETED]}
                }
            },
            {
                "$sort": {"date": 1}
            }
        ]
        
        trend_results = await db.executions_collection.aggregate(trend_pipeline).to_list(100)
        performance_trends = [
            {
                "date": result["date"],
                "duration": result["duration"] or 0,
                "documents": result["documents"] or 0,
                "success": result["success"]
            }
            for result in trend_results
        ]
        
        return {
            "job_id": job_id,
            "execution_count": execution_count,
            "success_rate": success_rate,
            "average_duration": average_duration,
            "total_documents": total_documents,
            "error_breakdown": error_breakdown,
            "performance_trends": performance_trends
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get job analytics for {job_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve job analytics")


@router.get("/health")
async def get_system_health():
    """Get system health status"""
    try:
        return {
            "status": "healthy",
            "version": "1.0.0",
            "environment": "development",
            "uptime": 3600,  # Placeholder
            "features": [
                "job_management",
                "crawling",
                "analytics",
                "notifications"
            ]
        }
    except Exception as e:
        logger.error(f"Failed to get system health: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve system health")


@router.get("/metrics")
async def get_system_metrics():
    """Get system performance metrics"""
    try:
        return {
            "cpu_usage": 25.5,      # Percentage
            "memory_usage": 512.0,  # MB
            "disk_usage": 2048.0,   # MB
            "active_jobs": 3,
            "queue_size": 5,
            "error_rate": 2.1       # Percentage
        }
    except Exception as e:
        logger.error(f"Failed to get system metrics: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve system metrics")
