"""
Script to start both backend and frontend servers
"""
import subprocess
import sys
import time
from pathlib import Path

def start_backend():
    """Start FastAPI backend server"""
    print("Starting FastAPI Backend Server (Port 8000)...")
    backend_dir = Path(__file__).parent / "Backend"
    try:
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "serve_pairs:app", "--host", "0.0.0.0", "--port", "8000"],
            cwd=str(backend_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        print(f"Backend server started with PID: {process.pid}")
        return process
    except Exception as e:
        print(f"Error starting backend: {e}")
        return None

def start_frontend():
    """Start Flask frontend server"""
    print("\nStarting Flask Frontend Server (Port 5000)...")
    frontend_dir = Path(__file__).parent / "Frontend" / "VAPSI"
    try:
        process = subprocess.Popen(
            [sys.executable, "app.py"],
            cwd=str(frontend_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        print(f"Frontend server started with PID: {process.pid}")
        return process
    except Exception as e:
        print(f"Error starting frontend: {e}")
        return None

if __name__ == "__main__":
    print("="*70)
    print("VAPSI SYSTEM - SERVER STARTUP")
    print("="*70)
    
    backend_process = start_backend()
    time.sleep(2)  # Wait a bit before starting frontend
    frontend_process = start_frontend()
    
    if backend_process and frontend_process:
        print("\n" + "="*70)
        print("SERVERS STARTED SUCCESSFULLY!")
        print("="*70)
        print(f"Backend (FastAPI): http://localhost:8000 (PID: {backend_process.pid})")
        print(f"Frontend (Flask):   http://localhost:5000 (PID: {frontend_process.pid})")
        print("\nServers are running in the background.")
        print("Press Ctrl+C to stop (or close this window)")
        
        try:
            # Keep script running
            backend_process.wait()
            frontend_process.wait()
        except KeyboardInterrupt:
            print("\n\nStopping servers...")
            backend_process.terminate()
            frontend_process.terminate()
            print("Servers stopped.")
    else:
        print("\nERROR: Failed to start one or both servers")
        sys.exit(1)

