"""Job details page - view job information, history, and manage execution"""

import streamlit as st
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from ..components.base import Card, StatusBadge, PriorityBadge, MetricCard, JsonViewer
from ..components.job_components import JobCard, JobForm
# Import with fallback for missing modules
try:
    from app.models.pydantic.crawl_models import CrawlJobConfig, JobStatus
    from app.agents.orchestrator import CrawlingOrchestrator
except ImportError:
    # Fallback classes for demo purposes
    class CrawlJobConfig:
        pass
    class JobStatus:
        pass
    class CrawlingOrchestrator:
        def __init__(self):
            pass

class JobDetailsPage:
    """Job details and management page"""
    
    def __init__(self):
        self.orchestrator = CrawlingOrchestrator()
    
    def render(self, job_id: str):
        """Render the job details page"""
        # Load job data
        job_data = self._load_job_data(job_id)
        if not job_data:
            st.error(f"Job {job_id} not found!")
            return
        
        # Page header
        col1, col2 = st.columns([4, 1])
        
        with col1:
            st.title(f"📋 {job_data['job_name']}")
            st.markdown(f"**Job ID:** `{job_id}`")
        
        with col2:
            if st.button("← Back to Dashboard", key="job_details_back"):
                st.session_state.page = "dashboard"
                st.rerun()
        
        # Job status and quick actions
        self._render_job_header(job_data)
        
        st.markdown("---")
        
        # Tab navigation
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Overview", 
            "🔄 Execution History", 
            "⚙️ Configuration", 
            "📈 Analytics", 
            "🔧 Management"
        ])
        
        with tab1:
            self._render_overview_tab(job_data)
        
        with tab2:
            self._render_execution_history_tab(job_data)
        
        with tab3:
            self._render_configuration_tab(job_data)
        
        with tab4:
            self._render_analytics_tab(job_data)
        
        with tab5:
            self._render_management_tab(job_data, job_id)
    
    def _load_job_data(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Load job data from database"""
        # TODO: Replace with actual database query
        mock_jobs = {
            "job_001": {
                "job_id": "job_001",
                "job_name": "SEC Financial Reports",
                "description": "Daily crawl of SEC EDGAR database for new financial reports",
                "job_type": "deep_crawl",
                "status": "running",
                "priority": "high",
                "created_at": "2024-01-15 09:30:00",
                "updated_at": "2024-01-21 08:45:00",
                "urls": ["https://www.sec.gov/edgar/", "https://www.sec.gov/Archives/"],
                "schedule": {
                    "enabled": True,
                    "frequency": "daily",
                    "start_time": "09:00",
                    "timezone": "America/New_York",
                    "max_retries": 3,
                    "retry_delay_minutes": 30
                },
                "metadata": {
                    "total_runs": 45,
                    "successful_runs": 42,
                    "failed_runs": 3,
                    "last_run_at": "2024-01-21 09:00:00",
                    "last_run_status": "running",
                    "last_run_duration_seconds": 1245.5,
                    "total_urls_crawled": 15420,
                    "total_files_downloaded": 8920,
                    "total_size_mb": 2450.8,
                    "average_duration_seconds": 1180.2,
                    "success_rate": 93.3
                },
                "current_execution": {
                    "execution_id": "exec_001_045",
                    "started_at": "2024-01-21 09:00:00",
                    "status": "running",
                    "progress": {
                        "urls_discovered": 1250,
                        "urls_processed": 890,
                        "urls_remaining": 360,
                        "files_downloaded": 445,
                        "errors": 12,
                        "current_url": "https://www.sec.gov/Archives/edgar/data/320193/000032019324000007/aapl-20231230.htm"
                    }
                }
            }
        }
        
        return mock_jobs.get(job_id)
    
    def _render_job_header(self, job_data: Dict[str, Any]):
        """Render job status and quick actions"""
        col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 1, 1])
        
        with col1:
            StatusBadge(job_data['status']).render()
            st.caption(f"Priority: {job_data['priority'].title()}")
        
        with col2:
            if st.button("▶️ Run Now", type="primary", disabled=job_data['status'] == 'running', key="job_details_run"):
                self._run_job(job_data['job_id'])
        
        with col3:
            if st.button("⏸️ Pause", disabled=job_data['status'] != 'running', key="job_details_pause"):
                self._pause_job(job_data['job_id'])
        
        with col4:
            if st.button("🛑 Stop", disabled=job_data['status'] not in ['running', 'scheduled'], key="job_details_stop"):
                self._stop_job(job_data['job_id'])
        
        with col5:
            if st.button("✏️ Edit", key="job_details_edit"):
                st.session_state.edit_job_id = job_data['job_id']
                st.session_state.page = "edit_job"
                st.rerun()
    
    def _render_overview_tab(self, job_data: Dict[str, Any]):
        """Render overview tab"""
        # Key metrics
        metadata = job_data.get('metadata', {})
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("Total Runs", metadata.get('total_runs', 0))
        
        with col2:
            success_rate = metadata.get('success_rate', 0)
            st.metric("Success Rate", f"{success_rate:.1f}%")
        
        with col3:
            avg_duration = metadata.get('average_duration_seconds', 0)
            duration_str = f"{avg_duration/60:.1f}m" if avg_duration > 60 else f"{avg_duration:.1f}s"
            st.metric("Avg Duration", duration_str)
        
        with col4:
            st.metric("URLs Crawled", f"{metadata.get('total_urls_crawled', 0):,}")
        
        with col5:
            total_size = metadata.get('total_size_mb', 0)
            size_str = f"{total_size/1024:.1f}GB" if total_size > 1024 else f"{total_size:.1f}MB"
            st.metric("Total Size", size_str)
        
        st.markdown("---")
        
        # Current execution status (if running)
        if job_data['status'] == 'running':
            self._render_current_execution_status(job_data)
        
        # Job description and details
        col1, col2 = st.columns([2, 1])
        
        with col1:
            Card("📝 Job Description").render(lambda: st.write(job_data.get('description', 'No description provided')))
            
            # URLs
            Card("🔗 Target URLs").render(lambda: self._render_urls_list(job_data.get('urls', [])))
        
        with col2:
            # Schedule information
            schedule = job_data.get('schedule', {})
            if schedule.get('enabled'):
                Card("⏰ Schedule").render(lambda: self._render_schedule_info(schedule))
            
            # Recent activity
            Card("📊 Recent Activity").render(lambda: self._render_recent_activity(job_data))
    
    def _render_current_execution_status(self, job_data: Dict[str, Any]):
        """Render current execution status"""
        current_exec = job_data.get('current_execution', {})
        if not current_exec:
            return
        
        st.subheader("🔄 Current Execution")
        
        progress = current_exec.get('progress', {})
        
        # Progress metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("URLs Discovered", progress.get('urls_discovered', 0))
        
        with col2:
            st.metric("URLs Processed", progress.get('urls_processed', 0))
        
        with col3:
            st.metric("Files Downloaded", progress.get('files_downloaded', 0))
        
        with col4:
            st.metric("Errors", progress.get('errors', 0))
        
        # Progress bar
        total_urls = progress.get('urls_discovered', 0)
        processed_urls = progress.get('urls_processed', 0)
        
        if total_urls > 0:
            progress_pct = (processed_urls / total_urls) * 100
            st.progress(progress_pct / 100)
            st.caption(f"Progress: {processed_urls}/{total_urls} URLs ({progress_pct:.1f}%)")
        
        # Current URL being processed
        current_url = progress.get('current_url')
        if current_url:
            st.info(f"Currently processing: {current_url}")
        
        # Execution time
        started_at = current_exec.get('started_at')
        if started_at:
            start_time = datetime.fromisoformat(started_at)
            elapsed = datetime.now() - start_time
            st.caption(f"Running for: {str(elapsed).split('.')[0]}")
    
    def _render_urls_list(self, urls: List[str]):
        """Render list of target URLs"""
        for i, url in enumerate(urls):
            st.write(f"{i+1}. {url}")
    
    def _render_schedule_info(self, schedule: Dict[str, Any]):
        """Render schedule information"""
        st.write(f"**Frequency:** {schedule.get('frequency', 'Unknown').title()}")
        st.write(f"**Start Time:** {schedule.get('start_time', 'Unknown')}")
        st.write(f"**Timezone:** {schedule.get('timezone', 'Unknown')}")
        st.write(f"**Max Retries:** {schedule.get('max_retries', 0)}")
    
    def _render_recent_activity(self, job_data: Dict[str, Any]):
        """Render recent activity summary"""
        metadata = job_data.get('metadata', {})
        
        last_run = metadata.get('last_run_at')
        if last_run:
            st.write(f"**Last Run:** {last_run}")
            st.write(f"**Status:** {metadata.get('last_run_status', 'Unknown').title()}")
            
            duration = metadata.get('last_run_duration_seconds', 0)
            if duration:
                duration_str = f"{duration/60:.1f}m" if duration > 60 else f"{duration:.1f}s"
                st.write(f"**Duration:** {duration_str}")
        else:
            st.write("No execution history available")
    
    def _render_execution_history_tab(self, job_data: Dict[str, Any]):
        """Render execution history tab"""
        st.subheader("🔄 Execution History")
        
        # Get execution history
        executions = self._get_execution_history(job_data['job_id'])
        
        if not executions:
            st.info("No execution history available")
            return
        
        # Execution summary
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Executions", len(executions))
        
        with col2:
            successful = len([e for e in executions if e['status'] == 'completed'])
            st.metric("Successful", successful)
        
        with col3:
            failed = len([e for e in executions if e['status'] == 'failed'])
            st.metric("Failed", failed)
        
        with col4:
            if executions:
                avg_duration = sum(e.get('duration_seconds', 0) for e in executions) / len(executions)
                duration_str = f"{avg_duration/60:.1f}m" if avg_duration > 60 else f"{avg_duration:.1f}s"
                st.metric("Avg Duration", duration_str)
        
        st.markdown("---")
        
        # Execution table
        for i, execution in enumerate(executions[:20]):  # Show last 20 executions
            with st.expander(f"Execution #{execution['execution_id']} - {execution['started_at']}", expanded=i==0):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Status:** {execution['status'].title()}")
                    st.write(f"**Started:** {execution['started_at']}")
                    if execution.get('completed_at'):
                        st.write(f"**Completed:** {execution['completed_at']}")
                    
                    duration = execution.get('duration_seconds', 0)
                    if duration:
                        duration_str = f"{duration/60:.1f}m" if duration > 60 else f"{duration:.1f}s"
                        st.write(f"**Duration:** {duration_str}")
                
                with col2:
                    st.write(f"**URLs Processed:** {execution.get('urls_processed', 0)}")
                    st.write(f"**Files Downloaded:** {execution.get('files_downloaded', 0)}")
                    st.write(f"**Errors:** {execution.get('error_count', 0)}")
                    
                    if execution.get('total_size_mb'):
                        size = execution['total_size_mb']
                        size_str = f"{size/1024:.1f}GB" if size > 1024 else f"{size:.1f}MB"
                        st.write(f"**Total Size:** {size_str}")
                
                # Error details
                if execution.get('error_message'):
                    st.error(f"Error: {execution['error_message']}")
                
                # Results summary
                if execution.get('results_summary'):
                    with st.expander("Results Summary"):
                        st.json(execution['results_summary'])
    
    def _render_configuration_tab(self, job_data: Dict[str, Any]):
        """Render configuration tab"""
        st.subheader("⚙️ Job Configuration")
        
        # Configuration sections
        col1, col2 = st.columns(2)
        
        with col1:
            # Basic configuration
            Card("📝 Basic Information").render(lambda: self._render_basic_config(job_data))
            
            # Schedule configuration
            schedule = job_data.get('schedule', {})
            if schedule.get('enabled'):
                Card("⏰ Schedule Configuration").render(lambda: st.json(schedule))
        
        with col2:
            # Crawl configuration
            crawl_config = job_data.get('crawl_config', {})
            if crawl_config:
                Card("🔍 Crawl Configuration").render(lambda: st.json(crawl_config))
            
            # Filter configuration
            filter_config = job_data.get('filter_chain', {})
            if filter_config and filter_config.get('enabled'):
                Card("🔗 Filter Configuration").render(lambda: st.json(filter_config))
        
        # Full configuration view
        with st.expander("📋 Full Configuration (JSON)", expanded=False):
            st.json(job_data)
    
    def _render_basic_config(self, job_data: Dict[str, Any]):
        """Render basic configuration info"""
        st.write(f"**Job Type:** {job_data.get('job_type', 'Unknown').replace('_', ' ').title()}")
        st.write(f"**Priority:** {job_data.get('priority', 'Unknown').title()}")
        st.write(f"**Created:** {job_data.get('created_at', 'Unknown')}")
        st.write(f"**Updated:** {job_data.get('updated_at', 'Unknown')}")
        st.write(f"**Timeout:** {job_data.get('timeout_minutes', 60)} minutes")
    
    def _render_analytics_tab(self, job_data: Dict[str, Any]):
        """Render analytics tab"""
        st.subheader("📈 Job Analytics")
        
        # Get execution history for analytics
        executions = self._get_execution_history(job_data['job_id'])
        
        if not executions:
            st.info("No execution data available for analytics")
            return
        
        # Create DataFrame for analysis
        df = pd.DataFrame(executions)
        df['started_at'] = pd.to_datetime(df['started_at'])
        df['date'] = df['started_at'].dt.date
        
        # Performance over time
        col1, col2 = st.columns(2)
        
        with col1:
            # Success rate over time
            daily_stats = df.groupby('date').agg({
                'status': lambda x: (x == 'completed').sum() / len(x) * 100,
                'execution_id': 'count'
            }).reset_index()
            daily_stats.columns = ['date', 'success_rate', 'total_runs']
            
            fig = px.line(daily_stats, x='date', y='success_rate', 
                         title='Success Rate Over Time',
                         labels={'success_rate': 'Success Rate (%)', 'date': 'Date'})
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Duration trends
            completed_df = df[df['status'] == 'completed'].copy()
            if not completed_df.empty:
                fig = px.scatter(completed_df, x='started_at', y='duration_seconds',
                               title='Execution Duration Trends',
                               labels={'duration_seconds': 'Duration (seconds)', 'started_at': 'Date'})
                st.plotly_chart(fig, use_container_width=True)
        
        # Status distribution
        col1, col2 = st.columns(2)
        
        with col1:
            status_counts = df['status'].value_counts()
            fig = px.pie(values=status_counts.values, names=status_counts.index,
                        title='Execution Status Distribution')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # URLs processed over time
            if 'urls_processed' in df.columns:
                daily_urls = df.groupby('date')['urls_processed'].sum().reset_index()
                fig = px.bar(daily_urls, x='date', y='urls_processed',
                           title='URLs Processed Per Day',
                           labels={'urls_processed': 'URLs Processed', 'date': 'Date'})
                st.plotly_chart(fig, use_container_width=True)
    
    def _render_management_tab(self, job_data: Dict[str, Any], job_id: str):
        """Render management tab"""
        st.subheader("🔧 Job Management")
        
        # Job actions
        col1, col2 = st.columns(2)
        
        with col1:
            Card("🎮 Job Actions").render(lambda: self._render_job_actions(job_data))
        
        with col2:
            Card("📊 Job Statistics").render(lambda: self._render_job_statistics(job_data))
        
        st.markdown("---")
        
        # Danger zone
        with st.expander("⚠️ Danger Zone", expanded=False):
            st.warning("These actions cannot be undone!")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("🗑️ Delete Job", type="secondary", key="job_details_delete"):
                    self._confirm_delete_job(job_id)
            
            with col2:
                if st.button("🔄 Reset Job History", type="secondary", key="job_details_reset_history"):
                    self._confirm_reset_history(job_id)
    
    def _render_job_actions(self, job_data: Dict[str, Any]):
        """Render job action buttons"""
        status = job_data['status']
        
        if st.button("▶️ Run Job Now", disabled=status == 'running', key="job_actions_run"):
            self._run_job(job_data['job_id'])
        
        if st.button("📋 Clone Job", key="job_actions_clone"):
            self._clone_job(job_data)
        
        if st.button("📤 Export Configuration", key="job_actions_export"):
            self._export_job_config(job_data)
        
        if st.button("📥 Import Configuration", key="job_actions_import"):
            self._import_job_config(job_data['job_id'])
    
    def _render_job_statistics(self, job_data: Dict[str, Any]):
        """Render job statistics"""
        metadata = job_data.get('metadata', {})
        
        st.write(f"**Total Runs:** {metadata.get('total_runs', 0)}")
        st.write(f"**Success Rate:** {metadata.get('success_rate', 0):.1f}%")
        st.write(f"**Total URLs:** {metadata.get('total_urls_crawled', 0):,}")
        st.write(f"**Total Files:** {metadata.get('total_files_downloaded', 0):,}")
        
        total_size = metadata.get('total_size_mb', 0)
        if total_size > 1024:
            st.write(f"**Total Size:** {total_size/1024:.1f} GB")
        else:
            st.write(f"**Total Size:** {total_size:.1f} MB")
    
    def _get_execution_history(self, job_id: str) -> List[Dict[str, Any]]:
        """Get execution history for job"""
        # TODO: Replace with actual database query
        return [
            {
                "execution_id": f"exec_{job_id}_{i:03d}",
                "started_at": (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d %H:%M:%S"),
                "completed_at": (datetime.now() - timedelta(days=i) + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S"),
                "status": "completed" if i % 10 != 0 else "failed",
                "duration_seconds": 3600 + (i * 100),
                "urls_processed": 1000 + (i * 50),
                "files_downloaded": 500 + (i * 25),
                "error_count": 0 if i % 10 != 0 else 5,
                "total_size_mb": 100 + (i * 10),
                "error_message": "Connection timeout" if i % 10 == 0 else None
            }
            for i in range(45)  # 45 executions
        ]
    
    def _run_job(self, job_id: str):
        """Run job immediately"""
        try:
            # TODO: Implement actual job execution
            st.success(f"Job {job_id} started successfully!")
        except Exception as e:
            st.error(f"Failed to start job: {str(e)}")
    
    def _pause_job(self, job_id: str):
        """Pause running job"""
        try:
            # TODO: Implement job pausing
            st.success(f"Job {job_id} paused successfully!")
        except Exception as e:
            st.error(f"Failed to pause job: {str(e)}")
    
    def _stop_job(self, job_id: str):
        """Stop running job"""
        try:
            # TODO: Implement job stopping
            st.success(f"Job {job_id} stopped successfully!")
        except Exception as e:
            st.error(f"Failed to stop job: {str(e)}")
    
    def _clone_job(self, job_data: Dict[str, Any]):
        """Clone job configuration"""
        try:
            # TODO: Implement job cloning
            st.success(f"Job '{job_data['job_name']}' cloned successfully!")
        except Exception as e:
            st.error(f"Failed to clone job: {str(e)}")
    
    def _export_job_config(self, job_data: Dict[str, Any]):
        """Export job configuration"""
        config_json = json.dumps(job_data, indent=2)
        st.download_button(
            label="📥 Download Configuration",
            data=config_json,
            file_name=f"{job_data['job_name']}_config.json",
            mime="application/json"
        )
    
    def _import_job_config(self, job_id: str):
        """Import job configuration"""
        uploaded_file = st.file_uploader("Choose configuration file", type=['json'])
        if uploaded_file:
            try:
                config = json.load(uploaded_file)
                # TODO: Implement configuration import
                st.success("Configuration imported successfully!")
            except Exception as e:
                st.error(f"Failed to import configuration: {str(e)}")
    
    def _confirm_delete_job(self, job_id: str):
        """Confirm job deletion"""
        if st.session_state.get(f"confirm_delete_{job_id}"):
            try:
                # TODO: Implement job deletion
                st.success(f"Job {job_id} deleted successfully!")
                st.session_state.page = "dashboard"
                st.rerun()
            except Exception as e:
                st.error(f"Failed to delete job: {str(e)}")
        else:
            st.error("Are you sure you want to delete this job? This action cannot be undone!")
            if st.button("Yes, Delete Job", key=f"delete_confirm_{job_id}"):
                st.session_state[f"confirm_delete_{job_id}"] = True
                st.rerun()
    
    def _confirm_reset_history(self, job_id: str):
        """Confirm history reset"""
        if st.session_state.get(f"confirm_reset_{job_id}"):
            try:
                # TODO: Implement history reset
                st.success(f"Job history for {job_id} reset successfully!")
            except Exception as e:
                st.error(f"Failed to reset history: {str(e)}")
        else:
            st.error("Are you sure you want to reset the execution history? This action cannot be undone!")
            if st.button("Yes, Reset History", key=f"reset_confirm_{job_id}"):
                st.session_state[f"confirm_reset_{job_id}"] = True
                st.rerun()