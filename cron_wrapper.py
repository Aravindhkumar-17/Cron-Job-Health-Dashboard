#!/usr/bin/env python
import argparse
import sys
import subprocess
import time
from datetime import datetime
from database import log_job_run

def execute_and_log(job_name: str, command: str) -> None:
    """Executes a command in a subshell, captures its metrics, and records them in the database."""
    print(f"[{datetime.now().isoformat()}] Starting job '{job_name}': {command}")
    
    start_time = datetime.now()
    start_perf = time.perf_counter()
    
    # Execute command
    try:
        # We run the command with shell=True to support piping, environment variables, etc.
        process = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True
        )
        
        duration = time.perf_counter() - start_perf
        end_time = datetime.now()
        
        exit_code = process.returncode
        status = "Success" if exit_code == 0 else "Failed"
        
        # Combine stdout and stderr if failed to provide context
        error_message = None
        if status == "Failed":
            error_message = ""
            if process.stderr:
                error_message += f"STDERR:\n{process.stderr.strip()}"
            if process.stdout:
                if error_message:
                    error_message += "\n\n"
                error_message += f"STDOUT:\n{process.stdout.strip()}"
            if not error_message:
                error_message = f"Process exited with non-zero exit code: {exit_code}"
                
        # Output stdout/stderr to console so wrapper behaves transparently
        if process.stdout:
            sys.stdout.write(process.stdout)
        if process.stderr:
            sys.stderr.write(process.stderr)
            
    except Exception as e:
        # Handles cases where command doesn't exist or subprocess fails to launch
        duration = time.perf_counter() - start_perf
        end_time = datetime.now()
        status = "Failed"
        exit_code = -1
        error_message = f"Execution failed to start: {str(e)}"
        sys.stderr.write(error_message + "\n")

    # Save to SQLite database
    try:
        log_id = log_job_run(
            job_name=job_name,
            start_time=start_time,
            end_time=end_time,
            duration=duration,
            status=status,
            exit_code=exit_code,
            error_message=error_message
        )
        print(f"\n[{datetime.now().isoformat()}] Job '{job_name}' finished. Status: {status} (duration: {duration:.2f}s). Log ID: {log_id}")
    except Exception as db_err:
        print(f"Error logging job run to database: {str(db_err)}", file=sys.stderr)
        
    # Exit with the command's original exit code to allow chaining or cron status detection
    sys.exit(exit_code)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cron Job execution wrapper and logger.")
    
    # Make arguments optional when --seed is supplied
    parser.add_argument(
        "--name",
        type=str,
        help="Unique identifier/name for the cron job"
    )
    parser.add_argument(
        "--command",
        type=str,
        help="Shell command or script execution command to run"
    )
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Generate 100 historical job executions (success, failure, slow runs) for testing."
    )
    
    args = parser.parse_args()
    
    if args.seed:
        print("Initializing database seeder...")
        try:
            from sample_jobs import seed_historical_data
            seed_historical_data()
        except Exception as e:
            print(f"Error seeding historical logs: {str(e)}", file=sys.stderr)
            sys.exit(1)
    else:
        if not args.name or not args.command:
            parser.error("The arguments --name and --command are required unless using --seed.")
        execute_and_log(args.name, args.command)
