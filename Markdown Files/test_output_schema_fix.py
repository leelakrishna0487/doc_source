#!/usr/bin/env python3
"""
Test script to verify the output schema configuration is working properly
"""

import streamlit as st
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.frontend.components.job_components import JobForm

def test_output_schema():
    """Test the output schema configuration"""
    st.title("🧪 Output Schema Configuration Test")
    
    st.markdown("""
    This test verifies that the Output Schema Configuration section is working properly
    and appears under the correct expander.
    """)
    
    # Create a job form
    job_data = {}
    form = JobForm(job_data, key="test_form")
    
    # Test just the output schema configuration
    st.subheader("Testing Output Schema Configuration")
    
    try:
        schema_config = form._render_output_schema_config()
        st.success("✅ Output Schema Configuration rendered successfully!")
        
        # Show the returned configuration
        st.subheader("Returned Configuration:")
        st.json(schema_config)
        
    except Exception as e:
        st.error(f"❌ Error rendering Output Schema Configuration: {str(e)}")
        st.exception(e)

if __name__ == "__main__":
    test_output_schema()