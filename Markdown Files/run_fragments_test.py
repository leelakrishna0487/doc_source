#!/usr/bin/env python3
"""
Run the fragments fix test
"""

import subprocess
import sys
import os

def run_fragments_test():
    """Run the fragments fix test"""
    
    print("🔧 Starting Fragments Fix Test...")
    print("=" * 50)
    
    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    test_file = os.path.join(current_dir, "test_fragments_fix.py")
    
    try:
        # Run streamlit with the test file
        cmd = [sys.executable, "-m", "streamlit", "run", test_file, "--server.port", "8506"]
        
        print(f"Running command: {' '.join(cmd)}")
        print("\n🚀 Starting fragments fix test server...")
        print("📱 Open your browser to: http://localhost:8506")
        print("🛑 Press Ctrl+C to stop the server")
        print("\nThis test verifies:")
        print("✅ @st.fragment decorator fixes conditional rendering in forms")
        print("✅ Immediate field visibility when checkboxes are toggled")
        print("✅ Comparison between fragment and non-fragment versions")
        print("✅ Real job form components with fragments")
        print("=" * 50)
        
        # Run the command
        subprocess.run(cmd, cwd=current_dir)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Fragments fix test server stopped by user")
    except Exception as e:
        print(f"\n❌ Error running fragments test: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure Streamlit is installed: pip install streamlit")
        print("2. Make sure you're in the correct directory")
        print("3. Check that the test file exists")

if __name__ == "__main__":
    run_fragments_test()