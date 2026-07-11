"""
run.py — Hamro Swasthya AI project launcher.

Usage:
  python run.py             → starts both backend (FastAPI) and frontend (Streamlit)
  python run.py --backend   → backend only  (uvicorn on port 8000)
  python run.py --frontend  → frontend only (streamlit on port 8501)
"""
import argparse
import os
import subprocess
import sys
import threading
import time

# Resolve the project root (the folder containing this file)
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))


def run_backend():
    """Launch FastAPI via uvicorn."""
    print("\n🚀  Starting Backend  →  http://localhost:8000")
    print("    API docs         →  http://localhost:8000/docs\n")
    subprocess.run(
        [
            sys.executable, "-m", "uvicorn",
            "app.backend.main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload",
        ],
        cwd=PROJECT_ROOT,
    )


def run_frontend():
    """Launch Streamlit multi-page app."""
    time.sleep(2)  # give the backend a head-start
    frontend_entry = os.path.join(PROJECT_ROOT, "app", "frontend", "home.py")
    print("\n🌐  Starting Frontend →  http://localhost:8501\n")
    subprocess.run(
        [
            sys.executable, "-m", "streamlit", "run",
            frontend_entry,
            "--server.port", "8501",
            "--server.headless", "true",
        ],
        cwd=PROJECT_ROOT,
    )


def main():
    parser = argparse.ArgumentParser(description="Hamro Swasthya AI — Project Launcher")
    parser.add_argument("--backend",  action="store_true", help="Start backend only")
    parser.add_argument("--frontend", action="store_true", help="Start frontend only")
    args = parser.parse_args()

    if args.backend:
        run_backend()
    elif args.frontend:
        run_frontend()
    else:
        # Start both in parallel threads
        backend_thread  = threading.Thread(target=run_backend,  daemon=True)
        frontend_thread = threading.Thread(target=run_frontend, daemon=True)

        backend_thread.start()
        frontend_thread.start()

        print("\n✅  Both services are starting…")
        print("    Backend  → http://localhost:8000")
        print("    Frontend → http://localhost:8501")
        print("    Press Ctrl+C to stop.\n")

        try:
            backend_thread.join()
            frontend_thread.join()
        except KeyboardInterrupt:
            print("\n⛔  Shutting down Hamro Swasthya AI…")


if __name__ == "__main__":
    main()
