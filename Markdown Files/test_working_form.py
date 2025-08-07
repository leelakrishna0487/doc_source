#!/usr/bin/env python3
"""
Working form test without duplicate keys
"""

import streamlit as st
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def test_working_form():
    """Test a working form without duplicate keys"""
    
    st.title("✅ Working Form Test")
    
    st.markdown("""
    This is a simple working form to test that the basic functionality works 
    without the duplicate key errors.
    """)
    
    # Simple working form
    with st.form("working_test_form"):
        st.markdown("**Simple Job Configuration Test:**")
        
        # Basic fields
        job_name = st.text_input("Job Name", value="Test Job")
        job_type = st.selectbox("Job Type", options=['deep_crawl', 'single_page', 'pdf_extraction'])
        urls = st.text_area("URLs (one per line)", height=100, placeholder="https://example.com")
        
        # Scheduling section
        st.subheader("⏰ Scheduling")
        schedule_enabled = st.checkbox("Enable Scheduling", value=True)
        
        if schedule_enabled:
            col1, col2 = st.columns(2)
            
            with col1:
                frequency = st.selectbox("Frequency", options=['daily', 'weekly', 'monthly'])
            
            with col2:
                start_time = st.time_input("Start Time")
            
            if frequency == 'weekly':
                days = st.multiselect("Days of Week", 
                                    options=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
                                    default=['Monday'])
        
        # Output Schema section
        st.subheader("📝 Output Schema")
        schema_enabled = st.checkbox("Enable Custom Schema", value=True)
        
        if schema_enabled:
            schema_name = st.text_input("Schema Name", value="custom_schema")
            output_format = st.selectbox("Output Format", options=['json', 'csv', 'xml'])
        
        # Submit button
        submitted = st.form_submit_button("🧪 Test Form", type="primary")
        
        if submitted:
            st.success("✅ Form submitted successfully!")
            
            result = {
                "job_name": job_name,
                "job_type": job_type,
                "urls": urls.split('\n') if urls else [],
                "schedule": {
                    "enabled": schedule_enabled,
                    "frequency": frequency if schedule_enabled else None,
                    "start_time": str(start_time) if schedule_enabled else None,
                    "days": days if schedule_enabled and frequency == 'weekly' else None
                },
                "schema": {
                    "enabled": schema_enabled,
                    "name": schema_name if schema_enabled else None,
                    "format": output_format if schema_enabled else None
                }
            }
            
            st.json(result)
    
    # Instructions
    st.subheader("📋 What This Tests")
    
    st.markdown("""
    **This form tests:**
    - ✅ Basic form fields without duplicate keys
    - ✅ Conditional rendering that works
    - ✅ Proper form submission
    - ✅ No Streamlit errors
    
    **Expected behavior:**
    - When you check "Enable Scheduling", frequency and time fields should appear
    - When you select "weekly" frequency, days selector should appear
    - When you check "Enable Custom Schema", schema fields should appear
    - Form submission should work without errors
    
    **If this works, the issue is in the JobForm component structure.**
    """)

if __name__ == "__main__":
    test_working_form()