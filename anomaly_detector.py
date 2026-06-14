import os
import json
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import pandas as pd

# Try importing Google GenAI SDK. If not available, we will handle it gracefully.
try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

def detect_anomalies(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Analyzes historical job logs to detect anomalies:
    1. Runtime spikes (duration > 3x historical median and > 3s)
    2. Consecutive failures (3+ failures in a row at the end of the history)
    3. Missing executions (current time exceeds 2.5x the median execution interval)
    4. Sudden duration trend increase (last 3 runs are 2x slower than baseline)
    """
    anomalies = []
    if df.empty:
        return anomalies

    # Ensure correct types and sorting
    df = df.copy()
    df['start_time'] = pd.to_datetime(df['start_time'], format='ISO8601')
    df = df.sort_values(by='start_time', ascending=True)
    
    current_time = datetime.now()

    # Group by job
    grouped = df.groupby('job_name')
    for job_name, group in grouped:
        runs = group.to_dict('records')
        total_runs = len(runs)
        if total_runs == 0:
            continue

        # Extract success durations to build a healthy baseline
        success_durations = [r['duration'] for r in runs if r['status'] == 'Success']
        
        # Calculate baseline metrics
        if success_durations:
            median_duration = pd.Series(success_durations).median()
            mean_duration = pd.Series(success_durations).mean()
        else:
            median_duration = 0.0
            mean_duration = 0.0

        # --- 1. RUNTIME SPIKES ---
        if median_duration > 0:
            for r in runs:
                if r['status'] == 'Success' and r['duration'] > max(3.0 * median_duration, 3.0):
                    anomalies.append({
                        "job_name": job_name,
                        "type": "Runtime Spike",
                        "timestamp": r['start_time'].isoformat(),
                        "severity": "Warning",
                        "message": f"Run on {r['start_time'].strftime('%Y-%m-%d %H:%M:%S')} took {r['duration']:.2f}s, which is {r['duration']/median_duration:.1f}x longer than the median runtime ({median_duration:.2f}s)."
                    })

        # --- 2. CONSECUTIVE FAILURES ---
        # Look at the most recent runs (up to last 10)
        recent_runs = runs[-10:]
        consecutive_fail_count = 0
        last_fail_time = None
        
        # Count consecutive failures starting from the latest backwards
        for r in reversed(recent_runs):
            if r['status'] == 'Failed':
                consecutive_fail_count += 1
                if last_fail_time is None:
                    last_fail_time = r['start_time']
            else:
                break
                
        if consecutive_fail_count >= 3:
            anomalies.append({
                "job_name": job_name,
                "type": "Consecutive Failures",
                "timestamp": last_fail_time.isoformat() if last_fail_time else current_time.isoformat(),
                "severity": "Critical",
                "message": f"Job is currently failing. Detected {consecutive_fail_count} consecutive failures. The latest failure occurred at {last_fail_time.strftime('%Y-%m-%d %H:%M:%S')}."
            })

        # --- 3. MISSING EXECUTIONS ---
        if total_runs >= 3:
            # Calculate intervals between runs in seconds
            start_times = group['start_time']
            intervals = start_times.diff().dropna().dt.total_seconds()
            median_interval = intervals.median()
            
            # Only check if the job runs relatively frequently (e.g. at least once every 3 days)
            # and we have a reasonable interval calculation
            if median_interval > 30: # more than 30 seconds
                last_run_time = start_times.max()
                seconds_since_last_run = (current_time - last_run_time).total_seconds()
                
                # Flag if it has been 2.5x the median interval and at least 5 mins since the last run
                if seconds_since_last_run > max(2.5 * median_interval, 300.0):
                    interval_hours = median_interval / 3600.0
                    since_hours = seconds_since_last_run / 3600.0
                    
                    anomalies.append({
                        "job_name": job_name,
                        "type": "Missing Execution",
                        "timestamp": last_run_time.isoformat(),
                        "severity": "Warning",
                        "message": f"Job has not run for {since_hours:.1f} hours. Based on history, it is expected to execute every {interval_hours:.2f} hours (median interval)."
                    })

        # --- 4. SUDDEN DURATION TREND INCREASE ---
        # Compare the average of the last 3 runs against the average of previous runs
        if len(success_durations) >= 8:
            recent_avg = pd.Series(success_durations[-3:]).mean()
            historical_avg = pd.Series(success_durations[:-3]).mean()
            
            if historical_avg > 0 and recent_avg > 2.0 * historical_avg and recent_avg > 2.0:
                anomalies.append({
                    "job_name": job_name,
                    "type": "Sudden Trend Increase",
                    "timestamp": runs[-1]['start_time'].isoformat(),
                    "severity": "Warning",
                    "message": f"Recent runs show a persistent slowdown. The average of the last 3 runs ({recent_avg:.2f}s) is {recent_avg/historical_avg:.1f}x higher than the previous average ({historical_avg:.2f}s)."
                })

    return anomalies

def generate_fallback_narrative(anomalies: List[Dict[str, Any]]) -> str:
    """Generates a structured, readable Markdown summary if no API key is available."""
    if not anomalies:
        return "### Job Health: Excellent\n\nNo active anomalies detected in the database. All jobs are executing within expected limits and schedules."

    markdown = "### ⚠️ System Health Insights (Rule-based Analysis)\n\n"
    markdown += "The statistical anomaly detector has identified **" + str(len(anomalies)) + "** system events requiring attention:\n\n"
    
    # Categorize
    critical = [a for a in anomalies if a['severity'] == 'Critical']
    warnings = [a for a in anomalies if a['severity'] == 'Warning']
    
    if critical:
        markdown += "#### 🔴 Critical Issues\n"
        for idx, a in enumerate(critical, 1):
            markdown += f"{idx}. **{a['job_name']}** - *{a['type']}*:\n"
            markdown += f"   - {a['message']}\n"
        markdown += "\n"
        
    if warnings:
        markdown += "#### 🟡 Warnings & Observations\n"
        for idx, a in enumerate(warnings, 1):
            markdown += f"{idx}. **{a['job_name']}** - *{a['type']}*:\n"
            markdown += f"   - {a['message']}\n"
        markdown += "\n"
        
    markdown += "#### 🛠️ Recommended Action Items\n"
    markdown += "- **For Consecutive Failures**: Check the logs table below for specific exit codes and error logs (e.g. database locks or network timeouts).\n"
    markdown += "- **For Runtime Spikes/Trends**: Check if the underlying job payload size has scaled, or inspect system load/CPU saturation at the time of execution.\n"
    markdown += "- **For Missing Executions**: Verify if the cron daemon (crontab/systemd timer/scheduler service) is running and config has not been modified.\n"
    
    return markdown

def generate_ai_narrative(anomalies: List[Dict[str, Any]], api_key: Optional[str] = None) -> str:
    """
    Generates a natural-language narrative of the detected anomalies using Gemini LLM.
    If no API key is provided or the client fails to connect, returns a robust rule-based summary.
    """
    if not anomalies:
        return "### Job Health: Excellent\n\nNo anomalies detected in the database logs. All jobs are running successfully and on schedule."

    # Use environment variable if parameter not passed
    effective_api_key = api_key or os.environ.get("GEMINI_API_KEY")

    if not effective_api_key or not GENAI_AVAILABLE:
        # Fallback to local rule-based report
        return generate_fallback_narrative(anomalies)

    try:
        # Initialize Google GenAI client
        # Note: google-genai package uses Client(api_key=...)
        client = genai.Client(api_key=effective_api_key)
        
        prompt = f"""
        You are an expert site reliability engineer (SRE) and data operations lead.
        You are reviewing the anomalies detected in our scheduled cron jobs.
        Here is the JSON summary of detected anomalies:
        
        {json.dumps(anomalies, indent=2)}
        
        Please generate a professional, natural-language narrative summarizing these issues.
        The report must be formatted in clean Markdown, and include:
        1. **Executive Summary**: A high-level overview of the health of the system (e.g., number of critical issues vs warnings).
        2. **Detailed Breakdown**: Group the anomalies by job or type, explain what happened in human-friendly terms, and highlight potential root causes (e.g. database locks, resource constraints, scheduler failures). Use bolding for job names (e.g. **DataBackup**) and metrics (e.g. **3.2x slower**).
        3. **Correlation/Patterns**: Look for matching times or related jobs (e.g., did multiple failures occur at the same time? Did a duration spike happen after another job failed?).
        4. **Actionable Remediation**: Provide concrete, step-by-step troubleshooting suggestions for the ops team.
        
        Keep the tone professional, objective, and urgent where necessary. Ensure it feels like a premium, human-curated SRE report.
        """
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text
        
    except Exception as e:
        # Fallback to rule-based analysis with an error warning
        fallback = f"> [!WARNING]\n> Failed to generate AI summary via Gemini API ({str(e)}). Displaying rule-based diagnostic summary instead.\n\n"
        fallback += generate_fallback_narrative(anomalies)
        return fallback

if __name__ == "__main__":
    from database import get_logs_df
    # Fetch logs from SQLite
    df = get_logs_df()
    if df.empty:
        print(json.dumps({"status": "no_data", "message": "Database is empty. Please run a job or seed history."}, indent=2))
    else:
        # Analyze and detect anomalies
        anomalies = detect_anomalies(df)
        # Output findings as JSON
        print(json.dumps(anomalies, indent=2))
