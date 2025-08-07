"""Modern Streamlit frontend main application"""

import streamlit as st
from typing import Dict, Any, Optional

# Import pages
from .pages.jobs_dashboard import JobsDashboard
from .pages.create_job import CreateJobPage
from .pages.job_details import JobDetailsPage

# Configure Streamlit page
st.set_page_config(
    page_title="AI Document Sourcing System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    /* Main container styling */
    .main > div {
        padding-top: 2rem;
    }
    
    /* Custom button styling */
    .stButton > button {
        border-radius: 0.5rem;
        border: 1px solid #e1e5e9;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        border-color: #3b82f6;
        box-shadow: 0 2px 4px rgba(59, 130, 246, 0.1);
    }
    
    /* Metric card styling */
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.12);
        border: 1px solid #e1e5e9;
    }
    
    /* Status badge styling */
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 500;
        text-transform: uppercase;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #f8fafc;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Custom expander styling */
    .streamlit-expanderHeader {
        background-color: #f8fafc;
        border-radius: 0.5rem;
    }
    
    /* Form styling */
    .stForm {
        border: 1px solid #e1e5e9;
        border-radius: 0.5rem;
        padding: 1rem;
        background: white;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
        background-color: #f8fafc;
        border-radius: 0.5rem 0.5rem 0 0;
        border: 1px solid #e1e5e9;
        border-bottom: none;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: white;
        border-bottom: 2px solid #3b82f6;
    }
