#!/usr/bin/env python
import argparse
import os
import sys
import subprocess
from database import init_db, get_job_names
from sample_jobs import seed_historical_data

def launch_dashboard():
    """Initializes the DB if empty, and launches the Streamlit dashboard."""
    # Ensure database file exists
    init_db()
    
    # Check if there are existing logs, if not, auto-seed with historical data
    existing_jobs = get_job_names()
    if not existing_jobs:
        print("No historical job logs found. Auto-seeding database with 7 days of execution logs...")
        seed_historical_data()
        
    dashboard_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dashboard.py')
    print(f"Launching Cron-Job Health Dashboard via Streamlit: {dashboard_path}")
    
    try:
        # Run streamlit as a subprocess
        subprocess.run(["streamlit", "run", dashboard_path], check=True)
    except KeyboardInterrupt:
        print("\nStopping dashboard service.")
    except Exception as e:
        print(f"Error launching Streamlit dashboard: {str(e)}", file=sys.stderr)
        print("Please ensure streamlit is installed by running: pip install -r requirements.txt", file=sys.stderr)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Cron-Job Health Dashboard Unified Orchestrator."
    )
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Recreate the SQLite database and seed it with 7 days of historical logs and anomalies."
    )
    parser.add_argument(
        "--run-job",
        type=str,
        help="Execute a job via the cron wrapper. Must specify with --cmd."
    )
    parser.add_argument(
        "--cmd",
        type=str,
        help="The shell command to execute for the job wrapper."
    )
    
    args = parser.parse_args()
    
    # Route execution based on inputs
    if args.seed:
        seed_historical_data()
    elif args.run_job:
        if not args.cmd:
            print("Error: --cmd option is required when running a job using --run-job", file=sys.stderr)
            sys.exit(1)
        # Execute cron wrapper
        wrapper_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cron_wrapper.py')
        cmd = [sys.executable, wrapper_path, "--name", args.run_job, "--command", args.cmd]
        
        # Subprocess run returns the command exit code which we bubble up
        res = subprocess.run(cmd)
        sys.exit(res.returncode)
    else:
        # Default behavior: run the UI dashboard
        launch_dashboard()
