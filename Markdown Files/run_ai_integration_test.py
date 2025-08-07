#!/usr/bin/env python3
"""
Run the AI integration test in Streamlit
"""

import subprocess
import sys
import os

def run_test():
    """Run the AI integration test"""
    
    print("🧪 Starting AI Integration Test...")
    print("=" * 50)
    
    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    test_file = os.path.join(current_dir, "test_streamlit_ai_integration.py")
    
    try:
        # Run streamlit with the test file
        cmd = [sys.executable, "-m", "streamlit", "run", test_file, "--server.port", "8502"]
        
        print(f"Running command: {' '.join(cmd)}")
        print("\n🚀 Starting Streamlit test server...")
        print("📱 Open your browser to: http://localhost:8502")
        print("🛑 Press Ctrl+C to stop the server")
        print("=" * 50)
        
        # Run the command
        subprocess.run(cmd, cwd=current_dir)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Test server stopped by user")
    except Exception as e:
        print(f"\n❌ Error running test: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure Streamlit is installed: pip install streamlit")
        print("2. Make sure you're in the correct directory")
        print("3. Check that the test file exists")

if __name__ == "__main__":
    run_test()