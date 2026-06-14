#!/usr/bin/env python
import argparse
import random
import time
import sys
from datetime import datetime, timedelta
from database import log_job_run, clear_database, init_db

# --- 1. SAMPLE CRON JOBS SIMULATIONS ---

def run_database_backup():
    """Job 1: Database Backup - Success most of the time (95% success rate)."""
    print("Starting Database Backup service...")
    time.sleep(random.uniform(1.0, 2.5))  # Simulate backup time
    
    # 5% chance of failure
    if random.random() < 0.05:
        print("ERROR: Failed to establish write lock on table 'users'.", file=sys.stderr)
        print("CRITICAL: Backup aborted due to concurrent lock failure.", file=sys.stderr)
        sys.exit(1)
        
    print("Database backup created successfully.")
    print("Compressed archive: s3://prod-backups/db-backup.tar.gz")
    sys.exit(0)

def run_etl_pipeline():
    """Job 2: ETL Pipeline - Sometimes fails (30% failure rate)."""
    print("Initializing ETL sync pipeline...")
    time.sleep(random.uniform(1.5, 3.0))  # Simulate extraction/transform
    
    # 30% chance of failure
    if random.random() < 0.30:
        print("ERROR: Schema validation failed on batch row #4910.", file=sys.stderr)
        print("CRITICAL: ETL pipeline aborted to prevent target data contamination.", file=sys.stderr)
        sys.exit(2)
        
    print("ETL Extraction completed: 148,290 rows loaded.")
    print("Warehouse tables sync: Success.")
    sys.exit(0)

def run_report_generator():
    """Job 3: Report Generator - Random runtime between 5 and 30 seconds."""
    # Choose random duration between 5 and 30 seconds
    target_duration = random.uniform(5.0, 30.0)
    print(f"Generating system reports... (Expected runtime: {target_duration:.2f}s)")
    
    # Sleep to simulate actual execution workload
    time.sleep(target_duration)
    
    print("Aggregated metrics generated for sales, registrations, and system load.")
    print("PDF reports dispatched to executive-board@company.com.")
    sys.exit(0)


# --- HISTORICAL MOCK DATA GENERATOR ---

def seed_historical_data():
    """
    Clears database and inserts 7 days of realistic logs for the 3 jobs.
    Injects statistical anomalies:
    1. DatabaseBackup: runs daily (at 2:00 AM). 95% success. Day 5 (2 days ago) has duration spike of 95.4s (normal: ~15s).
    2. ETLPipeline: runs every 4 hours. 30% random failures. Last 4 runs failed consecutively.
    3. ReportGenerator: runs every 3 hours. Random durations [5.0s, 30.0s]. Stopped running 20 hours ago.
    """
    print("Resetting database...")
    clear_database()
    print("Generating historical mock data for DatabaseBackup, ETLPipeline, and ReportGenerator...")

    now = datetime.now()
    logs_to_insert = []

    # --- 1. DatabaseBackup (runs daily at 2:00 AM)
    for day in range(7, 0, -1):
        job_time = now - timedelta(days=day)
        job_time = job_time.replace(hour=2, minute=0, second=random.randint(0, 59), microsecond=0)
        
        # Day 5 (2 days ago) has the runtime spike anomaly
        if day == 2:
            duration = 95.4
            status = "Success"
            exit_code = 0
            err_msg = None
        else:
            duration = random.uniform(12.5, 18.2)
            # 5% chance of failure in history
            if random.random() < 0.05:
                status = "Failed"
                exit_code = 1
                err_msg = "STDERR:\nERROR: Failed to establish write lock on table 'users'.\nCRITICAL: Backup aborted due to concurrent lock failure."
            else:
                status = "Success"
                exit_code = 0
                err_msg = None
            
        logs_to_insert.append((
            "DatabaseBackup",
            job_time,
            job_time + timedelta(seconds=duration),
            duration,
            status,
            exit_code,
            err_msg
        ))

    # --- 2. ETLPipeline (runs every 4 hours)
    # Starts 7 days ago. Fails ~30% of the time. Last 4 runs failed consecutively.
    start_time = now - timedelta(days=7)
    current_sim_time = start_time
    run_index = 0
    total_sync_runs = (7 * 24) // 4
    
    while current_sim_time <= now:
        # Add random jitter to scheduling time
        run_time = current_sim_time + timedelta(minutes=random.randint(-15, 15))
        
        # Determine if this run is in the last 4 runs (forcing consecutive failures)
        is_last_four = (now - current_sim_time).total_seconds() <= (4.5 * 4 * 3600)
        
        if is_last_four:
            duration = random.uniform(1.0, 2.5)
            status = "Failed"
            exit_code = 2
            err_msg = "STDERR:\nERROR: Schema validation failed on batch row #4910.\nCRITICAL: ETL pipeline aborted to prevent target data contamination."
        else:
            # Normal operation: 30% chance of failing
            if random.random() < 0.30:
                duration = random.uniform(1.0, 2.5)
                status = "Failed"
                exit_code = 2
                err_msg = "STDERR:\nERROR: S3 Connection Timeout: Host 'aws-s3-prod-warehouse' took too long to respond."
            else:
                # Add a gradual duration slowdown trend in the last 2 days
                if (now - current_sim_time).days <= 2:
                    duration = 185.0 + random.uniform(0, 25)  # slow trend anomaly
                else:
                    duration = random.uniform(42.0, 58.0)
                status = "Success"
                exit_code = 0
                err_msg = None
                
        logs_to_insert.append((
            "ETLPipeline",
            run_time,
            run_time + timedelta(seconds=duration),
            duration,
            status,
            exit_code,
            err_msg
        ))
        current_sim_time += timedelta(hours=4)

    # --- 3. ReportGenerator (runs every 3 hours)
    # Random duration between 5 and 30 seconds. Stopped running 20 hours ago (Missing execution!)
    start_time = now - timedelta(days=7)
    current_sim_time = start_time
    while current_sim_time < (now - timedelta(hours=20)):
        run_time = current_sim_time + timedelta(minutes=random.randint(-10, 10))
        # Random duration between 5 and 30 seconds
        duration = random.uniform(5.0, 30.0)
        
        logs_to_insert.append((
            "ReportGenerator",
            run_time,
            run_time + timedelta(seconds=duration),
            duration,
            "Success",
            0,
            None
        ))
        current_sim_time += timedelta(hours=3)

    # Insert into database sorted by start time
    logs_to_insert.sort(key=lambda x: x[1])
    
    for log in logs_to_insert:
        log_job_run(
            job_name=log[0],
            start_time=log[1],
            end_time=log[2],
            duration=log[3],
            status=log[4],
            exit_code=log[5],
            error_message=log[6]
        )
        
    print(f"Database seeded successfully with {len(logs_to_insert)} runs.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate individual cron jobs or seed historical database.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--run",
        type=str,
        choices=["database_backup", "etl_pipeline", "report_generator"],
        help="Simulate running an individual cron job"
    )
    group.add_argument(
        "--seed",
        action="store_true",
        help="Populate SQLite database with mock historical data and anomalies"
    )
    
    args = parser.parse_args()
    
    if args.seed:
        seed_historical_data()
    elif args.run == "database_backup":
        run_database_backup()
    elif args.run == "etl_pipeline":
        run_etl_pipeline()
    elif args.run == "report_generator":
        run_report_generator()
