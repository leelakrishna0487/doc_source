#!/usr/bin/env python3
"""
Run the Streamlit fixes test
"""

import subprocess
import sys
import os

def run_fixes_test():
    """Run the fixes test"""
    
    print("🔧 Starting Streamlit Fixes Test...")
    print("=" * 50)
    
    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    test_file = os.path.join(current_dir, "test_streamlit_fixes.py")
    
    try:
        # Run streamlit with the test file
        cmd = [sys.executable, "-m", "streamlit", "run", test_file, "--server.port", "8503"]
        
        print(f"Running command: {' '.join(cmd)}")
        print("\n🚀 Starting Streamlit fixes test server...")
        print("📱 Open your browser to: http://localhost:8503")
        print("🛑 Press Ctrl+C to stop the server")
        print("\nThis test will verify:")
        print("✅ NumberInput mixed numeric types fix")
        print("✅ Text area height requirements")
        print("✅ Form submit button requirements")
        print("=" * 50)
        
        # Run the command
        subprocess.run(cmd, cwd=current_dir)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Fixes test server stopped by user")
    except Exception as e:
        print(f"\n❌ Error running fixes test: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure Streamlit is installed: pip install streamlit")
        print("2. Make sure you're in the correct directory")
        print("3. Check that the test file exists")

if __name__ == "__main__":
    run_fixes_test()