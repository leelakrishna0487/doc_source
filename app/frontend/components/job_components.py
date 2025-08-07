"""Job-specific components for the Streamlit frontend"""

import streamlit as st
from typing import Dict, Any, List, Optional
from datetime import datetime, time, timedelta
import json

from .base import (
    BaseComponent, Card, StatusBadge, PriorityBadge, DataTable,
    TextInput, TextArea, SelectBox, MultiSelect, NumberInput, 
    CheckBox, TimeInput, DateInput, JsonViewer
)

# Import Pydantic models with fallback
try:
    from app.models.pydantic.crawl_models import (
        CrawlJobConfig, ScheduleConfig, NotificationConfig, JobMetadata,
        FilterChainConfig, URLPatternFilter, DomainFilter, ContentTypeFilter,
        ContentRelevanceFilter, SEOFilter, ExclusionConfig,
        ScheduleFrequency, JobStatus, JobPriority, FilterType, PatternType
    )
except ImportError:
    # Fallback if models are not available
    pass

class JobCard(BaseComponent):
    """Job display card component"""
    
    def __init__(self, job: Dict[str, Any], key: str = None):
        super().__init__(key)
        self.job = job
    
    def render(self, actions: List[Dict] = None):
        """Render job card with actions"""
        with st.container():
            # Card styling
            st.markdown("""
            <style>
            .job-card {
                background: white;
                padding: 1.5rem;
                border-radius: 0.5rem;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                margin-bottom: 1rem;
                border-left: 4px solid #3b82f6;
            }
            .job-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 1rem;
            }
            .job-title {
                font-size: 1.25rem;
                font-weight: 600;
                color: #1f2937;
                margin: 0;
            }
            .job-meta {
                font-size: 0.875rem;
                color: #6b7280;
                margin-bottom: 0.5rem;
            }
            .job-description {
                color: #4b5563;
                margin-bottom: 1rem;
            }
            </style>
            """, unsafe_allow_html=True)
            
            st.markdown('<div class="job-card">', unsafe_allow_html=True)
            
            # Header with title and status
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.markdown(f'<h3 class="job-title">{self.job.get("job_name", "Unnamed Job")}</h3>', 
                           unsafe_allow_html=True)
                st.markdown(f'<div class="job-meta">Created: {self.job.get("created_at", "Unknown")}</div>', 
                           unsafe_allow_html=True)
            
            with col2:
                StatusBadge(self.job.get('status', 'pending')).render()
            
            with col3:
                PriorityBadge(self.job.get('priority', 'normal')).render()
            
            # Description
            if self.job.get('description'):
                st.markdown(f'<div class="job-description">{self.job["description"]}</div>', 
                           unsafe_allow_html=True)
            
            # Job details
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("URLs", len(self.job.get('urls', [])))
            
            with col2:
                st.metric("Type", self.job.get('job_type', 'unknown').replace('_', ' ').title())
            
            with col3:
                schedule = self.job.get('schedule', {})
                if schedule.get('enabled'):
                    st.metric("Schedule", schedule.get('frequency', 'unknown').title())
                else:
                    st.metric("Schedule", "Manual")
            
            with col4:
                metadata = self.job.get('metadata', {})
                st.metric("Total Runs", metadata.get('total_runs', 0))
            
            # Actions
            if actions:
                st.markdown("---")
                action_cols = st.columns(len(actions))
                for i, action in enumerate(actions):
                    if action_cols[i].button(
                        action['label'], 
                        key=f"{self.key}_action_{action['key']}",
                        help=action.get('help', ''),
                        type=action.get('type', 'secondary')
                    ):
                        if 'callback' in action:
                            action['callback'](self.job)
            
            st.markdown('</div>', unsafe_allow_html=True)

