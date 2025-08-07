#!/usr/bin/env python3
"""
Run the form button fix test
"""

import subprocess
import sys
import os

def run_button_fix_test():
    """Run the form button fix test"""
    
    print("🔧 Starting Form Button Fix Test...")
    print("=" * 50)
    
    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    test_file = os.path.join(current_dir, "test_form_button_fix.py")
    
    try:
        # Run streamlit with the test file
        cmd = [sys.executable, "-m", "streamlit", "run", test_file, "--server.port", "8510"]
        
        print(f"Running command: {' '.join(cmd)}")
        print("\n🚀 Starting button fix test server...")
        print("📱 Open your browser to: http://localhost:8510")
        print("🛑 Press Ctrl+C to stop the server")
        print("\nThis test verifies:")
        print("✅ No st.button() inside st.form() errors")
        print("✅ Form has proper submit button")
        print("✅ Checkboxes work as button replacements")
        print("✅ Auto-reset prevents repeated triggers")
        print("\nFixes applied:")
        print("🔧 Remove buttons → Remove checkboxes")
        print("🔧 Add Field buttons → Add Field checkboxes")
        print("🔧 Reset buttons → Reset checkboxes")
        print("🔧 All checkboxes auto-reset after action")
        print("=" * 50)
        
        # Run the command
        subprocess.run(cmd, cwd=current_dir)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Button fix test server stopped by user")
    except Exception as e:
        print(f"\n❌ Error running button fix test: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure Streamlit is installed: pip install streamlit")
        print("2. Make sure you're in the correct directory")
        print("3. Check that the test file exists")

if __name__ == "__main__":
    run_button_fix_test()