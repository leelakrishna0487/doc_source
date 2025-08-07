#!/usr/bin/env python3
"""
Run the conditional rendering test
"""

import subprocess
import sys
import os

def run_conditional_test():
    """Run the conditional rendering test"""
    
    print("🔄 Starting Conditional Rendering Test...")
    print("=" * 50)
    
    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    test_file = os.path.join(current_dir, "test_conditional_rendering.py")
    
    try:
        # Run streamlit with the test file
        cmd = [sys.executable, "-m", "streamlit", "run", test_file, "--server.port", "8504"]
        
        print(f"Running command: {' '.join(cmd)}")
        print("\n🚀 Starting conditional rendering test server...")
        print("📱 Open your browser to: http://localhost:8504")
        print("🛑 Press Ctrl+C to stop the server")
        print("\nThis test will verify:")
        print("✅ Scheduling configuration conditional fields")
        print("✅ Filter chain configuration conditional fields")
        print("✅ Notification configuration conditional fields")
        print("✅ Nested conditional rendering")
        print("✅ Immediate field visibility updates")
        print("=" * 50)
        
        # Run the command
        subprocess.run(cmd, cwd=current_dir)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Conditional rendering test server stopped by user")
    except Exception as e:
        print(f"\n❌ Error running conditional test: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure Streamlit is installed: pip install streamlit")
        print("2. Make sure you're in the correct directory")
        print("3. Check that the test file exists")

if __name__ == "__main__":
    run_conditional_test()