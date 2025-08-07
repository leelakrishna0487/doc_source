#!/usr/bin/env python3
"""
Minimal working backend for Document Sourcing Platform
No external dependencies required
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import json

app = FastAPI(
    title="Document Sourcing Platform - Simple Mode",
    description="Minimal API without external dependencies",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock data
mock_jobs = [
    {
        "id": "job-1",
        "name": "IBM Financial Reports",
        "type": "crawl_job",
        "status": "completed",
        "created_at": "2024-01-15T10:00:00Z",
        "progress": 100,
        "documents_found": 15
    },
    {
        "id": "job-2", 
        "name": "Apple Quarterly Filings",
        "type": "dociq_extraction",
        "status": "running",
        "created_at": "2024-01-16T14:30:00Z",
        "progress": 65,
        "documents_found": 8
    }
]

@app.get("/")
def read_root():
    return {
        "message": "Document Sourcing Platform - Simple Mode",
        "status": "running",
        "mode": "development",
        "docs": "/docs"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "mode": "simple",
        "database": "mock"
    }

@app.get("/api/crawlmaster/jobs")
def get_jobs():
    return {
        "jobs": mock_jobs,
        "total": len(mock_jobs)
    }

@app.post("/api/crawlmaster/jobs")
def create_job(job_data: dict):
    new_job = {
        "id": f"job-{len(mock_jobs) + 1}",
        "name": job_data.get("name", "New Job"),
        "type": job_data.get("type", "crawl_job"),
        "status": "pending",
        "created_at": datetime.now().isoformat(),
        "progress": 0,
        "documents_found": 0
    }
    mock_jobs.append(new_job)
    return new_job

@app.get("/api/crawlmaster/jobs/{job_id}")
def get_job(job_id: str):
    job = next((j for j in mock_jobs if j["id"] == job_id), None)
    if job:
        return job
    return {"error": "Job not found"}

@app.get("/api/analytics/health")
def analytics_health():
    return {
        "status": "healthy",
        "jobs_total": len(mock_jobs),
        "jobs_running": len([j for j in mock_jobs if j["status"] == "running"]),
        "jobs_completed": len([j for j in mock_jobs if j["status"] == "completed"])
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Simple Backend...")
    print("📍 API will be available at: http://localhost:8000")
    print("📖 API docs at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)