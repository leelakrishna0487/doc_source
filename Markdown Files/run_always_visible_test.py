#!/usr/bin/env python3
"""
Run the always visible fields test
"""

import subprocess
import sys
import os

def run_always_visible_test():
    """Run the always visible fields test"""
    
    print("👁️ Starting Always Visible Fields Test...")
    print("=" * 50)
    
    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    test_file = os.path.join(current_dir, "test_always_visible_fields.py")
    
    try:
        # Run streamlit with the test file
        cmd = [sys.executable, "-m", "streamlit", "run", test_file, "--server.port", "8507"]
        
        print(f"Running command: {' '.join(cmd)}")
        print("\n🚀 Starting always visible fields test server...")
        print("📱 Open your browser to: http://localhost:8507")
        print("🛑 Press Ctrl+C to stop the server")
        print("\nThis test verifies:")
        print("✅ All configuration fields are visible by default")
        print("✅ No conditional rendering issues")
        print("✅ Fields are disabled (not hidden) when sections are off")
        print("✅ Professional user experience")
        print("✅ Easy configuration without hidden fields")
        print("=" * 50)
        
        # Run the command
        subprocess.run(cmd, cwd=current_dir)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Always visible fields test server stopped by user")
    except Exception as e:
        print(f"\n❌ Error running always visible test: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure Streamlit is installed: pip install streamlit")
        print("2. Make sure you're in the correct directory")
        print("3. Check that the test file exists")

if __name__ == "__main__":
    run_always_visible_test()