class JobForm(BaseComponent):
    """Comprehensive job configuration form"""
    
    def __init__(self, job_data: Dict[str, Any] = None, key: str = None):
        super().__init__(key)
        self.job_data = job_data or {}
    
    def render(self) -> Dict[str, Any]:
        """Render job configuration form and return form data"""
        form_data = {}
        
        # Basic Job Information
        with st.expander("📝 Basic Information", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                form_data['job_name'] = TextInput(
                    "Job Name", 
                    f"{self.key}_job_name",
                    placeholder="Enter a descriptive job name",
                    required=True,
                    help_text="Unique identifier for this crawling job"
                ).render(st.session_state.get(f'{self.key}_job_name', self.job_data.get('job_name', '')))
                
                form_data['job_type'] = SelectBox(
                    "Job Type",
                    f"{self.key}_job_type",
                    options=['single_page', 'deep_crawl', 'pdf_extraction'],
                    help_text="Type of crawling operation to perform"
                ).render(st.session_state.get(f'{self.key}_job_type', self.job_data.get('job_type', 'deep_crawl')))
            
            with col2:
                form_data['priority'] = SelectBox(
                    "Priority",
                    f"{self.key}_priority",
                    options=['low', 'normal', 'high', 'urgent'],
                    help_text="Job execution priority"
                ).render(self.job_data.get('priority', 'normal'))
                
                form_data['timeout_minutes'] = NumberInput(
                    "Timeout (minutes)",
                    f"{self.key}_timeout",
                    min_value=1,
                    max_value=1440,
                    help_text="Maximum time allowed for job execution"
                ).render(self.job_data.get('timeout_minutes', 60))
            
            form_data['description'] = TextArea(
                "Description",
                f"{self.key}_description",
                placeholder="Detailed description of what this job does...",
                height=100,
                help_text="Optional detailed description of the job purpose"
            ).render(self.job_data.get('description', ''))
            
            form_data['urls'] = TextArea(
                "URLs (one per line)",
                f"{self.key}_urls",
                placeholder="https://example.com\nhttps://another-site.com",
                height=120,
                required=True,
                help_text="List of URLs to crawl, one per line"
            ).render(st.session_state.get(f'{self.key}_urls', '\n'.join(self.job_data.get('urls', []))))
        
        # Scheduling Configuration
        form_data['schedule'] = self._render_schedule_config()
        
        # Crawling Configuration
        form_data['crawl_config'] = self._render_crawl_config(form_data['job_type'])
        
        # Output Schema Configuration
        form_data['output_schema'] = self._render_output_schema_config()
        
        # FilterChain Configuration
        form_data['filter_chain'] = self._render_filter_chain_config()
        
        # Notification Configuration
        form_data['notifications'] = self._render_notification_config()
        
        # Advanced Settings
        form_data['advanced'] = self._render_advanced_settings()
        
        return form_data
    
    def _render_schedule_config(self) -> Dict[str, Any]:
        """Render scheduling configuration section"""
        with st.expander("⏰ Scheduling Configuration"):
            schedule_data = {}
            
            # Default to enabled for better UX - users can disable if not needed
            schedule_enabled_key = f"{self.key}_schedule_enabled"
            
            schedule_data['enabled'] = st.checkbox(
                "Enable Scheduling",
                value=st.session_state.get(schedule_enabled_key, self.job_data.get('schedule', {}).get('enabled', True)),
                key=schedule_enabled_key,
                help="Enable automatic job execution on a schedule"
            )
            
            # Always show scheduling fields for better UX
            col1, col2, col3 = st.columns(3)
            
            with col1:
                schedule_data['frequency'] = st.selectbox(
                    "Frequency",
                    options=['once', 'hourly', 'daily', 'weekly', 'monthly', 'quarterly', 'yearly'],
                    index=2,  # Default to 'daily'
                    key=f"{self.key}_frequency",
                    help="How often to run the job",
                    disabled=not schedule_data['enabled']
                )
            
            with col2:
                schedule_data['start_time'] = st.time_input(
                    "Start Time",
                    key=f"{self.key}_start_time",
                    help="Time of day to start execution",
                    disabled=not schedule_data['enabled']
                )
            
            with col3:
                schedule_data['timezone'] = st.selectbox(
                    "Timezone",
                    options=['UTC', 'America/New_York', 'America/Chicago', 'America/Denver', 'America/Los_Angeles', 'Europe/London'],
                    index=0,  # Default to 'UTC'
                    key=f"{self.key}_timezone",
                    help="Timezone for schedule execution",
                    disabled=not schedule_data['enabled']
                )
            
            # Frequency-specific options - always visible but disabled when scheduling is off
            if schedule_data['frequency'] == 'once':
                schedule_data['start_date'] = st.date_input(
                    "Start Date",
                    key=f"{self.key}_start_date",
                    help="Date to run the one-time job",
                    disabled=not schedule_data['enabled']
                )
            
            elif schedule_data['frequency'] == 'hourly':
                schedule_data['interval_minutes'] = st.number_input(
                    "Interval (minutes)",
                    min_value=1,
                    max_value=1440,
                    value=60,
                    key=f"{self.key}_interval",
                    help="Minutes between executions",
                    disabled=not schedule_data['enabled']
                )
            
            elif schedule_data['frequency'] == 'weekly':
                schedule_data['days_of_week'] = st.multiselect(
                    "Days of Week",
                    options=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
                    default=['Monday'] if schedule_data['enabled'] else [],
                    key=f"{self.key}_days_of_week",
                    help="Days of the week to run the job",
                    disabled=not schedule_data['enabled']
                )
            
            elif schedule_data['frequency'] == 'monthly':
                schedule_data['day_of_month'] = st.number_input(
                    "Day of Month",
                    min_value=1,
                    max_value=31,
                    value=1,
                    key=f"{self.key}_day_of_month",
                    help="Day of the month to run the job",
                    disabled=not schedule_data['enabled']
                )
            
            elif schedule_data['frequency'] == 'yearly':
                schedule_data['months'] = st.multiselect(
                    "Months",
                    options=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                            'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
                    default=['Jan'] if schedule_data['enabled'] else [],
                    key=f"{self.key}_months",
                    help="Months to run the job",
                    disabled=not schedule_data['enabled']
                )
            
            # Retry configuration - always visible
            col1, col2 = st.columns(2)
            with col1:
                schedule_data['max_retries'] = st.number_input(
                    "Max Retries",
                    min_value=0,
                    max_value=10,
                    value=3,
                    key=f"{self.key}_max_retries",
                    help="Maximum retry attempts for failed jobs",
                    disabled=not schedule_data['enabled']
                )
            
            with col2:
                schedule_data['retry_delay_minutes'] = st.number_input(
                    "Retry Delay (minutes)",
                    min_value=1,
                    max_value=1440,
                    value=30,
                    key=f"{self.key}_retry_delay",
                    help="Delay between retry attempts",
                    disabled=not schedule_data['enabled']
                )
            
            return schedule_data
    
    def _render_crawl_config(self, job_type: str) -> Dict[str, Any]:
        """Render crawling configuration based on job type"""
        with st.expander("🔍 Crawling Configuration"):
            config_data = {}
            
            if job_type == 'deep_crawl':
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    config_data['max_depth'] = NumberInput(
                        "Max Depth",
                        f"{self.key}_max_depth",
                        min_value=1,
                        max_value=10,
                        help_text="Maximum crawling depth"
                    ).render(st.session_state.get(f'{self.key}_max_depth', 2))
                    
                    config_data['max_urls'] = NumberInput(
                        "Max URLs",
                        f"{self.key}_max_urls",
                        min_value=1,
                        max_value=10000,
                        help_text="Maximum number of URLs to crawl"
                    ).render(st.session_state.get(f'{self.key}_max_urls', 1000))
                
                with col2:
                    config_data['strategy'] = SelectBox(
                        "Crawling Strategy",
                        f"{self.key}_strategy",
                        options=['breadth_first', 'depth_first', 'best_first', 'adaptive'],
                        help_text="Strategy for URL discovery and crawling"
                    ).render(st.session_state.get(f'{self.key}_strategy', 'best_first'))
                    
                    config_data['request_timeout'] = NumberInput(
                        "Request Timeout (seconds)",
                        f"{self.key}_request_timeout",
                        min_value=5,
                        max_value=300,
                        help_text="Timeout for individual requests"
                    ).render(30)
                
                with col3:
                    config_data['max_concurrent_requests'] = NumberInput(
                        "Max Concurrent Requests",
                        f"{self.key}_concurrent",
                        min_value=1,
                        max_value=20,
                        help_text="Maximum concurrent requests"
                    ).render(5)
                    
                    config_data['delay_between_requests'] = NumberInput(
                        "Delay Between Requests (seconds)",
                        f"{self.key}_delay",
                        min_value=0.1,
                        max_value=10.0,
                        step=0.1,
                        help_text="Delay between requests"
                    ).render(1.0)
                
                # Deep crawl specific options
                st.subheader("Deep Crawl Options")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    config_data['include_external_domains'] = CheckBox(
                        "Include External Domains",
                        f"{self.key}_external_domains",
                        help_text="Allow crawling external domains"
                    ).render(False)
                
                with col2:
                    config_data['follow_redirects'] = CheckBox(
                        "Follow Redirects",
                        f"{self.key}_follow_redirects",
                        help_text="Follow HTTP redirects"
                    ).render(True)
                
                with col3:
                    config_data['respect_robots_txt'] = CheckBox(
                        "Respect robots.txt",
                        f"{self.key}_robots_txt",
                        help_text="Respect robots.txt files"
                    ).render(True)
            
            elif job_type == 'single_page':
                col1, col2 = st.columns(2)
                
                with col1:
                    config_data['timeout_seconds'] = NumberInput(
                        "Timeout (seconds)",
                        f"{self.key}_single_timeout",
                        min_value=30,
                        max_value=1800,
                        help_text="Request timeout for single page"
                    ).render(300)
                
                with col2:
                    config_data['follow_redirects'] = CheckBox(
                        "Follow Redirects",
                        f"{self.key}_single_redirects",
                        help_text="Follow HTTP redirects"
                    ).render(True)
            
            elif job_type == 'pdf_extraction':
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    config_data['extract_text'] = CheckBox(
                        "Extract Text",
                        f"{self.key}_pdf_text",
                        help_text="Extract text content from PDF"
                    ).render(True)
                    
                    config_data['extract_metadata'] = CheckBox(
                        "Extract Metadata",
                        f"{self.key}_pdf_metadata",
                        help_text="Extract PDF metadata"
                    ).render(True)
                
                with col2:
                    config_data['extract_tables'] = CheckBox(
                        "Extract Tables",
                        f"{self.key}_pdf_tables",
                        help_text="Extract table data from PDF"
                    ).render(False)
                    
                    config_data['extract_images'] = CheckBox(
                        "Extract Images",
                        f"{self.key}_pdf_images",
                        help_text="Extract image information from PDF"
                    ).render(False)
                
                with col3:
                    config_data['ocr_enabled'] = CheckBox(
                        "Enable OCR",
                        f"{self.key}_pdf_ocr",
                        help_text="Enable OCR for scanned PDFs"
                    ).render(False)
            
            return config_data
    
    def _render_filter_chain_config(self) -> Dict[str, Any]:
        """Render FilterChain configuration section"""
        with st.expander("🔗 FilterChain Configuration"):
            filter_data = {}
            
            # Use session state key for immediate updates
            filter_enabled_key = f"{self.key}_filter_enabled"
            
            filter_data['enabled'] = st.checkbox(
                "Enable FilterChain",
                value=st.session_state.get(filter_enabled_key, True),
                key=filter_enabled_key,
                help="Enable advanced content filtering"
            )
            
            if filter_data['enabled']:
                # URL Pattern Filter
                st.subheader("URL Pattern Filter")
                url_pattern_enabled_key = f"{self.key}_url_pattern_enabled"
                
                filter_data['url_pattern_enabled'] = st.checkbox(
                    "Enable URL Pattern Filtering",
                    value=st.session_state.get(url_pattern_enabled_key, True),
                    key=url_pattern_enabled_key,
                    help="Enable URL pattern filtering"
                )
                
                if filter_data['url_pattern_enabled']:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        filter_data['url_include_patterns'] = TextArea(
                            "Include Patterns (one per line)",
                            f"{self.key}_url_include",
                            placeholder="*.html\n*financial*\n*annual*",
                            height=100,
                            help_text="URL patterns to include (wildcard or regex)"
                        ).render(st.session_state.get(f'{self.key}_url_include', ''))
                    
                    with col2:
                        filter_data['url_exclude_patterns'] = TextArea(
                            "Exclude Patterns (one per line)",
                            f"{self.key}_url_exclude",
                            placeholder="*.css\n*.js\n*admin*",
                            height=100,
                            help_text="URL patterns to exclude (wildcard or regex)"
                        ).render(st.session_state.get(f'{self.key}_url_exclude', ''))
                    
                    filter_data['pattern_type'] = SelectBox(
                        "Pattern Type",
                        f"{self.key}_pattern_type",
                        options=['wildcard', 'regex', 'exact'],
                        help_text="Type of pattern matching to use"
                    ).render('wildcard')
                
                # Content Type Filter
                st.subheader("Content Type Filter")
                content_type_enabled_key = f"{self.key}_content_type_enabled"
                
                filter_data['content_type_enabled'] = st.checkbox(
                    "Enable Content Type Filtering",
                    value=st.session_state.get(content_type_enabled_key, True),
                    key=content_type_enabled_key,
                    help="Enable content type filtering"
                )
                
                if filter_data['content_type_enabled']:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        filter_data['allowed_content_types'] = MultiSelect(
                            "Allowed Content Types",
                            f"{self.key}_allowed_types",
                            options=[
                                'text/html', 'text/plain', 'application/pdf',
                                'application/json', 'application/xml',
                                'application/msword',
                                'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                            ],
                            help_text="MIME types to allow"
                        ).render(st.session_state.get(f'{self.key}_allowed_types', ['text/html', 'application/pdf']))
                    
                    with col2:
                        filter_data['max_file_size_mb'] = NumberInput(
                            "Max File Size (MB)",
                            f"{self.key}_max_file_size",
                            min_value=0.1,
                            max_value=500.0,
                            step=0.1,
                            help_text="Maximum file size to process"
                        ).render(50.0)
                
                # Content Relevance Filter
                st.subheader("Content Relevance Filter")
                relevance_enabled_key = f"{self.key}_relevance_enabled"
                
                filter_data['relevance_enabled'] = st.checkbox(
                    "Enable Content Relevance Filtering",
                    value=st.session_state.get(relevance_enabled_key, False),
                    key=relevance_enabled_key,
                    help="Enable content relevance filtering"
                )
                
                if filter_data['relevance_enabled']:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        filter_data['keywords'] = TextArea(
                            "Keywords (one per line)",
                            f"{self.key}_keywords",
                            placeholder="financial\nannual\nquarterly\nearnings",
                            height=100,
                            help_text="Keywords for content filtering"
                        ).render(st.session_state.get(f'{self.key}_keywords', ''))
                        
                        filter_data['min_similarity_score'] = NumberInput(
                            "Min Similarity Score",
                            f"{self.key}_similarity",
                            min_value=0.0,
                            max_value=1.0,
                            step=0.1,
                            help_text="Minimum similarity score (0.0-1.0)"
                        ).render(0.3)
                    
                    with col2:
                        filter_data['priority_keywords'] = TextArea(
                            "Priority Keywords (one per line)",
                            f"{self.key}_priority_keywords",
                            placeholder="annual report\n10-K\n10-Q",
                            height=100,
                            help_text="High priority keywords"
                        ).render(st.session_state.get(f'{self.key}_priority_keywords', ''))
                        
                        filter_data['use_semantic_search'] = CheckBox(
                            "Use Semantic Search",
                            f"{self.key}_semantic",
                            help_text="Enable semantic similarity matching"
                        ).render(True)
            
            return filter_data
    
    def _render_notification_config(self) -> Dict[str, Any]:
        """Render notification configuration section"""
        with st.expander("📧 Notification Configuration"):
            notification_data = {}
            
            notifications_enabled_key = f"{self.key}_notifications_enabled"
            
            notification_data['enabled'] = st.checkbox(
                "Enable Notifications",
                value=st.session_state.get(notifications_enabled_key, True),
                key=notifications_enabled_key,
                help="Enable job completion/failure notifications"
            )
            
            # Always show notification fields for better UX
            # Email notifications
            st.subheader("Email Notifications")
            email_enabled_key = f"{self.key}_email_enabled"
            
            notification_data['email_enabled'] = st.checkbox(
                "Enable Email Notifications",
                value=st.session_state.get(email_enabled_key, True),
                key=email_enabled_key,
                help="Enable email notifications",
                disabled=not notification_data['enabled']
            )
            
            # Always show email fields
            col1, col2 = st.columns(2)
            
            with col1:
                notification_data['email_recipients'] = st.text_area(
                    "Email Recipients (one per line)",
                    placeholder="admin@company.com\nteam@company.com",
                    height=80,
                    key=f"{self.key}_email_recipients",
                    help="Email addresses to notify",
                    disabled=not (notification_data['enabled'] and notification_data['email_enabled'])
                )
            
            with col2:
                notification_data['notify_on_success'] = st.checkbox(
                    "Notify on Success",
                    value=False,
                    key=f"{self.key}_notify_success",
                    help="Send notification on successful completion",
                    disabled=not (notification_data['enabled'] and notification_data['email_enabled'])
                )
                
                notification_data['notify_on_failure'] = st.checkbox(
                    "Notify on Failure",
                    value=True,
                    key=f"{self.key}_notify_failure",
                    help="Send notification on job failure",
                    disabled=not (notification_data['enabled'] and notification_data['email_enabled'])
                )
            
            if not notification_data['enabled']:
                st.info("ℹ️ Notifications are disabled. No alerts will be sent.")
                # Email notifications
                st.subheader("Email Notifications")
                email_enabled_key = f"{self.key}_email_enabled"
                
                notification_data['email_enabled'] = st.checkbox(
                    "Enable Email Notifications",
                    value=st.session_state.get(email_enabled_key, False),
                    key=email_enabled_key,
                    help="Enable email notifications"
                )
                
                if notification_data['email_enabled']:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        notification_data['email_recipients'] = TextArea(
                            "Email Recipients (one per line)",
                            f"{self.key}_email_recipients",
                            placeholder="admin@company.com\nteam@company.com",
                            height=80,
                            help_text="Email addresses to notify"
                        ).render()
                    
                    with col2:
                        notification_data['notify_on_success'] = st.checkbox(
                            "Notify on Success",
                            value=False,
                            key=f"{self.key}_notify_success",
                            help="Send notification on successful completion"
                        )
                        
                        notification_data['notify_on_failure'] = st.checkbox(
                            "Notify on Failure",
                            value=True,
                            key=f"{self.key}_notify_failure",
                            help="Send notification on job failure"
                        )
            
            return notification_data
    
    def _render_advanced_settings(self) -> Dict[str, Any]:
        """Render advanced job settings"""
        with st.expander("⚙️ Advanced Settings"):
            advanced_data = {}
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                advanced_data['max_concurrent_executions'] = st.number_input(
                    "Max Concurrent Executions",
                    min_value=1,
                    max_value=5,
                    value=1,
                    key=f"{self.key}_max_concurrent",
                    help="Maximum concurrent executions of this job"
                )
            
            with col2:
                advanced_data['save_results'] = st.checkbox(
                    "Save Results",
                    value=True,
                    key=f"{self.key}_save_results",
                    help="Save crawling results to storage"
                )
            
            with col3:
                advanced_data['result_retention_days'] = st.number_input(
                    "Result Retention (days)",
                    min_value=1,
                    max_value=365,
                    value=30,
                    key=f"{self.key}_retention",
                    help="Number of days to retain job results"
                )
            
            return advanced_data
    
    def _render_output_schema_config(self) -> Dict[str, Any]:
        """Render output schema configuration section"""
        with st.expander("📝 Output Schema Configuration"):
            schema_data = {}
            
            st.markdown("""
            **Configure what data fields to extract from crawled pages.**
            
            Define the structure of the data you want to extract. Each field represents 
            a piece of information that will be extracted from the crawled content.
            """)
            
            # Schema enabled checkbox - default to True for better UX
            schema_enabled_key = f"{self.key}_schema_enabled"
            
            schema_data['enabled'] = st.checkbox(
                "Enable Custom Output Schema",
                value=st.session_state.get(schema_enabled_key, True),
                key=schema_enabled_key,
                help="Enable custom output schema definition"
            )
            
            # Always show schema fields for better UX
            # Schema name and format
            col1, col2 = st.columns(2)
            
            with col1:
                schema_data['schema_name'] = st.text_input(
                    "Schema Name",
                    value="custom_extraction_schema",
                    key=f"{self.key}_schema_name",
                    help="Name for this output schema",
                    disabled=not schema_data['enabled']
                )
            
            with col2:
                schema_data['output_format'] = st.selectbox(
                    "Output Format",
                    options=['json', 'csv', 'xml'],
                    index=0,  # Default to JSON
                    key=f"{self.key}_output_format",
                    help="Format for the extracted data",
                    disabled=not schema_data['enabled']
                )
            
            # Schema description
            schema_data['description'] = st.text_area(
                "Schema Description",
                placeholder="Describe what this schema extracts and how it will be used...",
                height=80,
                key=f"{self.key}_schema_description",
                help="Optional description of the schema purpose",
                disabled=not schema_data['enabled']
            )
            
            # Field definitions
            st.subheader("Field Definitions")
            
            # Initialize fields in session state if not exists
            fields_key = f"{self.key}_schema_fields"
            if fields_key not in st.session_state:
                st.session_state[fields_key] = [
                    {
                        "name": "title",
                        "field_type": "string",
                        "description": "Page title",
                        "required": False,
                        "examples": "Example Page Title"
                    },
                    {
                        "name": "content",
                        "field_type": "string", 
                        "description": "Main content text",
                        "required": True,
                        "examples": "Main page content..."
                    },
                    {
                        "name": "url",
                        "field_type": "url",
                        "description": "Source URL", 
                        "required": True,
                        "examples": "https://example.com/page"
                    }
                ]
            
            # Display existing fields
            fields_to_remove = []
            for i, field in enumerate(st.session_state[fields_key]):
                with st.container():
                    st.markdown(f"**Field {i + 1}**")
                    
                    col1, col2, col3, col4 = st.columns([2, 1, 2, 1])
                    
                    with col1:
                        field['name'] = st.text_input(
                            "Field Name",
                            value=field.get('name', ''),
                            key=f"{self.key}_field_{i}_name",
                            placeholder="field_name",
                            help="Field name in snake_case",
                            disabled=not schema_data['enabled']
                        )
                    
                    with col2:
                        field['field_type'] = st.selectbox(
                            "Type",
                            options=['string', 'number', 'boolean', 'array', 'object', 'date', 'url', 'email'],
                            index=['string', 'number', 'boolean', 'array', 'object', 'date', 'url', 'email'].index(field.get('field_type', 'string')),
                            key=f"{self.key}_field_{i}_type",
                            disabled=not schema_data['enabled']
                        )
                    
                    with col3:
                        field['description'] = st.text_input(
                            "Description",
                            value=field.get('description', ''),
                            key=f"{self.key}_field_{i}_desc",
                            placeholder="What this field contains",
                            disabled=not schema_data['enabled']
                        )
                    
                    with col4:
                        field['required'] = st.checkbox(
                            "Required",
                            value=field.get('required', False),
                            key=f"{self.key}_field_{i}_required",
                            disabled=not schema_data['enabled']
                        )
                    
                    # Examples and remove button
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        field['examples'] = st.text_input(
                            "Example Values (comma-separated)",
                            value=field.get('examples', ''),
                            key=f"{self.key}_field_{i}_examples",
                            placeholder="example1, example2, example3",
                            disabled=not schema_data['enabled']
                        )
                    
                    with col2:
                        # Use checkbox for removal instead of button (buttons not allowed in forms)
                        remove_field = st.checkbox(
                            "🗑️ Remove", 
                            key=f"{self.key}_remove_field_{i}", 
                            help="Check to remove this field",
                            disabled=not schema_data['enabled']
                        )
                        if remove_field:
                            fields_to_remove.append(i)
                    
                    st.markdown("---")
            
            # Remove fields marked for deletion
            for i in reversed(fields_to_remove):
                st.session_state[fields_key].pop(i)
                st.rerun()
            
            # Add new field checkbox (buttons not allowed in forms)
            col1, col2 = st.columns([1, 3])
            
            with col1:
                add_field = st.checkbox(
                    "➕ Add Field", 
                    key=f"{self.key}_add_field", 
                    disabled=not schema_data['enabled'],
                    help="Check to add a new field"
                )
                if add_field:
                    # Add field and immediately uncheck
                    st.session_state[fields_key].append({
                        "name": "",
                        "field_type": "string",
                        "description": "",
                        "required": False,
                        "examples": ""
                    })
                    # Reset the checkbox
                    st.session_state[f"{self.key}_add_field"] = False
                    st.rerun()
            
            with col2:
                reset_fields = st.checkbox(
                    "🔄 Reset to Default", 
                    key=f"{self.key}_reset_fields", 
                    disabled=not schema_data['enabled'],
                    help="Check to reset fields to default"
                )
                if reset_fields:
                    st.session_state[fields_key] = [
                        {
                            "name": "title",
                            "field_type": "string",
                            "description": "Page title",
                            "required": False,
                            "examples": "Example Page Title"
                        },
                        {
                            "name": "content",
                            "field_type": "string",
                            "description": "Main content text",
                            "required": True,
                            "examples": "Main page content..."
                        },
                        {
                            "name": "url",
                            "field_type": "url",
                            "description": "Source URL",
                            "required": True,
                            "examples": "https://example.com/page"
                        }
                    ]
                    # Reset the checkbox
                    st.session_state[f"{self.key}_reset_fields"] = False
                    st.rerun()
            
            # Store fields in schema data
            schema_data['fields'] = st.session_state[fields_key]
            
            # Schema preview
            if st.session_state[fields_key] and schema_data['enabled']:
                st.subheader("Schema Preview")
                
                preview_schema = {
                    "schema_name": schema_data.get('schema_name', 'custom_schema'),
                    "description": schema_data.get('description', ''),
                    "format": schema_data.get('output_format', 'json'),
                    "fields": []
                }
                
                for field in st.session_state[fields_key]:
                    if field.get('name'):  # Only include fields with names
                        preview_field = {
                            "name": field['name'],
                            "type": field['field_type'],
                            "description": field['description'],
                            "required": field['required']
                        }
                        if field.get('examples'):
                            preview_field["examples"] = [ex.strip() for ex in field['examples'].split(',') if ex.strip()]
                        preview_schema["fields"].append(preview_field)
                
                st.json(preview_schema)
            
            if not schema_data['enabled']:
                st.info("ℹ️ Custom output schema is disabled. Default extraction will be used.")
                # Schema name and format
                col1, col2 = st.columns(2)
                
                with col1:
                    schema_data['schema_name'] = st.text_input(
                        "Schema Name",
                        value="custom_extraction_schema",
                        key=f"{self.key}_schema_name",
                        help="Name for this output schema"
                    )
                
                with col2:
                    schema_data['output_format'] = st.selectbox(
                        "Output Format",
                        options=['json', 'csv', 'xml'],
                        index=0,  # Default to JSON
                        key=f"{self.key}_output_format",
                        help="Format for the extracted data"
                    )
                
                # Schema description
                schema_data['description'] = st.text_area(
                    "Schema Description",
                    placeholder="Describe what this schema extracts and how it will be used...",
                    height=80,
                    key=f"{self.key}_schema_description",
                    help="Optional description of the schema purpose"
                )
                
                # Field definitions
                st.subheader("Field Definitions")
                
                # Initialize fields in session state if not exists
                fields_key = f"{self.key}_schema_fields"
                if fields_key not in st.session_state:
                    st.session_state[fields_key] = [
                        {
                            "name": "title",
                            "field_type": "string",
                            "description": "Page title",
                            "required": False,
                            "examples": "Example Page Title"
                        }
                    ]
                
                # Display existing fields
                fields_to_remove = []
                for i, field in enumerate(st.session_state[fields_key]):
                    with st.container():
                        st.markdown(f"**Field {i + 1}**")
                        
                        col1, col2, col3, col4 = st.columns([2, 1, 2, 1])
                        
                        with col1:
                            field['name'] = st.text_input(
                                "Field Name",
                                value=field.get('name', ''),
                                key=f"{self.key}_field_{i}_name",
                                placeholder="field_name",
                                help="Field name in snake_case"
                            )
                        
                        with col2:
                            field['field_type'] = st.selectbox(
                                "Type",
                                options=['string', 'number', 'boolean', 'array', 'object', 'date', 'url', 'email'],
                                index=['string', 'number', 'boolean', 'array', 'object', 'date', 'url', 'email'].index(field.get('field_type', 'string')),
                                key=f"{self.key}_field_{i}_type"
                            )
                        
                        with col3:
                            field['description'] = st.text_input(
                                "Description",
                                value=field.get('description', ''),
                                key=f"{self.key}_field_{i}_desc",
                                placeholder="What this field contains"
                            )
                        
                        with col4:
                            field['required'] = st.checkbox(
                                "Required",
                                value=field.get('required', False),
                                key=f"{self.key}_field_{i}_required"
                            )
                        
                        # Examples and remove button
                        col1, col2 = st.columns([3, 1])
                        
                        with col1:
                            field['examples'] = st.text_input(
                                "Example Values (comma-separated)",
                                value=field.get('examples', ''),
                                key=f"{self.key}_field_{i}_examples",
                                placeholder="example1, example2, example3"
                            )
                        
                        with col2:
                            remove_field = st.checkbox(
                                "🗑️ Remove", 
                                key=f"{self.key}_remove_field_{i}", 
                                help="Check to remove this field"
                            )
                            if remove_field:
                                fields_to_remove.append(i)
                        
                        st.markdown("---")
                
                # Remove fields marked for deletion
                for i in reversed(fields_to_remove):
                    st.session_state[fields_key].pop(i)
                    st.rerun()
                
                # Add new field button
                col1, col2 = st.columns([1, 3])
                
                with col1:
                    add_field = st.checkbox(
                        "➕ Add Field", 
                        key=f"{self.key}_add_field_2", 
                        help="Check to add a new field"
                    )
                    if add_field:
                        st.session_state[fields_key].append({
                            "name": "",
                            "field_type": "string",
                            "description": "",
                            "required": False,
                            "examples": ""
                        })
                        # Reset the checkbox
                        st.session_state[f"{self.key}_add_field_2"] = False
                        st.rerun()
                
                with col2:
                    reset_fields = st.checkbox(
                        "🔄 Reset to Default", 
                        key=f"{self.key}_reset_fields_2",
                        help="Check to reset fields to default"
                    )
                    if reset_fields:
                        st.session_state[fields_key] = [
                            {
                                "name": "title",
                                "field_type": "string",
                                "description": "Page title",
                                "required": False,
                                "examples": "Example Page Title"
                            },
                            {
                                "name": "content",
                                "field_type": "string",
                                "description": "Main content text",
                                "required": True,
                                "examples": "Main page content..."
                            },
                            {
                                "name": "url",
                                "field_type": "url",
                                "description": "Source URL",
                                "required": True,
                                "examples": "https://example.com/page"
                            }
                        ]
                        # Reset the checkbox
                        st.session_state[f"{self.key}_reset_fields_2"] = False
                        st.rerun()
                
                # Store fields in schema data
                schema_data['fields'] = st.session_state[fields_key]
                
                # Schema preview
                if st.session_state[fields_key]:
                    st.subheader("Schema Preview")
                    
                    preview_schema = {
                        "schema_name": schema_data.get('schema_name', 'custom_schema'),
                        "description": schema_data.get('description', ''),
                        "format": schema_data.get('output_format', 'json'),
                        "fields": []
                    }
                    
                    for field in st.session_state[fields_key]:
                        if field.get('name'):  # Only include fields with names
                            preview_field = {
                                "name": field['name'],
                                "type": field['field_type'],
                                "description": field['description'],
                                "required": field['required']
                            }
                            if field.get('examples'):
                                preview_field["examples"] = [ex.strip() for ex in field['examples'].split(',') if ex.strip()]
                            preview_schema["fields"].append(preview_field)
                    
                    st.json(preview_schema)
            else:
                st.info("ℹ️ Check 'Enable Custom Output Schema' to define what data fields to extract from crawled pages")
                schema_data['fields'] = []
            
            return schema_data
    
    def _render_notification_config(self) -> Dict[str, Any]:
        """Render notification configuration section"""
        with st.expander("📧 Notification Configuration"):
            notification_data = {}
            
            # Enable notifications
            notification_enabled_key = f"{self.key}_notification_enabled"
            notification_data['enabled'] = st.checkbox(
                "Enable Notifications",
                value=st.session_state.get(notification_enabled_key, False),
                key=notification_enabled_key,
                help="Enable job completion and failure notifications"
            )
            
            if notification_data['enabled']:
                # Email notifications
                st.subheader("📧 Email Notifications")
                email_enabled_key = f"{self.key}_email_enabled"
                notification_data['email_enabled'] = st.checkbox(
                    "Enable Email Notifications",
                    value=st.session_state.get(email_enabled_key, True),
                    key=email_enabled_key,
                    help="Send email notifications"
                )
                
                if notification_data['email_enabled']:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        notification_data['email_recipients'] = TextArea(
                            "Email Recipients (one per line)",
                            f"{self.key}_email_recipients",
                            placeholder="admin@company.com\nteam@company.com",
                            height=100,
                            help_text="Email addresses to notify"
                        ).render(st.session_state.get(f'{self.key}_email_recipients', ''))
                    
                    with col2:
                        notification_data['notify_on_success'] = CheckBox(
                            "Notify on Success",
                            f"{self.key}_notify_success",
                            help_text="Send notification when job completes successfully"
                        ).render(False)
                        
                        notification_data['notify_on_failure'] = CheckBox(
                            "Notify on Failure",
                            f"{self.key}_notify_failure",
                            help_text="Send notification when job fails"
                        ).render(True)
                
                # Slack notifications
                st.subheader("💬 Slack Notifications")
                slack_enabled_key = f"{self.key}_slack_enabled"
                notification_data['slack_enabled'] = st.checkbox(
                    "Enable Slack Notifications",
                    value=st.session_state.get(slack_enabled_key, False),
                    key=slack_enabled_key,
                    help="Send Slack notifications"
                )
                
                if notification_data['slack_enabled']:
                    notification_data['slack_webhook_url'] = TextInput(
                        "Slack Webhook URL",
                        f"{self.key}_slack_webhook",
                        placeholder="https://hooks.slack.com/services/...",
                        help_text="Slack webhook URL for notifications"
                    ).render(st.session_state.get(f'{self.key}_slack_webhook', ''))
                    
                    notification_data['slack_channel'] = TextInput(
                        "Slack Channel",
                        f"{self.key}_slack_channel",
                        placeholder="#crawling-alerts",
                        help_text="Slack channel to post notifications"
                    ).render(st.session_state.get(f'{self.key}_slack_channel', ''))
                
                # Webhook notifications
                st.subheader("🔗 Webhook Notifications")
                webhook_enabled_key = f"{self.key}_webhook_enabled"
                notification_data['webhook_enabled'] = st.checkbox(
                    "Enable Webhook Notifications",
                    value=st.session_state.get(webhook_enabled_key, False),
                    key=webhook_enabled_key,
                    help="Send webhook notifications"
                )
                
                if notification_data['webhook_enabled']:
                    notification_data['webhook_url'] = TextInput(
                        "Webhook URL",
                        f"{self.key}_webhook_url",
                        placeholder="https://api.example.com/webhook",
                        help_text="Webhook URL for notifications"
                    ).render(st.session_state.get(f'{self.key}_webhook_url', ''))
                    
                    notification_data['webhook_headers'] = TextArea(
                        "Webhook Headers (JSON)",
                        f"{self.key}_webhook_headers",
                        placeholder='{"Authorization": "Bearer token", "Content-Type": "application/json"}',
                        height=80,
                        help_text="Additional headers for webhook requests"
                    ).render(st.session_state.get(f'{self.key}_webhook_headers', ''))
            
            return notification_data
    
    def _render_advanced_settings(self) -> Dict[str, Any]:
        """Render advanced settings section"""
        with st.expander("⚙️ Advanced Settings"):
            advanced_data = {}
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                advanced_data['max_concurrent_executions'] = NumberInput(
                    "Max Concurrent Executions",
                    f"{self.key}_max_concurrent",
                    min_value=1,
                    max_value=10,
                    help_text="Maximum number of concurrent job executions"
                ).render(1)
                
                advanced_data['save_results'] = CheckBox(
                    "Save Results",
                    f"{self.key}_save_results",
                    help_text="Save crawling results to database"
                ).render(True)
            
            with col2:
                advanced_data['result_retention_days'] = NumberInput(
                    "Result Retention (days)",
                    f"{self.key}_retention_days",
                    min_value=1,
                    max_value=365,
                    help_text="Number of days to retain results"
                ).render(90)
                
                advanced_data['enable_monitoring'] = CheckBox(
                    "Enable Monitoring",
                    f"{self.key}_enable_monitoring",
                    help_text="Enable job performance monitoring"
                ).render(True)
            
            with col3:
                advanced_data['category'] = SelectBox(
                    "Category",
                    f"{self.key}_category",
                    options=['general', 'financial_reporting', 'news_monitoring', 'research', 'compliance'],
                    help_text="Job category for organization"
                ).render('general')
            
            # Tags
            advanced_data['tags'] = TextArea(
                "Tags (one per line)",
                f"{self.key}_tags",
                placeholder="financial\nsec\ndaily\nautomated",
                height=100,
                help_text="Tags for job organization and filtering"
            ).render(st.session_state.get(f'{self.key}_tags', ''))
            
            # Custom metadata
            advanced_data['custom_metadata'] = TextArea(
                "Custom Metadata (JSON)",
                f"{self.key}_custom_metadata",
                placeholder='{"department": "finance", "cost_center": "12345"}',
                height=100,
                help_text="Additional metadata in JSON format"
            ).render(st.session_state.get(f'{self.key}_custom_metadata', ''))
            
            return advanced_data

class JobFilters(BaseComponent):
    """Job filtering and search component"""
    
    def __init__(self, key: str = None):
        super().__init__(key)
    
    def render(self) -> Dict[str, Any]:
        """Render job filters and return filter values"""
        filters = {}
        
        with st.container():
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                filters['search'] = st.text_input(
                    "🔍 Search Jobs",
                    placeholder="Search by name, description...",
                    key=f"{self.key}_search"
                )
            
            with col2:
                filters['status'] = st.selectbox(
                    "Status",
                    options=['all', 'pending', 'running', 'completed', 'failed', 'scheduled'],
                    format_func=lambda x: 'All Statuses' if x == 'all' else x.title(),
                    key=f"{self.key}_status"
                )
            
            with col3:
                filters['job_type'] = st.selectbox(
                    "Job Type",
                    options=['all', 'single_page', 'deep_crawl', 'pdf_extraction'],
                    format_func=lambda x: 'All Types' if x == 'all' else x.replace('_', ' ').title(),
                    key=f"{self.key}_job_type"
                )
            
            with col4:
                filters['priority'] = st.selectbox(
                    "Priority",
                    options=['all', 'low', 'normal', 'high', 'urgent'],
                    format_func=lambda x: 'All Priorities' if x == 'all' else x.title(),
                    key=f"{self.key}_priority"
                )
        
        return filters

class JobStats(BaseComponent):
    """Job statistics dashboard component"""
    
    def __init__(self, jobs: List[Dict[str, Any]], key: str = None):
        super().__init__(key)
        self.jobs = jobs
    
    def render(self):
        """Render job statistics"""
        # Calculate statistics
        total_jobs = len(self.jobs)
        running_jobs = len([j for j in self.jobs if j.get('status') == 'running'])
        completed_jobs = len([j for j in self.jobs if j.get('status') == 'completed'])
        failed_jobs = len([j for j in self.jobs if j.get('status') == 'failed'])
        scheduled_jobs = len([j for j in self.jobs if j.get('schedule', {}).get('enabled')])
        
        # Render metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("Total Jobs", total_jobs)
        
        with col2:
            st.metric("Running", running_jobs, delta=None, delta_color="normal")
        
        with col3:
            success_rate = (completed_jobs / total_jobs * 100) if total_jobs > 0 else 0
            st.metric("Completed", completed_jobs, delta=f"{success_rate:.1f}%")
        
        with col4:
            st.metric("Failed", failed_jobs, delta=None, delta_color="inverse" if failed_jobs > 0 else "normal")
        
        with col5:
            st.metric("Scheduled", scheduled_jobs)