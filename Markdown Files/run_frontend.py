#!/usr/bin/env python3
"""
Script to run the modern Streamlit frontend for the AI Document Sourcing System
"""

import subprocess
import sys
import os

def main():
    """Run the Streamlit frontend"""
    print("🚀 Starting AI Document Sourcing System - Modern Frontend")
    print("=" * 60)
    
    # Check if streamlit is installed
    try:
        import streamlit
        print(f"✅ Streamlit {streamlit.__version__} found")
    except ImportError:
        print("❌ Streamlit not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit"])
        print("✅ Streamlit installed")
    
    # Check if other dependencies are available
    try:
        import plotly
        import pandas
        print("✅ Additional dependencies found")
    except ImportError:
        print("❌ Missing dependencies. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed")
    
    # Run the Streamlit app
    print("\n🌐 Starting web interface...")
    print("📍 URL: http://localhost:8501")
    print("🛑 Press Ctrl+C to stop")
    print("=" * 60)
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down frontend...")
        print("Thank you for using AI Document Sourcing System!")

if __name__ == "__main__":
    main()