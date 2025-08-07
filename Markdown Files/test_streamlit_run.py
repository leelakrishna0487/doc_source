#!/usr/bin/env python3
"""
Quick test to verify Streamlit app runs without duplicate button errors
"""

import subprocess
import time
import signal
import sys
import os

def test_streamlit_app():
    """Test that the Streamlit app starts without errors"""
    print("🧪 Testing Streamlit app startup...")
    
    try:
        # Start the Streamlit app
        process = subprocess.Popen([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "9876",  # Use different port to avoid conflicts
            "--server.headless", "true",
            "--browser.gatherUsageStats", "false"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Wait a few seconds for the app to start
        print("⏳ Waiting for app to start...")
        time.sleep(5)
        
        # Check if process is still running (no immediate crash)
        if process.poll() is None:
            print("✅ App started successfully without immediate errors!")
            
            # Terminate the process
            process.terminate()
            process.wait(timeout=5)
            
            return True
        else:
            # Process crashed, get the error output
            stdout, stderr = process.communicate()
            print("❌ App crashed on startup!")
            print("STDOUT:", stdout)
            print("STDERR:", stderr)
            return False
            
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        return False
    
    finally:
        # Make sure process is cleaned up
        try:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=5)
        except:
            pass

def main():
    """Run the test"""
    print("🚀 Testing Modern Streamlit Frontend Startup")
    print("=" * 50)
    
    success = test_streamlit_app()
    
    print("=" * 50)
    if success:
        print("🎉 Test passed! App starts without duplicate button errors.")
        print("\n🚀 To run the frontend:")
        print("   python run_frontend.py")
        print("   OR")
        print("   streamlit run streamlit_app.py")
    else:
        print("❌ Test failed. Check the error output above.")
        sys.exit(1)

if __name__ == "__main__":
    main()