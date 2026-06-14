# 🛡️ Cron-Job Health Dashboard

The **Cron-Job Health Dashboard** is a production-ready, AI-powered Data Engineering project built to monitor, log, analyze, and narrate scheduled cron job executions. It features a lightweight execution wrapper, local SQLite storage, statistical anomaly detection heuristics, and integrations with Google Gemini LLM to write SRE narrative incident reports.

---

## 🏗️ Project Architecture

```mermaid
graph TD
    A[Scheduled Cron Job] -->|Wrapped by| B(cron_wrapper.py)
    B -->|Executes| C[Target Script / Command]
    B -->|Records metrics| D[SQLite database: cron_logs.db]
    E[Streamlit UI: dashboard.py] -->|Queries history| D
    E -->|Triggers analysis| F(anomaly_detector.py)
    F -->|Local rules| G[Statistical Heuristics]
    F -->|Sends anomalies| H[Google Gemini API]
    H -->|Generates SRE narrative| E
    G -->|Fallback summary| E
```

---

## 📁 Project Structure

*   `app.py`: The unified CLI and GUI orchestrator. Launches the Streamlit dashboard or routes execution tasks.
*   `database.py`: Handles SQLite transactions, logging schemas, filtering queries, and analytical aggregations.
*   `cron_wrapper.py`: A CLI execution wrapper that records job stdout/stderr on failure, execution duration, and exit status.
*   `anomaly_detector.py`: Scans database logs for statistical anomalies (runtime spikes, consecutive failures, missing runs, duration drift) and connects to Gemini for narrative reporting.
*   `sample_jobs.py`: Contains simulated cron task logic and an automated history seeder that generates 7 days of realistic logs.
*   `dashboard.py`: Streamlit-based SRE dashboard featuring premium glassmorphism metric cards, Plotly charts, an SRE action center, and incident alert simulator.
*   `requirements.txt`: Python package dependencies.
*   `data/cron_logs.db`: SQLite database containing execution logs (created automatically on first execution).

---

## 🛠️ Database Schema

The SQLite database tracks execution metadata inside the `job_logs` table:

| Column | Data Type | Constraint | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Unique sequence ID |
| `job_name` | `TEXT` | `NOT NULL` | Job identifier |
| `start_time` | `TIMESTAMP` | `NOT NULL` | ISO 8601 execution start |
| `end_time` | `TIMESTAMP` | `NOT NULL` | ISO 8601 execution end |
| `duration` | `REAL` | `NOT NULL` | Precise execution duration in seconds |
| `status` | `TEXT` | `CHECK(status IN ('Success', 'Failed'))` | Final status status |
| `exit_code` | `INTEGER` | `NOT NULL` | Command process exit code (0 for success) |
| `error_message`| `TEXT` | `NULLABLE` | Combined stdout/stderr output on failure |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Row creation timestamp |

---

## 🚀 Setup & Run Instructions

### 1. Prerequisites
Ensure you have **Python 3.8+** installed.

### 2. Install Dependencies
Create a virtual environment (optional but recommended) and install the packages:
```bash
# Navigate to project folder
cd "Cron - Job Health Dashboard/cron_dashboard"

# Create and activate virtual environment
python -m venv venv
# On Windows (Command Prompt)
venv\Scripts\activate
# On Linux / macOS
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 3. Configure Gemini API Key (Optional)
If you want GenAI SRE narratives, set your Gemini API key:
- **Windows (PowerShell)**: `$env:GEMINI_API_KEY="your-api-key"`
- **Linux / macOS**: `export GEMINI_API_KEY="your-api-key"`
*Note: You can also enter the API key directly in the dashboard sidebar at runtime. If not provided, a structured SRE fallback summary is shown.*

### 4. Seed Historical Logs & Launch Dashboard
You can run the unified orchestrator to initialize, seed mock data, and launch the Streamlit server:
```bash
python app.py
```
Alternatively, you can seed database history separately:
```bash
python app.py --seed
```

---

## ⌚ How to Wrap Your Own Cron Jobs

To wrap and monitor your scheduled scripts, call `cron_wrapper.py` passing a name and the execution command.

### Example: Wrapping a script
```bash
python cron_wrapper.py --name "BackupService" --command "python sample_jobs.py --run database_backup"
```

### Example: Crontab Configuration (Linux)
Open crontab:
```bash
crontab -e
```
Add wrapper entries:
```text
# Run Database Backup daily at 2:00 AM
0 2 * * * /path/to/venv/bin/python /path/to/cron_wrapper.py --name "DatabaseBackup" --command "/path/to/venv/bin/python /path/to/sample_jobs.py --run database_backup"
```
