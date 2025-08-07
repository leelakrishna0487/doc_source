#!/usr/bin/env python3
"""
Script to restart the backend server
"""
import os
import signal
import subprocess
import time
import sys

def restart_backend():
    """Restart the backend server"""
    print("🔄 Restarting backend server...")
    
    # Kill existing backend processes
    try:
        # Find and kill existing processes
        result = subprocess.run(['pgrep', '-f', 'start_backend.py'], capture_output=True, text=True)
        if result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            for pid in pids:
                if pid:
                    print(f"Killing process {pid}")
                    os.kill(int(pid), signal.SIGTERM)
            
            # Wait for processes to terminate
            time.sleep(2)
    except Exception as e:
        print(f"Note: {e}")
    
    # Start new backend process
    try:
        print("Starting new backend server...")
        process = subprocess.Popen(['python', 'start_backend.py'], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
        
        # Wait a moment for startup
        time.sleep(3)
        
        # Check if process is still running
        if process.poll() is None:
            print("✅ Backend server started successfully")
            print(f"Process ID: {process.pid}")
            return True
        else:
            stdout, stderr = process.communicate()
            print(f"❌ Backend server failed to start")
            print(f"stdout: {stdout.decode()}")
            print(f"stderr: {stderr.decode()}")
            return False
            
    except Exception as e:
        print(f"❌ Failed to start backend: {e}")
        return False

if __name__ == "__main__":
    success = restart_backend()
    sys.exit(0 if success else 1)