#!/usr/bin/env python3
"""
Test fragments fix for conditional rendering in forms
"""

import streamlit as st
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def test_fragments_fix():
    """Test the fragments fix for conditional rendering"""
    
    st.title("🔧 Fragments Fix Test")
    
    st.markdown("""
    This test verifies that `@st.fragment` decorator fixes conditional rendering within forms.
    
    **The Problem**: Streamlit forms don't automatically rerun when widget values change, 
    so conditional fields don't appear when checkboxes are toggled.
    
    **The Solution**: Using `@st.fragment` decorator makes sections reactive even within forms.
    """)
    
    # Test 1: Fragment-based conditional rendering within a form
    st.subheader("1. Fragment-Based Conditional Rendering in Form")
    
    with st.form("fragment_test_form"):
        st.markdown("**This form uses fragments for conditional rendering:**")
        
        # Basic form fields
        job_name = st.text_input("Job Name", value="Test Job")
        
        # Fragment-based conditional section
        @st.fragment
        def render_conditional_section():
            with st.expander("⏰ Test Conditional Section", expanded=True):
                # Enable checkbox
                enabled = st.checkbox(
                    "Enable Advanced Options",
                    key="fragment_test_enabled",
                    help="Toggle to show/hide advanced options"
                )
                
                if enabled:
                    st.success("✅ Advanced options are now visible!")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        frequency = st.selectbox(
                            "Frequency",
                            options=['daily', 'weekly', 'monthly'],
                            key="fragment_test_frequency"
                        )
                    
                    with col2:
                        priority = st.selectbox(
                            "Priority",
                            options=['low', 'normal', 'high'],
                            key="fragment_test_priority"
                        )
                    
                    # Nested conditional
                    if frequency == 'weekly':
                        days = st.multiselect(
                            "Days of Week",
                            options=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
                            default=['Monday'],
                            key="fragment_test_days"
                        )
                        return {"enabled": True, "frequency": frequency, "priority": priority, "days": days}
                    else:
                        return {"enabled": True, "frequency": frequency, "priority": priority}
                else:
                    st.info("ℹ️ Check 'Enable Advanced Options' to see more fields")
                    return {"enabled": False}
        
        # Render the fragment
        conditional_data = render_conditional_section()
        
        # Form submission
        submitted = st.form_submit_button("🧪 Test Form Submission")
        
        if submitted:
            st.success("✅ Form submitted successfully!")
            st.write("**Form Data:**")
            st.write(f"Job Name: {job_name}")
            st.write(f"Conditional Data: {conditional_data}")
    
    # Test 2: Compare with non-fragment version
    st.subheader("2. Comparison: Non-Fragment Version (Broken)")
    
    with st.form("non_fragment_test_form"):
        st.markdown("**This form does NOT use fragments (should not work):**")
        
        job_name_2 = st.text_input("Job Name", value="Test Job 2", key="non_fragment_job_name")
        
        with st.expander("⏰ Non-Fragment Conditional Section", expanded=True):
            # Enable checkbox (without fragment)
            enabled_2 = st.checkbox(
                "Enable Advanced Options (Non-Fragment)",
                key="non_fragment_test_enabled",
                help="This should NOT show fields immediately"
            )
            
            if enabled_2:
                st.success("✅ This should only appear after form submission!")
                
                frequency_2 = st.selectbox(
                    "Frequency (Non-Fragment)",
                    options=['daily', 'weekly', 'monthly'],
                    key="non_fragment_test_frequency"
                )
            else:
                st.info("ℹ️ This checkbox won't show fields until form is submitted")
        
        submitted_2 = st.form_submit_button("🧪 Test Non-Fragment Form")
        
        if submitted_2:
            st.success("✅ Non-fragment form submitted!")
            st.write(f"Job Name: {job_name_2}")
            st.write(f"Enabled: {enabled_2}")
    
    # Test 3: Real job form components test
    st.subheader("3. Real Job Form Components Test")
    
    try:
        from app.frontend.components.job_components import JobForm
        
        st.markdown("**Testing the actual JobForm with fragments:**")
        
        with st.form("real_job_form_test"):
            # Create a minimal job form instance
            job_form = JobForm(job_data={}, key="real_test_job_form")
            
            # Test just the scheduling section
            st.markdown("**Scheduling Configuration (with fragments):**")
            schedule_data = job_form._render_schedule_config()
            
            submitted_3 = st.form_submit_button("🧪 Test Real Job Form")
            
            if submitted_3:
                st.success("✅ Real job form submitted!")
                st.write(f"Schedule Data: {schedule_data}")
    
    except ImportError as e:
        st.error(f"Could not import JobForm: {e}")
        st.info("Make sure you're running this from the project root directory")
    
    # Instructions
    st.subheader("📋 Test Instructions")
    
    st.markdown("""
    **How to test:**
    
    1. **Fragment Version (Should Work):**
       - Check "Enable Advanced Options" in the first form
       - You should see frequency and priority fields appear immediately
       - Try changing frequency to "weekly" - days selector should appear
       - Submit the form to see all data captured
    
    2. **Non-Fragment Version (Should NOT Work):**
       - Check "Enable Advanced Options (Non-Fragment)" in the second form
       - Fields should NOT appear immediately
       - Only after submitting the form should you see the conditional content
    
    3. **Real Job Form (Should Work with Fragments):**
       - Check "Enable Scheduling" in the third form
       - You should see scheduling fields appear immediately
       - This tests the actual job form components
    
    **Expected Results:**
    - ✅ Fragment version: Immediate field visibility
    - ❌ Non-fragment version: No immediate field visibility
    - ✅ Real job form: Immediate field visibility with fragments
    """)
    
    # Status
    st.subheader("🎯 Fix Status")
    
    st.markdown("""
    **Fragment Decorator Benefits:**
    - ✅ Enables conditional rendering within forms
    - ✅ Maintains form context and submission
    - ✅ No need to restructure existing form logic
    - ✅ Works with nested conditional logic
    - ✅ Preserves session state management
    
    **Implementation:**
    ```python
    @st.fragment
    def _render_schedule_config(self):
        # Conditional rendering works here even in forms
        enabled = st.checkbox("Enable Scheduling", ...)
        if enabled:
            # These fields appear immediately
            frequency = st.selectbox("Frequency", ...)
    ```
    """)

if __name__ == "__main__":
    test_fragments_fix()