</style>
""", unsafe_allow_html=True)

class ModernFrontendApp:
    """Main frontend application class"""
    
    def __init__(self):
        self.initialize_session_state()
        self.jobs_dashboard = JobsDashboard()
        self.create_job_page = CreateJobPage()
        self.job_details_page = JobDetailsPage()
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'page' not in st.session_state:
            st.session_state.page = 'dashboard'
        
        if 'edit_job_id' not in st.session_state:
            st.session_state.edit_job_id = None
        
        if 'view_job_id' not in st.session_state:
            st.session_state.view_job_id = None
    
    def render_sidebar(self):
        """Render the sidebar navigation"""
        with st.sidebar:
            st.title("🔍 AI Document Sourcing")
            st.markdown("---")
            
            # Navigation menu
            st.subheader("📋 Navigation")
            
            # Dashboard
            if st.button("🏠 Dashboard", use_container_width=True, 
                        type="primary" if st.session_state.page == 'dashboard' else "secondary",
                        key="sidebar_dashboard"):
                st.session_state.page = 'dashboard'
                st.rerun()
            
            # Create Job
            if st.button("➕ Create Job", use_container_width=True,
                        type="primary" if st.session_state.page == 'create_job' else "secondary",
                        key="sidebar_create_job"):
                st.session_state.page = 'create_job'
                st.session_state.edit_job_id = None
                st.rerun()
            
            st.markdown("---")
            
            # Quick Stats
            st.subheader("📊 Quick Stats")
            self.render_sidebar_stats()
            
            st.markdown("---")
            
            # System Status
            st.subheader("⚙️ System Status")
            self.render_system_status()
            
            st.markdown("---")
            
            # Quick Actions
            st.subheader("⚡ Quick Actions")
            
            if st.button("🔄 Refresh Data", use_container_width=True, key="sidebar_refresh"):
                st.cache_data.clear()
                st.rerun()
            
            if st.button("📊 View Analytics", use_container_width=True, key="sidebar_analytics"):
                st.session_state.page = 'analytics'
                st.rerun()
            
            if st.button("⚙️ Settings", use_container_width=True, key="sidebar_settings"):
                st.session_state.page = 'settings'
                st.rerun()
            
            # Footer
            st.markdown("---")
            st.caption("AI Document Sourcing System v2.0")
            st.caption("Built with Streamlit")
    
    def render_sidebar_stats(self):
        """Render quick stats in sidebar"""
        # TODO: Replace with actual data
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Active Jobs", "12", delta="2")
        
        with col2:
            st.metric("Running", "3", delta="1")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Success Rate", "94.2%", delta="1.2%")
        
        with col2:
            st.metric("Total URLs", "45.2K", delta="2.1K")
    
    def render_system_status(self):
        """Render system status indicators"""
        # System health indicators
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("🟢 **Database**")
            st.caption("Connected")
        
        with col2:
            st.markdown("🟢 **Crawler**")
            st.caption("Healthy")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("🟡 **Storage**")
            st.caption("85% Full")
        
        with col2:
            st.markdown("🟢 **API**")
            st.caption("Online")
    
    def render_main_content(self):
        """Render main content based on current page"""
        page = st.session_state.page
        
        if page == 'dashboard':
            self.jobs_dashboard.render()
        
        elif page == 'create_job':
            self.create_job_page.render()
        
        elif page == 'edit_job':
            job_id = st.session_state.get('edit_job_id')
            if job_id:
                self.create_job_page.render(job_id)
            else:
                st.error("No job ID specified for editing")
                st.session_state.page = 'dashboard'
                st.rerun()
        
        elif page == 'job_details':
            job_id = st.session_state.get('view_job_id')
            if job_id:
                self.job_details_page.render(job_id)
            else:
                st.error("No job ID specified for viewing")
                st.session_state.page = 'dashboard'
                st.rerun()
        
        elif page == 'analytics':
            self.render_analytics_page()
        
        elif page == 'settings':
            self.render_settings_page()
        
        elif page == 'templates':
            self.render_templates_page()
        
        else:
            st.error(f"Unknown page: {page}")
            st.session_state.page = 'dashboard'
            st.rerun()
    
    def render_analytics_page(self):
        """Render analytics page"""
        st.title("📊 Analytics Dashboard")
        st.markdown("System-wide analytics and insights")
        
        # TODO: Implement analytics dashboard
        st.info("Analytics dashboard coming soon!")
        
        # Placeholder content
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Jobs", "47", delta="5")
        
        with col2:
            st.metric("Success Rate", "94.2%", delta="2.1%")
        
        with col3:
            st.metric("Avg Duration", "18.5m", delta="-2.3m")
        
        with col4:
            st.metric("Data Processed", "2.4TB", delta="340GB")
        
        # Charts placeholder
        st.markdown("---")
        st.subheader("📈 Performance Trends")
        st.info("Performance charts will be displayed here")
        
        st.subheader("🎯 Top Performing Jobs")
        st.info("Top performing jobs table will be displayed here")
    
    def render_settings_page(self):
        """Render settings page"""
        st.title("⚙️ System Settings")
        st.markdown("Configure system-wide settings and preferences")
        
        # Settings tabs
        tab1, tab2, tab3, tab4 = st.tabs(["🔧 General", "🔗 Crawling", "📧 Notifications", "🔒 Security"])
        
        with tab1:
            st.subheader("General Settings")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.selectbox("Default Job Type", ["deep_crawl", "single_page", "pdf_extraction"])
                st.selectbox("Default Priority", ["low", "normal", "high", "urgent"], index=1)
                st.number_input("Default Timeout (minutes)", min_value=1, max_value=1440, value=60)
            
            with col2:
                st.number_input("Max Concurrent Jobs", min_value=1, max_value=20, value=5)
                st.number_input("Result Retention (days)", min_value=1, max_value=365, value=30)
                st.checkbox("Auto-start scheduled jobs", value=True)
        
        with tab2:
            st.subheader("Crawling Settings")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.number_input("Default Max Depth", min_value=1, max_value=10, value=3)
                st.number_input("Default Max URLs", min_value=1, max_value=10000, value=1000)
                st.number_input("Request Timeout (seconds)", min_value=5, max_value=300, value=30)
            
            with col2:
                st.number_input("Max Concurrent Requests", min_value=1, max_value=50, value=10)
                st.number_input("Delay Between Requests (seconds)", min_value=0.1, max_value=10.0, value=1.0)
                st.checkbox("Respect robots.txt by default", value=True)
        
        with tab3:
            st.subheader("Notification Settings")
            
            st.text_input("Default Email Recipients", placeholder="admin@company.com")
            st.text_input("Slack Webhook URL", placeholder="https://hooks.slack.com/...")
            st.text_input("Default Slack Channel", placeholder="#crawling-alerts")
            
            st.checkbox("Enable email notifications by default", value=False)
            st.checkbox("Enable Slack notifications by default", value=False)
            st.checkbox("Notify on job completion", value=True)
            st.checkbox("Notify on job failure", value=True)
        
        with tab4:
            st.subheader("Security Settings")
            
            st.text_input("API Key", type="password", placeholder="Enter API key")
            st.selectbox("Authentication Method", ["API Key", "OAuth", "Basic Auth"])
            st.number_input("Session Timeout (minutes)", min_value=5, max_value=480, value=60)
            
            st.checkbox("Enable audit logging", value=True)
            st.checkbox("Require HTTPS", value=True)
            st.checkbox("Enable rate limiting", value=True)
        
        # Save settings
        if st.button("💾 Save Settings", type="primary", key="settings_save"):
            st.success("Settings saved successfully!")
    
    def render_templates_page(self):
        """Render job templates page"""
        st.title("📋 Job Templates")
        st.markdown("Pre-configured job templates for common use cases")
        
        # Template categories
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader("📊 Financial Reports")
            
            templates = [
                {"name": "SEC EDGAR Filings", "description": "Daily crawl of SEC filings"},
                {"name": "Earnings Reports", "description": "Quarterly earnings collection"},
                {"name": "Annual Reports", "description": "Annual report gathering"}
            ]
            
            for template in templates:
                with st.expander(template["name"]):
                    st.write(template["description"])
                    if st.button(f"Use Template", key=f"template_{template['name']}"):
                        st.session_state.page = 'create_job'
                        st.rerun()
        
        with col2:
            st.subheader("📰 News & Media")
            
            templates = [
                {"name": "Financial News", "description": "Real-time financial news"},
                {"name": "Press Releases", "description": "Company press releases"},
                {"name": "Market Updates", "description": "Market news and updates"}
            ]
            
            for template in templates:
                with st.expander(template["name"]):
                    st.write(template["description"])
                    if st.button(f"Use Template", key=f"template_{template['name']}"):
                        st.session_state.page = 'create_job'
                        st.rerun()
        
        with col3:
            st.subheader("🏛️ Regulatory")
            
            templates = [
                {"name": "Regulatory Filings", "description": "Government regulatory filings"},
                {"name": "Compliance Updates", "description": "Compliance requirement updates"},
                {"name": "Policy Changes", "description": "Policy and regulation changes"}
            ]
            
            for template in templates:
                with st.expander(template["name"]):
                    st.write(template["description"])
                    if st.button(f"Use Template", key=f"template_{template['name']}"):
                        st.session_state.page = 'create_job'
                        st.rerun()
        
        # Custom template creation
        st.markdown("---")
        st.subheader("➕ Create Custom Template")
        
        with st.form("custom_template"):
            col1, col2 = st.columns(2)
            
            with col1:
                template_name = st.text_input("Template Name")
                template_category = st.selectbox("Category", ["Financial", "News", "Regulatory", "Custom"])
            
            with col2:
                template_description = st.text_area("Description", height=100)
            
            if st.form_submit_button("Create Template"):
                if template_name and template_description:
                    st.success(f"Template '{template_name}' created successfully!")
                else:
                    st.error("Please provide template name and description")
    
    def run(self):
        """Run the main application"""
        # Render sidebar
        self.render_sidebar()
        
        # Render main content
        self.render_main_content()

def main():
    """Main entry point"""
    app = ModernFrontendApp()
    app.run()

if __name__ == "__main__":
    main()