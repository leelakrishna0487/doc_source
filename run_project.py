#!/usr/bin/env python3
"""
Simple script to run the Document Sourcing Platform without external dependencies
"""
import os
import sys
import subprocess
import time
from pathlib import Path

def run_backend():
    """Run the backend server"""
    print("🚀 Starting backend server...")
    
    # Set environment variables for embedded mode
    os.environ['MONGODB_URL'] = 'sqlite:///./app.db'  # Use SQLite instead
    os.environ['CHROMADB_PERSIST_DIRECTORY'] = './data/chromadb'
    os.environ['ENABLE_EMBEDDINGS'] = 'false'  # Disable embeddings for now
    
    try:
        # Start the FastAPI server
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Backend failed to start: {e}")
        return False
    
    return True

def run_frontend():
    """Run the frontend development server"""
    print("🚀 Starting frontend server...")
    
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ Frontend directory not found")
        return False
    
    try:
        # Start the Vite development server
        subprocess.run([
            "npm", "run", "dev"
        ], cwd=frontend_dir, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Frontend failed to start: {e}")
        return False
    
    return True

def main():
    """Main function"""
    print("🎯 Document Sourcing Platform - Quick Start")
    print("=" * 50)
    
    choice = input("What do you want to run?\n1. Backend only\n2. Frontend only\n3. Both\nChoice (1-3): ")
    
    if choice == "1":
        run_backend()
    elif choice == "2":
        run_frontend()
    elif choice == "3":
        print("Starting both servers...")
        print("Note: Run backend first, then frontend in separate terminal")
        run_backend()
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()