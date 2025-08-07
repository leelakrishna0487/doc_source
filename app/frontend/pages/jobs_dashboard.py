"""Jobs dashboard page - main landing page with job listings"""

import streamlit as st
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

from ..components.base import Card, StatusBadge, PriorityBadge, MetricCard, AlertMessage
from ..components.job_components import JobCard, JobFilters, JobStats, JobForm
# Import with fallback for missing modules
try:
    from app.models.pydantic.crawl_models import CrawlJobConfig, JobStatus, JobPriority
    from app.agents.orchestrator import CrawlingOrchestrator
except ImportError:
    # Fallback classes for demo purposes
    class CrawlJobConfig:
        pass
    class JobStatus:
        pass
    class JobPriority:
        pass
    class CrawlingOrchestrator:
        def __init__(self):
            pass

class JobsDashboard:
    """Main jobs dashboard page"""
    
    def __init__(self):
        self.orchestrator = CrawlingOrchestrator()
    
    def render(self):
        """Render the jobs dashboard page"""
        # Page header
        st.title("🔍 AI Document Sourcing System")
        st.markdown("Manage and monitor your crawling jobs")
        
        # Quick actions bar
        self._render_quick_actions()
        
        # Job statistics
        jobs = self._get_jobs()
        JobStats(jobs, key="dashboard_stats").render()
        
        st.markdown("---")
        
        # Job filters
        filters = JobFilters(key="dashboard_filters").render()
        
        # Filter jobs based on criteria
        filtered_jobs = self._filter_jobs(jobs, filters)
        
        # Job listing
        self._render_job_listing(filtered_jobs)
    
    def _render_quick_actions(self):
        """Render quick action buttons"""
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            if st.button("➕ New Job", type="primary", use_container_width=True, key="dashboard_new_job"):
                st.session_state.page = "create_job"
                st.rerun()
        
        with col2:
            if st.button("📊 Analytics", use_container_width=True, key="dashboard_analytics"):
                st.session_state.page = "analytics"
                st.rerun()
        
        with col3:
            if st.button("⚙️ Settings", use_container_width=True, key="dashboard_settings"):
                st.session_state.page = "settings"
                st.rerun()
        
        with col4:
            if st.button("📋 Templates", use_container_width=True, key="dashboard_templates"):
                st.session_state.page = "templates"
                st.rerun()
        
        with col5:
            if st.button("🔄 Refresh", use_container_width=True, key="dashboard_refresh"):
                st.cache_data.clear()
                st.rerun()
    
    def _get_jobs(self) -> List[Dict[str, Any]]:
        """Get list of jobs (mock data for now)"""
        # TODO: Replace with actual database query
        return [
            {
                "job_id": "job_001",
                "job_name": "SEC Financial Reports",
                "description": "Daily crawl of SEC EDGAR database for new financial reports",
                "job_type": "deep_crawl",
                "status": "running",
                "priority": "high",
                "created_at": "2024-01-15 09:30:00",
                "urls": ["https://www.sec.gov/edgar/", "https://www.sec.gov/Archives/"],
                "schedule": {
                    "enabled": True,
                    "frequency": "daily",
                    "start_time": "09:00",
                    "timezone": "America/New_York"
                },
                "metadata": {
                    "total_runs": 45,
                    "successful_runs": 42,
                    "last_run_at": "2024-01-21 09:00:00",
                    "last_run_status": "completed",
                    "last_run_duration_seconds": 1245.5,
                    "total_urls_crawled": 15420,
                    "average_duration_seconds": 1180.2
                }
            },
            {
                "job_id": "job_002",
                "job_name": "Company Annual Reports",
                "description": "Quarterly collection of Fortune 500 annual reports",
                "job_type": "pdf_extraction",
                "status": "scheduled",
                "priority": "normal",
                "created_at": "2024-01-10 14:20:00",
                "urls": ["https://investor.apple.com/", "https://investor.microsoft.com/"],
                "schedule": {
                    "enabled": True,
                    "frequency": "quarterly",
                    "start_time": "02:00",
                    "timezone": "UTC"
                },
                "metadata": {
                    "total_runs": 12,
                    "successful_runs": 11,
                    "last_run_at": "2024-01-01 02:00:00",
                    "last_run_status": "completed",
                    "last_run_duration_seconds": 3600.0,
                    "total_urls_crawled": 2400,
                    "average_duration_seconds": 3200.5
                }
            },
            {
                "job_id": "job_003",
                "job_name": "News Articles Scraper",
                "description": "Real-time scraping of financial news articles",
                "job_type": "single_page",
                "status": "failed",
                "priority": "urgent",
                "created_at": "2024-01-20 16:45:00",
                "urls": ["https://www.reuters.com/business/", "https://www.bloomberg.com/"],
                "schedule": {
                    "enabled": True,
                    "frequency": "hourly",
                    "start_time": "00:00",
                    "timezone": "UTC"
                },
                "metadata": {
                    "total_runs": 168,
                    "successful_runs": 155,
                    "last_run_at": "2024-01-21 15:00:00",
                    "last_run_status": "failed",
                    "last_run_duration_seconds": 45.2,
                    "total_urls_crawled": 8920,
                    "average_duration_seconds": 62.8
                }
            },
            {
                "job_id": "job_004",
                "job_name": "Regulatory Filings Monitor",
                "description": "Monitor regulatory filings for compliance updates",
                "job_type": "deep_crawl",
                "status": "pending",
                "priority": "low",
                "created_at": "2024-01-18 11:15:00",
                "urls": ["https://www.finra.org/", "https://www.cftc.gov/"],
                "schedule": {
                    "enabled": False
                },
                "metadata": {
                    "total_runs": 0,
                    "successful_runs": 0
                }
            }
        ]
    
    def _filter_jobs(self, jobs: List[Dict[str, Any]], filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Filter jobs based on search criteria"""
        filtered = jobs.copy()
        
        # Search filter
        if filters.get('search'):
            search_term = filters['search'].lower()
            filtered = [
                job for job in filtered
                if search_term in job.get('job_name', '').lower() or
                   search_term in job.get('description', '').lower()
            ]
        
        # Status filter
        if filters.get('status') and filters['status'] != 'all':
            filtered = [job for job in filtered if job.get('status') == filters['status']]
        
        # Job type filter
        if filters.get('job_type') and filters['job_type'] != 'all':
            filtered = [job for job in filtered if job.get('job_type') == filters['job_type']]
        
        # Priority filter
        if filters.get('priority') and filters['priority'] != 'all':
            filtered = [job for job in filtered if job.get('priority') == filters['priority']]
        
        return filtered
    
    def _render_job_listing(self, jobs: List[Dict[str, Any]]):
        """Render the job listing"""
        if not jobs:
            st.info("No jobs found matching your criteria.")
            return
        
        # Sort options
        col1, col2 = st.columns([3, 1])
        
        with col2:
            sort_by = st.selectbox(
                "Sort by",
                options=['created_at', 'job_name', 'status', 'priority', 'last_run'],
                format_func=lambda x: {
                    'created_at': 'Created Date',
                    'job_name': 'Job Name',
                    'status': 'Status',
                    'priority': 'Priority',
                    'last_run': 'Last Run'
                }.get(x, x),
                key="job_sort"
            )
        
        # Sort jobs
        if sort_by == 'created_at':
            jobs.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        elif sort_by == 'job_name':
            jobs.sort(key=lambda x: x.get('job_name', ''))
        elif sort_by == 'status':
            jobs.sort(key=lambda x: x.get('status', ''))
        elif sort_by == 'priority':
            priority_order = {'urgent': 0, 'high': 1, 'normal': 2, 'low': 3}
            jobs.sort(key=lambda x: priority_order.get(x.get('priority', 'normal'), 2))
        elif sort_by == 'last_run':
            jobs.sort(key=lambda x: x.get('metadata', {}).get('last_run_at', ''), reverse=True)
        
        # Render job cards
        for i, job in enumerate(jobs):
            actions = [
                {
                    'key': 'run',
                    'label': '▶️ Run Now',
                    'type': 'primary',
                    'help': 'Execute this job immediately',
                    'callback': self._run_job
                },
                {
                    'key': 'edit',
                    'label': '✏️ Edit',
                    'help': 'Edit job configuration',
                    'callback': self._edit_job
                },
                {
                    'key': 'view',
                    'label': '👁️ View',
                    'help': 'View job details and history',
                    'callback': self._view_job
                },
                {
                    'key': 'clone',
                    'label': '📋 Clone',
                    'help': 'Create a copy of this job',
                    'callback': self._clone_job
                },
                {
                    'key': 'delete',
                    'label': '🗑️ Delete',
                    'help': 'Delete this job',
                    'callback': self._delete_job
                }
            ]
            
            JobCard(job, key=f"job_card_{i}").render(actions)
    
    def _run_job(self, job: Dict[str, Any]):
        """Run a job immediately"""
        try:
            # TODO: Implement actual job execution
            st.success(f"Job '{job['job_name']}' started successfully!")
            st.balloons()
        except Exception as e:
            st.error(f"Failed to start job: {str(e)}")
    
    def _edit_job(self, job: Dict[str, Any]):
        """Edit a job configuration"""
        st.session_state.edit_job_id = job['job_id']
        st.session_state.page = "edit_job"
        st.rerun()
    
    def _view_job(self, job: Dict[str, Any]):
        """View job details"""
        st.session_state.view_job_id = job['job_id']
        st.session_state.page = "job_details"
        st.rerun()
    
    def _clone_job(self, job: Dict[str, Any]):
        """Clone a job"""
        try:
            # TODO: Implement job cloning
            st.success(f"Job '{job['job_name']}' cloned successfully!")
        except Exception as e:
            st.error(f"Failed to clone job: {str(e)}")
    
    def _delete_job(self, job: Dict[str, Any]):
        """Delete a job"""
        # Show confirmation dialog
        if st.session_state.get(f"confirm_delete_{job['job_id']}"):
            try:
                # TODO: Implement job deletion
                st.success(f"Job '{job['job_name']}' deleted successfully!")
                st.session_state[f"confirm_delete_{job['job_id']}"] = False
                st.rerun()
            except Exception as e:
                st.error(f"Failed to delete job: {str(e)}")
        else:
            st.warning(f"Are you sure you want to delete '{job['job_name']}'?")
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("Yes, Delete", key=f"delete_confirm_{job['job_id']}", type="primary"):
                    st.session_state[f"confirm_delete_{job['job_id']}"] = True
                    st.rerun()
            
            with col2:
                if st.button("Cancel", key=f"delete_cancel_{job['job_id']}"):
                    pass  # Do nothing, just close the dialog