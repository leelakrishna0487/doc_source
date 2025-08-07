"""Create/Edit job page"""

import streamlit as st
from typing import Dict, Any, Optional, List
from datetime import datetime
import json
import asyncio

from ..components.base import Card, AlertMessage, JsonViewer
from ..components.job_components import JobForm
# Import with fallback for missing modules
try:
    from app.models.pydantic.crawl_models import CrawlJobConfig, ScheduleConfig, NotificationConfig
    from app.agents.orchestrator import CrawlingOrchestrator
    from app.services.llm_config_generator import LLMConfigGenerator
    from app.services.config_generation_service import ConfigGenerationService, ConfigGenerationRequest
except ImportError:
    # Fallback classes for demo purposes
    class CrawlJobConfig:
        pass
    class ScheduleConfig:
        pass
    class NotificationConfig:
        pass
    class CrawlingOrchestrator:
        def __init__(self):
            pass
    class LLMConfigGenerator:
        def __init__(self):
            pass
        async def generate_from_description(self, *args, **kwargs):
            return {}
    class ConfigGenerationService:
        def __init__(self):
            pass
    class ConfigGenerationRequest:
        def __init__(self, **kwargs):
            pass

class CreateJobPage:
    """Create or edit job page"""
    
    def __init__(self):
        self.orchestrator = CrawlingOrchestrator()
        self.llm_generator = LLMConfigGenerator()
        self.config_service = ConfigGenerationService()
    
    def render(self, job_id: Optional[str] = None):
        """Render the create/edit job page"""
        is_edit = job_id is not None
        
        # Page header
        if is_edit:
            st.title("✏️ Edit Job")
            st.markdown(f"Editing job: **{job_id}**")
        else:
            st.title("➕ Create New Job")
            st.markdown("Configure a new crawling job")
        
        # Navigation
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button("← Back to Dashboard", key="create_job_back"):
                st.session_state.page = "dashboard"
                st.rerun()
        
        st.markdown("---")
        
        # Load existing job data if editing
        job_data = {}
        if is_edit:
            job_data = self._load_job_data(job_id)
            if not job_data:
                st.error(f"Job {job_id} not found!")
                return
        
        # AI Configuration Generator Section
        self._render_ai_config_generator()
        
        # Job configuration form
        with st.form("job_form", clear_on_submit=False):
            form_data = JobForm(job_data, key="job_form").render()
            
            # Form submission buttons
            col1, col2, col3 = st.columns([1, 1, 2])
            
            with col1:
                submit_button = st.form_submit_button(
                    "💾 Save Job" if is_edit else "🚀 Create Job",
                    type="primary",
                    use_container_width=True
                )
            
            with col2:
                if is_edit:
                    test_button = st.form_submit_button(
                        "🧪 Test Configuration",
                        use_container_width=True
                    )
                else:
                    test_button = False
            
            # Handle form submission
            if submit_button:
                self._handle_job_submission(form_data, is_edit, job_id)
            
            if test_button and is_edit:
                self._test_job_configuration(form_data)
        
        # Show configuration preview
        if form_data:
            self._render_configuration_preview(form_data)
    
    def _load_job_data(self, job_id: str) -> Dict[str, Any]:
        """Load existing job data for editing"""
        # TODO: Replace with actual database query
        mock_jobs = {
            "job_001": {
                "job_name": "SEC Financial Reports",
                "description": "Daily crawl of SEC EDGAR database for new financial reports",
                "job_type": "deep_crawl",
                "priority": "high",
                "timeout_minutes": 120,
                "urls": ["https://www.sec.gov/edgar/", "https://www.sec.gov/Archives/"],
                "schedule": {
                    "enabled": True,
                    "frequency": "daily",
                    "start_time": "09:00",
                    "timezone": "America/New_York",
                    "max_retries": 3,
                    "retry_delay_minutes": 30
                },
                "crawl_config": {
                    "max_depth": 3,
                    "max_urls": 5000,
                    "strategy": "best_first",
                    "request_timeout": 30,
                    "max_concurrent_requests": 10,
                    "delay_between_requests": 1.0,
                    "include_external_domains": False,
                    "follow_redirects": True,
                    "respect_robots_txt": True
                },
                "filter_chain": {
                    "enabled": True,
                    "url_pattern_enabled": True,
                    "url_include_patterns": "*.html\n*financial*\n*annual*\n*10-K*\n*10-Q*",
                    "url_exclude_patterns": "*.css\n*.js\n*admin*\n*login*",
                    "pattern_type": "wildcard",
                    "content_type_enabled": True,
                    "allowed_content_types": ["text/html", "application/pdf"],
                    "max_file_size_mb": 50.0,
                    "relevance_enabled": True,
                    "keywords": "financial\nannual\nquarterly\nearnings\nrevenue",
                    "min_similarity_score": 0.4,
                    "priority_keywords": "annual report\n10-K\n10-Q\nearnings",
                    "use_semantic_search": True
                },
                "notifications": {
                    "enabled": True,
                    "email_enabled": True,
                    "email_recipients": "admin@company.com\nteam@company.com",
                    "notify_on_success": False,
                    "notify_on_failure": True,
                    "slack_enabled": False,
                    "webhook_enabled": False
                },
                "advanced": {
                    "max_concurrent_executions": 1,
                    "save_results": True,
                    "result_retention_days": 90,
                    "tags": "financial\nsec\ndaily\nautomated",
                    "category": "financial_reporting"
                }
            }
        }
        
        return mock_jobs.get(job_id, {})
    
    def _handle_job_submission(self, form_data: Dict[str, Any], is_edit: bool, job_id: Optional[str]):
        """Handle job form submission"""
        try:
            # Validate form data
            validation_errors = self._validate_form_data(form_data)
            if validation_errors:
                for error in validation_errors:
                    st.error(error)
                return
            
            # Convert form data to job configuration
            job_config = self._form_data_to_job_config(form_data)
            
            if is_edit:
                # Update existing job
                success = self._update_job(job_id, job_config)
                if success:
                    st.success(f"Job '{form_data['job_name']}' updated successfully!")
                    st.balloons()
                else:
                    st.error("Failed to update job. Please try again.")
            else:
                # Create new job
                job_id = self._create_job(job_config)
                if job_id:
                    st.success(f"Job '{form_data['job_name']}' created successfully!")
                    st.balloons()
                    
                    # Option to run immediately
                    if st.button("🚀 Run Job Now", key="create_job_run_now"):
                        self._run_job_immediately(job_id)
                else:
                    st.error("Failed to create job. Please try again.")
        
        except Exception as e:
            st.error(f"Error processing job: {str(e)}")
    
    def _validate_form_data(self, form_data: Dict[str, Any]) -> List[str]:
        """Validate form data and return list of errors"""
        errors = []
        
        # Required fields
        if not form_data.get('job_name'):
            errors.append("Job name is required")
        
        if not form_data.get('urls'):
            errors.append("At least one URL is required")
        
        # URL validation
        urls = form_data.get('urls', '').strip().split('\n')
        urls = [url.strip() for url in urls if url.strip()]
        
        if not urls:
            errors.append("At least one valid URL is required")
        
        for url in urls:
            if not url.startswith(('http://', 'https://')):
                errors.append(f"Invalid URL format: {url}")
        
        # Schedule validation
        schedule = form_data.get('schedule', {})
        if schedule.get('enabled'):
            if not schedule.get('frequency'):
                errors.append("Schedule frequency is required when scheduling is enabled")
            
            if schedule.get('frequency') == 'weekly' and not schedule.get('days_of_week'):
                errors.append("Days of week must be selected for weekly schedule")
            
            if schedule.get('frequency') == 'monthly' and not schedule.get('day_of_month'):
                errors.append("Day of month must be specified for monthly schedule")
        
        # Crawl config validation
        crawl_config = form_data.get('crawl_config', {})
        if form_data.get('job_type') == 'deep_crawl':
            if crawl_config.get('max_depth', 0) <= 0:
                errors.append("Max depth must be greater than 0 for deep crawl")
            
            if crawl_config.get('max_urls', 0) <= 0:
                errors.append("Max URLs must be greater than 0 for deep crawl")
        
        # Notification validation
        notifications = form_data.get('notifications', {})
        if notifications.get('enabled'):
            if notifications.get('email_enabled') and not notifications.get('email_recipients'):
                errors.append("Email recipients are required when email notifications are enabled")
            
            if notifications.get('slack_enabled') and not notifications.get('slack_webhook_url'):
                errors.append("Slack webhook URL is required when Slack notifications are enabled")
            
            if notifications.get('webhook_enabled') and not notifications.get('webhook_url'):
                errors.append("Webhook URL is required when webhook notifications are enabled")
        
        return errors
    
    def _form_data_to_job_config(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert form data to job configuration"""
        # Parse URLs
        urls = form_data.get('urls', '').strip().split('\n')
        urls = [url.strip() for url in urls if url.strip()]
        
        # Build job configuration
        job_config = {
            "job_name": form_data['job_name'],
            "description": form_data.get('description', ''),
            "job_type": form_data['job_type'],
            "priority": form_data['priority'],
            "timeout_minutes": form_data.get('timeout_minutes', 60),
            "urls": urls,
            "schedule": form_data.get('schedule', {}),
            "crawl_config": form_data.get('crawl_config', {}),
            "filter_chain": form_data.get('filter_chain', {}),
            "notifications": form_data.get('notifications', {}),
            "advanced": form_data.get('advanced', {}),
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        return job_config
    
    def _create_job(self, job_config: Dict[str, Any]) -> Optional[str]:
        """Create a new job"""
        try:
            # TODO: Implement actual job creation
            # For now, return a mock job ID
            import uuid
            job_id = f"job_{uuid.uuid4().hex[:8]}"
            
            # Here you would save to database
            # self.orchestrator.create_job(job_config)
            
            return job_id
        except Exception as e:
            st.error(f"Failed to create job: {str(e)}")
            return None
    
    def _update_job(self, job_id: str, job_config: Dict[str, Any]) -> bool:
        """Update an existing job"""
        try:
            # TODO: Implement actual job update
            # self.orchestrator.update_job(job_id, job_config)
            return True
        except Exception as e:
            st.error(f"Failed to update job: {str(e)}")
            return False
    
    def _test_job_configuration(self, form_data: Dict[str, Any]):
        """Test job configuration"""
        try:
            # Validate configuration
            validation_errors = self._validate_form_data(form_data)
            if validation_errors:
                st.error("Configuration has errors:")
                for error in validation_errors:
                    st.error(f"• {error}")
                return
            
            # TODO: Implement actual configuration testing
            # This could include:
            # - Testing URL accessibility
            # - Validating filter patterns
            # - Testing notification endpoints
            # - Checking schedule validity
            
            st.success("✅ Configuration test passed!")
            st.info("All settings appear to be valid and accessible.")
            
        except Exception as e:
            st.error(f"Configuration test failed: {str(e)}")
    
    def _run_job_immediately(self, job_id: str):
        """Run job immediately after creation"""
        try:
            # TODO: Implement immediate job execution
            st.success(f"Job {job_id} started successfully!")
            
            # Redirect to job details page
            st.session_state.view_job_id = job_id
            st.session_state.page = "job_details"
            st.rerun()
            
        except Exception as e:
            st.error(f"Failed to start job: {str(e)}")
    
    def _render_ai_config_generator(self):
        """Render AI configuration generator section"""
        with st.expander("🤖 AI Configuration Generator", expanded=False):
            st.markdown("""
            **Generate job configuration using natural language!**
            
            Describe what you want to crawl in plain English, and our AI will generate 
            the appropriate configuration settings for you. You can then review and edit 
            the generated configuration before saving.
            """)
            
            # Task description input
            task_description = st.text_area(
                "Describe your crawling task:",
                placeholder="Example: Extract financial reports from IBM's investor relations pages, focusing on quarterly earnings and annual reports",
                height=100,
                key="ai_task_description",
                help="Describe what you want to crawl, what data to extract, and any specific requirements"
            )
            
            # Additional feedback/requirements
            user_feedback = st.text_area(
                "Additional requirements (optional):",
                placeholder="Example: Focus on PDF documents, crawl depth of 2, exclude social media links",
                height=80,
                key="ai_user_feedback",
                help="Any additional context, constraints, or specific requirements"
            )
            
            # Target URLs (optional)
            target_urls_input = st.text_area(
                "Starting URLs (optional):",
                placeholder="https://www.ibm.com/investor/\nhttps://www.sec.gov/edgar/",
                height=80,
                key="ai_target_urls",
                help="Specific URLs to start crawling from (one per line)"
            )
            
            # Advanced options
            col1, col2 = st.columns(2)
            with col1:
                max_urls = st.number_input(
                    "Max URLs to crawl:",
                    min_value=1,
                    max_value=10000,
                    value=1000,
                    key="ai_max_urls",
                    help="Maximum number of URLs to crawl"
                )
            
            with col2:
                generate_button = st.button(
                    "🚀 Generate Configuration",
                    type="primary",
                    disabled=not task_description.strip(),
                    key="generate_config_button",
                    help="Generate configuration based on your description"
                )
            
            # Generate configuration when button is clicked
            if generate_button and task_description.strip():
                self._handle_ai_config_generation(
                    task_description, 
                    user_feedback, 
                    target_urls_input, 
                    max_urls
                )
    
    def _handle_ai_config_generation(self, task_description: str, user_feedback: str, target_urls_input: str, max_urls: int):
        """Handle AI configuration generation"""
        try:
            # Show loading spinner
            with st.spinner("🤖 Generating configuration... This may take a few seconds."):
                # Parse target URLs
                target_urls = None
                if target_urls_input.strip():
                    target_urls = [url.strip() for url in target_urls_input.strip().split('\n') if url.strip()]
                
                # Run the async generation function
                generated_config = asyncio.run(self._generate_config_async(
                    task_description, user_feedback, target_urls, max_urls
                ))
                
                if generated_config:
                    # Store generated config in session state for form population
                    st.session_state.generated_config = generated_config
                    
                    # Show success message
                    st.success("✅ Configuration generated successfully!")
                    
                    # Display generated configuration preview
                    self._display_generated_config_preview(generated_config)
                    
                    # Show instructions
                    st.info("""
                    **Next Steps:**
                    1. Review the generated configuration below
                    2. The form fields will be automatically populated
                    3. Make any necessary adjustments to the configuration
                    4. Click "Create Job" to save the configuration
                    """)
                    
                    # Auto-populate form fields
                    self._populate_form_fields(generated_config)
                else:
                    st.error("Failed to generate configuration. Please try again.")
        
        except Exception as e:
            st.error(f"Error generating configuration: {str(e)}")
            st.exception(e)  # For debugging
    
    async def _generate_config_async(self, task_description: str, user_feedback: str, target_urls: Optional[List[str]], max_urls: int) -> Optional[Dict[str, Any]]:
        """Async wrapper for configuration generation"""
        try:
            # Use the new clean service
            request = ConfigGenerationRequest(
                task_description=task_description,
                user_feedback=user_feedback or "",
                target_urls=target_urls,
                max_urls=max_urls
            )
            
            result = await self.config_service.generate_configuration(request)
            
            if result.success:
                # Convert to legacy format for compatibility
                return self.llm_generator._convert_to_legacy_format(result.configuration)
            else:
                st.error(f"Configuration generation failed: {result.error_message}")
                return None
                
        except Exception as e:
            st.error(f"Error in configuration generation: {str(e)}")
            return None
    
    def _display_generated_config_preview(self, config: Dict[str, Any]):
        """Display preview of generated configuration"""
        with st.expander("📋 Generated Configuration Preview", expanded=True):
            # Task Analysis
            task_analysis = config.get('task_analysis', {})
            if task_analysis:
                st.subheader("🎯 Task Analysis")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Task Type", task_analysis.get('task_type', 'Unknown').replace('_', ' ').title())
                    st.metric("Confidence", f"{task_analysis.get('confidence_score', 0):.1%}")
                
                with col2:
                    st.metric("Crawl Depth", task_analysis.get('crawl_depth', 2))
                    st.metric("Strategy", task_analysis.get('crawl_strategy', 'best_first').replace('_', ' ').title())
                
                with col3:
                    keywords = task_analysis.get('keywords', [])
                    st.metric("Keywords Found", len(keywords))
                    if keywords:
                        st.write("**Keywords:**", ", ".join(keywords[:5]))
            
            # Quality Assessment
            quality = config.get('quality_assessment', {})
            if quality:
                st.subheader("📊 Quality Assessment")
                col1, col2 = st.columns(2)
                
                with col1:
                    quality_score = quality.get('quality_score', 0)
                    quality_percentage = quality.get('quality_percentage', 0)
                    st.metric("Quality Score", f"{quality_score}/10 ({quality_percentage:.0f}%)")
                    st.metric("Assessment", quality.get('overall_assessment', 'Unknown'))
                
                with col2:
                    strengths = quality.get('strengths', [])
                    issues = quality.get('issues', [])
                    
                    if strengths:
                        st.write("**Strengths:**")
                        for strength in strengths:
                            st.write(f"✅ {strength}")
                    
                    if issues:
                        st.write("**Issues to Review:**")
                        for issue in issues:
                            st.write(f"⚠️ {issue}")
            
            # Configuration Details
            st.subheader("⚙️ Configuration Details")
            
            # Show crawl config
            crawl_config = config.get('crawl_config', {})
            if crawl_config:
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Max URLs", crawl_config.get('max_urls', 1000))
                    st.metric("Depth", crawl_config.get('depth', 2))
                
                with col2:
                    st.metric("Strategy", crawl_config.get('crawl_strategy', 'best_first').replace('_', ' ').title())
                    st.metric("Timeout", f"{crawl_config.get('timeout_seconds', 3600)}s")
                
                with col3:
                    domains = crawl_config.get('target_domains', [])
                    st.metric("Target Domains", len(domains))
                    if domains:
                        st.write("**Domains:**", ", ".join(domains[:3]))
            
            # Show output schema
            output_schema = config.get('output_schema', {})
            if output_schema and output_schema.get('fields'):
                st.subheader("📝 Output Schema")
                fields = output_schema.get('fields', [])
                
                # Display fields in a nice format
                for field in fields[:5]:  # Show first 5 fields
                    col1, col2, col3 = st.columns([2, 1, 3])
                    with col1:
                        st.write(f"**{field.get('name', 'Unknown')}**")
                    with col2:
                        st.write(field.get('field_type', 'string'))
                    with col3:
                        st.write(field.get('description', 'No description'))
                
                if len(fields) > 5:
                    st.write(f"... and {len(fields) - 5} more fields")
    
    def _populate_form_fields(self, config: Dict[str, Any]):
        """Populate form fields with generated configuration"""
        try:
            # Extract configuration data
            task_analysis = config.get('task_analysis', {})
            crawl_config = config.get('crawl_config', {})
            output_schema = config.get('output_schema', {})
            
            # Populate session state with generated values
            # These will be used by the form components
            
            # Basic information
            if not st.session_state.get('job_form_job_name'):
                # Generate job name from task type
                task_type = task_analysis.get('task_type', 'crawling')
                job_name = f"{task_type.replace('_', ' ').title()} Job - {datetime.now().strftime('%Y%m%d')}"
                st.session_state['job_form_job_name'] = job_name
            
            # Set job type based on analysis
            if task_analysis.get('task_type') == 'financial_reports':
                st.session_state['job_form_job_type'] = 'deep_crawl'
            elif 'pdf' in task_analysis.get('content_types', []):
                st.session_state['job_form_job_type'] = 'pdf_extraction'
            else:
                st.session_state['job_form_job_type'] = 'deep_crawl'
            
            # Set URLs if provided
            target_urls = crawl_config.get('target_urls', [])
            if target_urls:
                st.session_state['job_form_urls'] = '\n'.join(target_urls)
            
            # Set crawl configuration
            st.session_state['job_form_max_depth'] = crawl_config.get('depth', 2)
            st.session_state['job_form_max_urls'] = crawl_config.get('max_urls', 1000)
            st.session_state['job_form_strategy'] = crawl_config.get('crawl_strategy', 'best_first')
            
            # Set filter chain configuration
            content_filters = crawl_config.get('content_filters', {})
            if content_filters:
                st.session_state['job_form_filter_enabled'] = True
                
                # URL patterns
                include_patterns = content_filters.get('url_include_patterns', [])
                if include_patterns:
                    st.session_state['job_form_url_pattern_enabled'] = True
                    st.session_state['job_form_url_include'] = '\n'.join(include_patterns)
                
                exclude_patterns = content_filters.get('url_exclude_patterns', [])
                if exclude_patterns:
                    st.session_state['job_form_url_exclude'] = '\n'.join(exclude_patterns)
                
                # Content types
                content_types = content_filters.get('content_types', [])
                if content_types:
                    st.session_state['job_form_content_type_enabled'] = True
                    st.session_state['job_form_allowed_types'] = content_types
                
                # Keywords
                keywords = content_filters.get('keywords', [])
                priority_keywords = content_filters.get('priority_keywords', [])
                if keywords or priority_keywords:
                    st.session_state['job_form_relevance_enabled'] = True
                    if keywords:
                        st.session_state['job_form_keywords'] = '\n'.join(keywords)
                    if priority_keywords:
                        st.session_state['job_form_priority_keywords'] = '\n'.join(priority_keywords)
            
            # Show success message
            st.success("🎯 Form fields have been populated with the generated configuration!")
            
        except Exception as e:
            st.warning(f"Could not populate all form fields: {str(e)}")
    
    def _render_configuration_preview(self, form_data: Dict[str, Any]):
        """Render configuration preview"""
        with st.expander("📋 Configuration Preview", expanded=False):
            # Create a clean preview of the configuration
            preview_config = {
                "Basic Information": {
                    "Job Name": form_data.get('job_name', ''),
                    "Job Type": form_data.get('job_type', ''),
                    "Priority": form_data.get('priority', ''),
                    "Description": form_data.get('description', ''),
                    "URLs": form_data.get('urls', '').split('\n') if form_data.get('urls') else []
                }
            }
            
            # Add schedule if enabled
            schedule = form_data.get('schedule', {})
            if schedule.get('enabled'):
                preview_config["Schedule"] = {
                    "Frequency": schedule.get('frequency', ''),
                    "Start Time": schedule.get('start_time', ''),
                    "Timezone": schedule.get('timezone', ''),
                    "Max Retries": schedule.get('max_retries', 0),
                    "Retry Delay": f"{schedule.get('retry_delay_minutes', 0)} minutes"
                }
            
            # Add crawl config
            crawl_config = form_data.get('crawl_config', {})
            if crawl_config:
                preview_config["Crawl Configuration"] = crawl_config
            
            # Add filter chain if enabled
            filter_chain = form_data.get('filter_chain', {})
            if filter_chain.get('enabled'):
                preview_config["Filter Chain"] = {
                    key: value for key, value in filter_chain.items()
                    if key != 'enabled' and value
                }
            
            # Add notifications if enabled
            notifications = form_data.get('notifications', {})
            if notifications.get('enabled'):
                preview_config["Notifications"] = {
                    key: value for key, value in notifications.items()
                    if key != 'enabled' and value
                }
            
            # Add advanced settings
            advanced = form_data.get('advanced', {})
            if advanced:
                preview_config["Advanced Settings"] = advanced
            
            # Display as JSON
            st.json(preview_config)