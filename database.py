import os
import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
import pandas as pd

# Define database path relative to this file
DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
DB_PATH = os.path.join(DB_DIR, 'cron_logs.db')

def get_db_connection() -> sqlite3.Connection:
    """Establishes and returns a connection to the SQLite database."""
    # Ensure data directory exists
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    """Initializes the database schema if it doesn't already exist."""
    schema = """
    CREATE TABLE IF NOT EXISTS job_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_name TEXT NOT NULL,
        start_time DATETIME NOT NULL,
        end_time DATETIME NOT NULL,
        duration REAL NOT NULL, -- in seconds
        status TEXT NOT NULL CHECK(status IN ('Success', 'Failed')),
        exit_code INTEGER NOT NULL,
        error_message TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE INDEX IF NOT EXISTS idx_job_logs_name ON job_logs(job_name);
    CREATE INDEX IF NOT EXISTS idx_job_logs_start ON job_logs(start_time);
    """
    with get_db_connection() as conn:
        conn.executescript(schema)
        conn.commit()

def log_job_run(
    job_name: str,
    start_time: datetime,
    end_time: datetime,
    duration: float,
    status: str,
    exit_code: int,
    error_message: Optional[str] = None
) -> int:
    """
    Inserts a new cron job execution record into the database.
    Returns the ID of the newly inserted row.
    """
    # Ensure database is initialized
    init_db()
    
    query = """
    INSERT INTO job_logs (job_name, start_time, end_time, duration, status, exit_code, error_message)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            query,
            (
                job_name,
                start_time.isoformat(),
                end_time.isoformat(),
                duration,
                status,
                exit_code,
                error_message
            )
        )
        conn.commit()
        return cursor.lastrowid

def get_job_names() -> List[str]:
    """Returns a list of unique job names in the database."""
    init_db()
    query = "SELECT DISTINCT job_name FROM job_logs ORDER BY job_name ASC"
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        return [row['job_name'] for row in cursor.fetchall()]

def build_filter_query(
    base_query: str,
    job_names: Optional[List[str]] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> Tuple[str, List[Any]]:
    """Builds a parameterized WHERE clause based on the provided filters."""
    conditions = []
    params = []

    if job_names:
        placeholders = ', '.join(['?'] * len(job_names))
        conditions.append(f"job_name IN ({placeholders})")
        params.extend(job_names)

    if start_date:
        conditions.append("start_time >= ?")
        params.append(start_date.isoformat())

    if end_date:
        conditions.append("start_time <= ?")
        params.append(end_date.isoformat())

    query = base_query
    if conditions:
        if "WHERE" in query.upper():
            query += " AND " + " AND ".join(conditions)
        else:
            query += " WHERE " + " AND ".join(conditions)
            
    return query, params

def get_logs_df(
    job_names: Optional[List[str]] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> pd.DataFrame:
    """
    Retrieves job execution history as a Pandas DataFrame.
    """
    init_db()
    base_query = "SELECT id, job_name, start_time, end_time, duration, status, exit_code, error_message FROM job_logs"
    query, params = build_filter_query(base_query, job_names, start_date, end_date)
    query += " ORDER BY start_time DESC"
    
    conn = get_db_connection()
    try:
        df = pd.read_sql_query(query, conn, params=params)
        # Convert start/end times to datetimes
        df['start_time'] = pd.to_datetime(df['start_time'], format='ISO8601')
        df['end_time'] = pd.to_datetime(df['end_time'], format='ISO8601')
        return df
    finally:
        conn.close()

def get_summary_stats(
    job_names: Optional[List[str]] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Calculates summary metrics for dashboard cards.
    """
    init_db()
    
    # We retrieve the logs as a DataFrame to calculate metrics, or run aggregates in SQL.
    # Run aggregates in SQL is more database-native.
    base_query = """
    SELECT 
        COUNT(*) as total_runs,
        SUM(CASE WHEN status = 'Success' THEN 1 ELSE 0 END) as success_runs,
        SUM(CASE WHEN status = 'Failed' THEN 1 ELSE 0 END) as failed_runs,
        AVG(duration) as avg_duration
    FROM job_logs
    """
    query, params = build_filter_query(base_query, job_names, start_date, end_date)
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        
        if not row or row['total_runs'] == 0:
            return {
                "total_runs": 0,
                "success_runs": 0,
                "failed_runs": 0,
                "success_rate": 0.0,
                "failure_rate": 0.0,
                "avg_duration": 0.0
            }
            
        total = row['total_runs']
        success = row['success_runs'] or 0
        failed = row['failed_runs'] or 0
        avg_dur = row['avg_duration'] or 0.0
        
        return {
            "total_runs": total,
            "success_runs": success,
            "failed_runs": failed,
            "success_rate": round((success / total) * 100, 2),
            "failure_rate": round((failed / total) * 100, 2),
            "avg_duration": round(avg_dur, 2)
        }

def clear_database() -> None:
    """Drops the table and clears the database. Useful for resetting tests."""
    with get_db_connection() as conn:
        conn.execute("DROP TABLE IF EXISTS job_logs")
        conn.commit()
    init_db()
