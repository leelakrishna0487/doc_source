#!/usr/bin/env python3
"""
Run the complete job form test
"""

import subprocess
import sys
import os

def run_complete_test():
    """Run the complete job form test"""
    
    print("🔧 Starting Complete Job Form Test...")
    print("=" * 60)
    
    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    test_file = os.path.join(current_dir, "test_complete_job_form.py")
    
    try:
        # Run streamlit with the test file
        cmd = [sys.executable, "-m", "streamlit", "run", test_file, "--server.port", "8505"]
        
        print(f"Running command: {' '.join(cmd)}")
        print("\n🚀 Starting complete job form test server...")
        print("📱 Open your browser to: http://localhost:8505")
        print("🛑 Press Ctrl+C to stop the server")
        print("\nThis test includes:")
        print("✅ Complete job configuration form")
        print("✅ Conditional rendering fixes")
        print("✅ New output schema configuration")
        print("✅ All form sections and features")
        print("✅ Form submission and validation")
        print("✅ Configuration preview")
        print("\nFeatures to test:")
        print("📅 Scheduling with calendar and time pickers")
        print("📝 Output schema with field definitions")
        print("🔗 Filter chain with multiple options")
        print("📧 Notification configuration")
        print("⚙️ Advanced settings")
        print("=" * 60)
        
        # Run the command
        subprocess.run(cmd, cwd=current_dir)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Complete job form test server stopped by user")
    except Exception as e:
        print(f"\n❌ Error running complete test: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure Streamlit is installed: pip install streamlit")
        print("2. Make sure you're in the correct directory")
        print("3. Check that the test file exists")
        print("4. Verify all dependencies are installed")

if __name__ == "__main__":
    run_complete_test()