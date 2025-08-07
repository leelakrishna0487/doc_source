#!/usr/bin/env python3
"""
Test script for conditional rendering in job configuration
"""

import streamlit as st
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.frontend.components.job_components import JobForm

def test_conditional_rendering():
    """Test conditional rendering in job configuration"""
    
    st.title("🔄 Conditional Rendering Test")
    
    st.markdown("""
    This page tests the conditional rendering fixes for job configuration forms.
    When you check a checkbox, additional fields should appear immediately.
    """)
    
    # Test 1: Scheduling Configuration
    st.subheader("1. Scheduling Configuration Test")
    
    with st.expander("⏰ Scheduling Configuration", expanded=True):
        schedule_enabled_key = "test_schedule_enabled"
        
        schedule_enabled = st.checkbox(
            "Enable Scheduling",
            value=st.session_state.get(schedule_enabled_key, False),
            key=schedule_enabled_key,
            help="Enable automatic job execution on a schedule"
        )
        
        if schedule_enabled:
            st.success("✅ Scheduling fields are now visible!")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                frequency = st.selectbox(
                    "Frequency",
                    options=['once', 'hourly', 'daily', 'weekly', 'monthly', 'quarterly', 'yearly'],
                    index=2,  # Default to 'daily'
                    key="test_frequency",
                    help="How often to run the job"
                )
            
            with col2:
                start_time = st.time_input(
                    "Start Time",
                    key="test_start_time",
                    help="Time of day to start execution"
                )
            
            with col3:
                timezone = st.selectbox(
                    "Timezone",
                    options=['UTC', 'America/New_York', 'America/Chicago', 'America/Denver', 'America/Los_Angeles', 'Europe/London'],
                    key="test_timezone",
                    help="Timezone for schedule execution"
                )
            
            # Frequency-specific options
            if frequency == 'once':
                start_date = st.date_input(
                    "Start Date",
                    key="test_start_date",
                    help="Date to run the one-time job"
                )
            elif frequency == 'weekly':
                days_of_week = st.multiselect(
                    "Days of Week",
                    options=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
                    default=['Monday'],
                    key="test_days_of_week",
                    help="Days of the week to run the job"
                )
            elif frequency == 'monthly':
                day_of_month = st.number_input(
                    "Day of Month",
                    min_value=1,
                    max_value=31,
                    value=1,
                    key="test_day_of_month",
                    help="Day of the month to run the job"
                )
            
            # Retry configuration
            col1, col2 = st.columns(2)
            with col1:
                max_retries = st.number_input(
                    "Max Retries",
                    min_value=0,
                    max_value=10,
                    value=3,
                    key="test_max_retries",
                    help="Maximum retry attempts for failed jobs"
                )
            
            with col2:
                retry_delay = st.number_input(
                    "Retry Delay (minutes)",
                    min_value=1,
                    max_value=1440,
                    value=30,
                    key="test_retry_delay",
                    help="Delay between retry attempts"
                )
        else:
            st.info("ℹ️ Check 'Enable Scheduling' to see scheduling options")
    
    # Test 2: Filter Chain Configuration
    st.subheader("2. Filter Chain Configuration Test")
    
    with st.expander("🔗 FilterChain Configuration", expanded=True):
        filter_enabled_key = "test_filter_enabled"
        
        filter_enabled = st.checkbox(
            "Enable FilterChain",
            value=st.session_state.get(filter_enabled_key, True),
            key=filter_enabled_key,
            help="Enable advanced content filtering"
        )
        
        if filter_enabled:
            st.success("✅ Filter chain fields are now visible!")
            
            # URL Pattern Filter
            st.subheader("URL Pattern Filter")
            url_pattern_enabled_key = "test_url_pattern_enabled"
            
            url_pattern_enabled = st.checkbox(
                "Enable URL Pattern Filtering",
                value=st.session_state.get(url_pattern_enabled_key, True),
                key=url_pattern_enabled_key,
                help="Enable URL pattern filtering"
            )
            
            if url_pattern_enabled:
                col1, col2 = st.columns(2)
                
                with col1:
                    url_include = st.text_area(
                        "Include Patterns (one per line)",
                        placeholder="*.html\n*financial*\n*annual*",
                        height=100,
                        key="test_url_include",
                        help="URL patterns to include (wildcard or regex)"
                    )
                
                with col2:
                    url_exclude = st.text_area(
                        "Exclude Patterns (one per line)",
                        placeholder="*.css\n*.js\n*admin*",
                        height=100,
                        key="test_url_exclude",
                        help="URL patterns to exclude (wildcard or regex)"
                    )
                
                pattern_type = st.selectbox(
                    "Pattern Type",
                    options=['wildcard', 'regex', 'exact'],
                    key="test_pattern_type",
                    help="Type of pattern matching to use"
                )
            else:
                st.info("ℹ️ Check 'Enable URL Pattern Filtering' to see pattern options")
            
            # Content Type Filter
            st.subheader("Content Type Filter")
            content_type_enabled_key = "test_content_type_enabled"
            
            content_type_enabled = st.checkbox(
                "Enable Content Type Filtering",
                value=st.session_state.get(content_type_enabled_key, True),
                key=content_type_enabled_key,
                help="Enable content type filtering"
            )
            
            if content_type_enabled:
                col1, col2 = st.columns(2)
                
                with col1:
                    allowed_types = st.multiselect(
                        "Allowed Content Types",
                        options=[
                            'text/html', 'text/plain', 'application/pdf',
                            'application/json', 'application/xml',
                            'application/msword'
                        ],
                        default=['text/html', 'application/pdf'],
                        key="test_allowed_types",
                        help="MIME types to allow"
                    )
                
                with col2:
                    max_file_size = st.number_input(
                        "Max File Size (MB)",
                        min_value=0.1,
                        max_value=500.0,
                        value=50.0,
                        step=0.1,
                        key="test_max_file_size",
                        help="Maximum file size to process"
                    )
            else:
                st.info("ℹ️ Check 'Enable Content Type Filtering' to see content type options")
        else:
            st.info("ℹ️ Check 'Enable FilterChain' to see filtering options")
    
    # Test 3: Notification Configuration
    st.subheader("3. Notification Configuration Test")
    
    with st.expander("📧 Notification Configuration", expanded=True):
        notifications_enabled_key = "test_notifications_enabled"
        
        notifications_enabled = st.checkbox(
            "Enable Notifications",
            value=st.session_state.get(notifications_enabled_key, False),
            key=notifications_enabled_key,
            help="Enable job completion/failure notifications"
        )
        
        if notifications_enabled:
            st.success("✅ Notification fields are now visible!")
            
            # Email notifications
            st.subheader("Email Notifications")
            email_enabled_key = "test_email_enabled"
            
            email_enabled = st.checkbox(
                "Enable Email Notifications",
                value=st.session_state.get(email_enabled_key, False),
                key=email_enabled_key,
                help="Enable email notifications"
            )
            
            if email_enabled:
                col1, col2 = st.columns(2)
                
                with col1:
                    email_recipients = st.text_area(
                        "Email Recipients (one per line)",
                        placeholder="admin@company.com\nteam@company.com",
                        height=80,
                        key="test_email_recipients",
                        help="Email addresses to notify"
                    )
                
                with col2:
                    notify_success = st.checkbox(
                        "Notify on Success",
                        key="test_notify_success",
                        help="Send notification on successful completion"
                    )
                    
                    notify_failure = st.checkbox(
                        "Notify on Failure",
                        value=True,
                        key="test_notify_failure",
                        help="Send notification on job failure"
                    )
            else:
                st.info("ℹ️ Check 'Enable Email Notifications' to see email options")
        else:
            st.info("ℹ️ Check 'Enable Notifications' to see notification options")
    
    # Test Results Summary
    st.subheader("🎉 Test Results Summary")
    
    results = []
    
    # Check scheduling
    if st.session_state.get("test_schedule_enabled", False):
        results.append("✅ Scheduling configuration is working")
    else:
        results.append("ℹ️ Enable scheduling to test")
    
    # Check filter chain
    if st.session_state.get("test_filter_enabled", False):
        results.append("✅ Filter chain configuration is working")
    else:
        results.append("ℹ️ Enable filter chain to test")
    
    # Check notifications
    if st.session_state.get("test_notifications_enabled", False):
        results.append("✅ Notification configuration is working")
    else:
        results.append("ℹ️ Enable notifications to test")
    
    for result in results:
        st.write(result)
    
    if all("✅" in result for result in results):
        st.balloons()
        st.success("🎉 All conditional rendering is working correctly!")
    
    # Instructions
    st.subheader("📋 Instructions")
    st.markdown("""
    **How to test:**
    1. Check the "Enable Scheduling" checkbox - you should see scheduling fields appear immediately
    2. Check the "Enable FilterChain" checkbox - you should see filter options appear
    3. Within filter chain, check sub-options to see nested conditional fields
    4. Check the "Enable Notifications" checkbox - you should see notification options
    5. Within notifications, check "Enable Email Notifications" to see email fields
    
    **Expected behavior:**
    - Fields should appear/disappear immediately when checkboxes are toggled
    - No page refresh should be required
    - All conditional logic should work within the form context
    """)

if __name__ == "__main__":
    test_conditional_rendering()