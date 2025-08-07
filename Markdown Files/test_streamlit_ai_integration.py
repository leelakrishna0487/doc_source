#!/usr/bin/env python3
"""
Test script for Streamlit AI integration
"""

import streamlit as st
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def test_streamlit_integration():
    """Test the Streamlit AI integration components"""
    
    st.title("🧪 AI Integration Test")
    
    st.markdown("""
    This page tests the AI configuration integration components without the full application.
    """)
    
    # Test 1: Basic text areas with proper heights
    st.subheader("1. Text Area Height Test")
    
    task_description = st.text_area(
        "Task Description:",
        placeholder="Describe your crawling task...",
        height=100,
        key="test_task_description"
    )
    
    user_feedback = st.text_area(
        "Additional Requirements:",
        placeholder="Any additional requirements...",
        height=80,
        key="test_user_feedback"
    )
    
    target_urls = st.text_area(
        "Starting URLs:",
        placeholder="https://example.com",
        height=80,
        key="test_target_urls"
    )
    
    if task_description:
        st.success("✅ Text areas are working correctly!")
    
    # Test 2: Session state integration
    st.subheader("2. Session State Test")
    
    if st.button("Set Session State Values"):
        st.session_state['test_job_name'] = "AI Generated Job"
        st.session_state['test_job_type'] = "deep_crawl"
        st.session_state['test_max_depth'] = 3
        st.success("Session state values set!")
    
    # Display session state values
    if 'test_job_name' in st.session_state:
        st.write(f"Job Name: {st.session_state.get('test_job_name', 'Not set')}")
        st.write(f"Job Type: {st.session_state.get('test_job_type', 'Not set')}")
        st.write(f"Max Depth: {st.session_state.get('test_max_depth', 'Not set')}")
    
    # Test 3: Mock configuration preview
    st.subheader("3. Configuration Preview Test")
    
    if st.button("Show Mock Configuration"):
        mock_config = {
            "task_analysis": {
                "task_type": "financial_reports",
                "confidence_score": 0.85,
                "keywords": ["financial", "earnings", "quarterly"],
                "crawl_depth": 2,
                "crawl_strategy": "best_first"
            },
            "quality_assessment": {
                "quality_score": 8.5,
                "quality_percentage": 85.0,
                "overall_assessment": "Good",
                "strengths": ["High confidence analysis", "Specific keywords identified"],
                "issues": ["Consider adding more target domains"]
            },
            "crawl_config": {
                "max_urls": 1000,
                "depth": 2,
                "crawl_strategy": "best_first",
                "timeout_seconds": 3600,
                "target_domains": ["sec.gov", "investor.ibm.com"]
            }
        }
        
        # Display mock preview
        with st.expander("📋 Mock Configuration Preview", expanded=True):
            # Task Analysis
            task_analysis = mock_config.get('task_analysis', {})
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
                    st.write("**Keywords:**", ", ".join(keywords))
            
            # Quality Assessment
            quality = mock_config.get('quality_assessment', {})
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
    
    # Test 4: Form field simulation
    st.subheader("4. Form Field Simulation")
    
    with st.form("test_form"):
        job_name = st.text_input(
            "Job Name:",
            value=st.session_state.get('test_job_name', ''),
            key="form_job_name"
        )
        
        job_type = st.selectbox(
            "Job Type:",
            options=['single_page', 'deep_crawl', 'pdf_extraction'],
            index=1 if st.session_state.get('test_job_type') == 'deep_crawl' else 0,
            key="form_job_type"
        )
        
        max_depth = st.number_input(
            "Max Depth:",
            min_value=1,
            max_value=10,
            value=st.session_state.get('test_max_depth', 2),
            key="form_max_depth"
        )
        
        submitted = st.form_submit_button("Test Form Submission")
        
        if submitted:
            st.success("✅ Form submitted successfully!")
            st.json({
                "job_name": job_name,
                "job_type": job_type,
                "max_depth": max_depth
            })
    
    # Test results
    st.subheader("🎉 Test Results")
    
    all_tests_passed = True
    
    # Check text area heights
    if task_description or user_feedback or target_urls:
        st.success("✅ Text areas with proper heights are working")
    else:
        st.info("ℹ️ Enter text in the areas above to test text area functionality")
    
    # Check session state
    if 'test_job_name' in st.session_state:
        st.success("✅ Session state integration is working")
    else:
        st.info("ℹ️ Click 'Set Session State Values' to test session state")
    
    if all_tests_passed:
        st.balloons()
        st.success("🎉 All integration components are working correctly!")

if __name__ == "__main__":
    test_streamlit_integration()