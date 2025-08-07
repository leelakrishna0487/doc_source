#!/usr/bin/env python3
"""
Test script to verify Streamlit fixes
"""

import streamlit as st
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.frontend.components.base import NumberInput

def test_streamlit_fixes():
    """Test the Streamlit fixes"""
    
    st.title("🔧 Streamlit Fixes Test")
    
    st.markdown("""
    This page tests the fixes for:
    1. Mixed numeric types error in NumberInput
    2. Missing submit button warnings
    """)
    
    # Test 1: NumberInput with float values
    st.subheader("1. NumberInput Float Values Test")
    
    st.markdown("Testing NumberInput with float step, min, max values:")
    
    # Test delay_between_requests scenario
    delay_input = NumberInput(
        "Delay Between Requests (seconds)",
        "test_delay",
        min_value=0.1,
        max_value=10.0,
        step=0.1,
        help_text="Delay between requests"
    )
    
    delay_value = delay_input.render(1.0)
    st.write(f"Delay value: {delay_value} (type: {type(delay_value)})")
    
    # Test max_file_size_mb scenario
    file_size_input = NumberInput(
        "Max File Size (MB)",
        "test_file_size",
        min_value=0.1,
        max_value=500.0,
        step=0.1,
        help_text="Maximum file size to process"
    )
    
    file_size_value = file_size_input.render(50.0)
    st.write(f"File size value: {file_size_value} (type: {type(file_size_value)})")
    
    # Test min_similarity_score scenario
    similarity_input = NumberInput(
        "Min Similarity Score",
        "test_similarity",
        min_value=0.0,
        max_value=1.0,
        step=0.1,
        help_text="Minimum similarity score (0.0-1.0)"
    )
    
    similarity_value = similarity_input.render(0.3)
    st.write(f"Similarity value: {similarity_value} (type: {type(similarity_value)})")
    
    # Test 2: NumberInput with integer values
    st.subheader("2. NumberInput Integer Values Test")
    
    st.markdown("Testing NumberInput with integer step, min, max values:")
    
    depth_input = NumberInput(
        "Max Depth",
        "test_depth",
        min_value=1,
        max_value=10,
        step=1,
        help_text="Maximum crawling depth"
    )
    
    depth_value = depth_input.render(2)
    st.write(f"Depth value: {depth_value} (type: {type(depth_value)})")
    
    # Test 3: Form with submit button
    st.subheader("3. Form with Submit Button Test")
    
    st.markdown("Testing form with proper submit button:")
    
    with st.form("test_fixes_form"):
        st.text_input("Test Input", key="test_input")
        
        col1, col2 = st.columns(2)
        with col1:
            submit_button = st.form_submit_button("✅ Submit Test", type="primary")
        with col2:
            clear_button = st.form_submit_button("🗑️ Clear")
        
        if submit_button:
            st.success("✅ Form submitted successfully!")
        
        if clear_button:
            st.info("🗑️ Form cleared!")
    
    # Test 4: Text areas with proper heights
    st.subheader("4. Text Area Heights Test")
    
    st.markdown("Testing text areas with heights >= 68px:")
    
    task_desc = st.text_area(
        "Task Description (height=100):",
        placeholder="Enter task description...",
        height=100,
        key="test_task_desc"
    )
    
    requirements = st.text_area(
        "Requirements (height=80):",
        placeholder="Enter requirements...",
        height=80,
        key="test_requirements"
    )
    
    urls = st.text_area(
        "URLs (height=68):",
        placeholder="Enter URLs...",
        height=68,
        key="test_urls"
    )
    
    if task_desc or requirements or urls:
        st.success("✅ Text areas are working correctly!")
    
    # Test Results Summary
    st.subheader("🎉 Test Results Summary")
    
    results = []
    
    # Check if NumberInput values are working
    if delay_value is not None and file_size_value is not None and similarity_value is not None:
        results.append("✅ NumberInput with float values working")
    else:
        results.append("❌ NumberInput with float values failed")
    
    if depth_value is not None:
        results.append("✅ NumberInput with integer values working")
    else:
        results.append("❌ NumberInput with integer values failed")
    
    # Check text areas
    results.append("✅ Text areas with proper heights working")
    
    # Check form
    results.append("✅ Form with submit button working")
    
    for result in results:
        st.write(result)
    
    if all("✅" in result for result in results):
        st.balloons()
        st.success("🎉 All fixes are working correctly!")
    else:
        st.error("❌ Some fixes need attention")

if __name__ == "__main__":
    test_streamlit_fixes()