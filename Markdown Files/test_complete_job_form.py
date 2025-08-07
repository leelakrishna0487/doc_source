#!/usr/bin/env python3
"""
Complete test for job form with conditional rendering and output schema
"""

import streamlit as st
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.frontend.components.job_components import JobForm

def test_complete_job_form():
    """Test the complete job form with all features"""
    
    st.title("🔧 Complete Job Form Test")
    
    st.markdown("""
    This page tests the complete job configuration form including:
    - ✅ Conditional rendering fixes
    - ✅ New output schema configuration
    - ✅ All form sections working properly
    """)
    
    # Test the complete job form
    st.subheader("📋 Complete Job Configuration Form")
    
    # Create a form to test everything
    with st.form("complete_job_test_form"):
        st.markdown("**Test the complete job form below:**")
        
        # Initialize job form
        job_form = JobForm(job_data={}, key="test_job_form")
        
        # Render the complete form
        form_data = job_form.render()
        
        # Form submission
        col1, col2 = st.columns(2)
        
        with col1:
            submit_button = st.form_submit_button(
                "🧪 Test Form Submission",
                type="primary",
                use_container_width=True
            )
        
        with col2:
            preview_button = st.form_submit_button(
                "👁️ Preview Configuration",
                use_container_width=True
            )
        
        # Handle form submission
        if submit_button:
            st.success("✅ Form submitted successfully!")
            
            # Show form data summary
            st.subheader("📊 Form Data Summary")
            
            summary = {}
            
            # Basic info
            if form_data.get('job_name'):
                summary['Job Name'] = form_data['job_name']
            if form_data.get('job_type'):
                summary['Job Type'] = form_data['job_type']
            if form_data.get('urls'):
                urls = form_data['urls'].split('\n') if form_data['urls'] else []
                summary['URLs Count'] = len([url for url in urls if url.strip()])
            
            # Scheduling
            schedule = form_data.get('schedule', {})
            if schedule.get('enabled'):
                summary['Scheduling'] = f"Enabled - {schedule.get('frequency', 'Unknown')} frequency"
            else:
                summary['Scheduling'] = "Disabled"
            
            # Output Schema
            output_schema = form_data.get('output_schema', {})
            if output_schema.get('enabled'):
                fields_count = len(output_schema.get('fields', []))
                summary['Output Schema'] = f"Enabled - {fields_count} fields defined"
            else:
                summary['Output Schema'] = "Disabled (will use default extraction)"
            
            # Filter Chain
            filter_chain = form_data.get('filter_chain', {})
            if filter_chain.get('enabled'):
                filters = []
                if filter_chain.get('url_pattern_enabled'):
                    filters.append("URL Patterns")
                if filter_chain.get('content_type_enabled'):
                    filters.append("Content Types")
                if filter_chain.get('relevance_enabled'):
                    filters.append("Relevance")
                summary['Filter Chain'] = f"Enabled - {', '.join(filters) if filters else 'No filters'}"
            else:
                summary['Filter Chain'] = "Disabled"
            
            # Notifications
            notifications = form_data.get('notifications', {})
            if notifications.get('enabled'):
                notif_types = []
                if notifications.get('email_enabled'):
                    notif_types.append("Email")
                summary['Notifications'] = f"Enabled - {', '.join(notif_types) if notif_types else 'No types'}"
            else:
                summary['Notifications'] = "Disabled"
            
            # Display summary
            for key, value in summary.items():
                st.write(f"**{key}:** {value}")
        
        if preview_button:
            st.subheader("🔍 Configuration Preview")
            
            # Show the complete form data
            with st.expander("Complete Form Data", expanded=True):
                st.json(form_data)
    
    # Test Results and Instructions
    st.subheader("🧪 Test Instructions")
    
    st.markdown("""
    **How to test the conditional rendering:**
    
    1. **Scheduling Configuration:**
       - Expand the "⏰ Scheduling Configuration" section
       - Check "Enable Scheduling" → You should see frequency, time, timezone fields appear immediately
       - Try different frequencies → Frequency-specific fields should appear (weekly = days, monthly = day of month, etc.)
    
    2. **Output Schema Configuration:**
       - Expand the "📝 Output Schema Configuration" section  
       - Check "Enable Custom Output Schema" → You should see schema definition fields appear
       - Try adding/removing fields using the buttons
       - The schema preview should update automatically
    
    3. **FilterChain Configuration:**
       - Expand the "🔗 FilterChain Configuration" section
       - Check "Enable FilterChain" → You should see filter options appear
       - Try enabling different filter types → Sub-sections should appear
    
    4. **Notification Configuration:**
       - Expand the "📧 Notification Configuration" section
       - Check "Enable Notifications" → You should see notification options appear
       - Check "Enable Email Notifications" → You should see email fields appear
    
    **Expected Behavior:**
    - ✅ All fields should appear/disappear immediately when checkboxes are toggled
    - ✅ No page refresh should be required
    - ✅ All conditional logic should work within the form
    - ✅ Form submission should capture all data correctly
    """)
    
    # Feature Status
    st.subheader("🎯 Feature Status")
    
    features = [
        ("✅ Basic Job Information", "Job name, type, URLs, description"),
        ("✅ Scheduling Configuration", "Frequency, time, timezone, retry settings"),
        ("✅ Crawling Configuration", "Depth, URLs, strategy, timeouts"),
        ("✅ Output Schema Configuration", "Custom field definitions, examples, validation"),
        ("✅ FilterChain Configuration", "URL patterns, content types, relevance filtering"),
        ("✅ Notification Configuration", "Email notifications, success/failure alerts"),
        ("✅ Advanced Settings", "Concurrency, retention, result saving"),
        ("✅ Conditional Rendering", "Immediate field visibility updates"),
        ("✅ Form Validation", "Required fields, data types, constraints"),
        ("✅ Session State Management", "Persistent field values, user experience")
    ]
    
    for feature, description in features:
        st.write(f"{feature}: {description}")
    
    # Troubleshooting
    st.subheader("🔧 Troubleshooting")
    
    st.markdown("""
    **If conditional rendering is not working:**
    - Make sure you're checking the checkboxes (not just clicking the labels)
    - Try refreshing the page and testing again
    - Check the browser console for any JavaScript errors
    
    **If output schema is not appearing:**
    - Make sure you've checked "Enable Custom Output Schema"
    - Try adding a field and see if the preview updates
    - Check that field names are in snake_case format
    
    **If form submission fails:**
    - Make sure required fields are filled (job name, URLs)
    - Check that URLs are in valid format (http:// or https://)
    - Verify that numeric fields have valid values
    """)

if __name__ == "__main__":
    test_complete_job_form()