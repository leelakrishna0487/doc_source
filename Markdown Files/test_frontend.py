#!/usr/bin/env python3
"""
Test script to verify the modern frontend components work correctly
"""

import sys
import os

def test_imports():
    """Test that all frontend components can be imported"""
    print("🧪 Testing frontend imports...")
    
    try:
        # Test base components
        from app.frontend.components.base import (
            BaseComponent, Card, StatusBadge, PriorityBadge, 
            TextInput, SelectBox, CheckBox
        )
        print("✅ Base components imported successfully")
        
        # Test job components
        from app.frontend.components.job_components import (
            JobCard, JobForm, JobFilters, JobStats
        )
        print("✅ Job components imported successfully")
        
        # Test pages
        from app.frontend.pages.jobs_dashboard import JobsDashboard
        from app.frontend.pages.create_job import CreateJobPage
        from app.frontend.pages.job_details import JobDetailsPage
        print("✅ Page components imported successfully")
        
        # Test main app
        from app.frontend.main import ModernFrontendApp
        print("✅ Main application imported successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {str(e)}")
        return False

def test_component_creation():
    """Test that components can be created"""
    print("\n🧪 Testing component creation...")
    
    try:
        from app.frontend.components.base import StatusBadge, PriorityBadge, Card
        
        # Test status badge
        status_badge = StatusBadge("running")
        print("✅ StatusBadge created successfully")
        
        # Test priority badge
        priority_badge = PriorityBadge("high")
        print("✅ PriorityBadge created successfully")
        
        # Test card
        card = Card("Test Card", "Test subtitle")
        print("✅ Card created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Component creation failed: {str(e)}")
        return False

def test_app_creation():
    """Test that the main app can be created"""
    print("\n🧪 Testing app creation...")
    
    try:
        from app.frontend.main import ModernFrontendApp
        
        # Create app instance
        app = ModernFrontendApp()
        print("✅ ModernFrontendApp created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ App creation failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing Modern Streamlit Frontend")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_component_creation,
        test_app_creation
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Frontend is ready to use.")
        print("\n🚀 To run the frontend:")
        print("   python run_frontend.py")
        print("   OR")
        print("   streamlit run streamlit_app.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()