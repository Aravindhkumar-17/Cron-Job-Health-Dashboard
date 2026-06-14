# 🚀 AI-Powered Cron Job Health Dashboard

> 📊 Monitor • Detect • Analyze • Act

An intelligent monitoring platform that tracks cron job executions, detects anomalies, generates AI-powered operational insights, and helps engineering teams proactively resolve issues before they impact production systems.

---

# 🎯 Problem Statement

Modern organizations rely on automated scheduled jobs such as:

- 🗄️ Database Backups
- 🔄 ETL Pipelines
- 📑 Report Generation
- ☁️ Data Synchronization Jobs

When these jobs:

❌ Fail repeatedly  
⚠️ Run slower than usual  
⏰ Miss scheduled executions

they can cause operational disruptions and business impact.

This project provides a centralized AI-powered monitoring dashboard to identify and troubleshoot such issues efficiently.

👨‍💻 Team Members

Name| Role
Aravindh Kumar Petlu| Dashboard Development, Anomaly Detection, Documentation
Nandhini Poli| Database Design, Data Processing
Rajeswari Pokala| Testing, Validation, AI Insights Support

Contribution Summary

- Aravindh Kumar Petlu
  
  - Developed the Streamlit dashboard
  - Implemented anomaly detection logic
  - Created visualizations and metrics
  - Prepared project documentation

- Nandhini Poli
  
  - Assisted in database design and data storage
  - Supported execution log management
  - Helped with backend integration

- Rajeswari Pokala
  
  - Assisted in testing and validation
  - Supported AI insights implementation
  - Helped review and verify project outputs

# ✨ Features Implemented

### 📈 Monitoring & Analytics
- ✅ Cron Job Monitoring
- ✅ Runtime Tracking
- ✅ Historical Execution Analysis
- ✅ Success & Failure Monitoring

### 🚨 Anomaly Detection
- ✅ Runtime Spike Detection
- ✅ Consecutive Failure Detection
- ✅ Missing Execution Detection
- ✅ Severity Classification

### 🤖 AI-Powered Insights
- ✅ Automated SRE Insights
- ✅ Root Cause Suggestions
- ✅ Action Recommendations
- ✅ Natural Language Explanations

### 📊 Dashboard Features
- ✅ KPI Summary Cards
- ✅ Interactive Visualizations
- ✅ Date Range Filtering
- ✅ Job-Level Filtering
- ✅ Active Anomaly Cards

---

# 🏗️ Architecture Overview

```text
┌──────────────────────┐
│      Cron Jobs       │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   cron_wrapper.py    │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│    SQLite Database   │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ anomaly_detector.py  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Streamlit Dashboard  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  AI Insights Engine  │
└──────────────────────┘
```

---

# 🔄 Workflow

### Step 1️⃣
Cron jobs execute automatically.

### Step 2️⃣
Execution details are captured and logged.

### Step 3️⃣
Data is stored in SQLite.

### Step 4️⃣
Anomaly detection engine analyzes job history.

### Step 5️⃣
Dashboard visualizes health metrics.

### Step 6️⃣
AI generates insights and recommendations.

---

# 🛠️ Tools & Technologies Used

| Category | Technology |
|------------|-------------|
| 🐍 Programming Language | Python |
| 🗄️ Database | SQLite |
| 📊 Dashboard | Streamlit |
| 📈 Visualization | Plotly, Matplotlib |
| 📑 Data Processing | Pandas |
| 🤖 AI Integration | Google Gemini |
| 🔧 Version Control | Git |
| ☁️ Repository Hosting | GitHub |

---

# ⚙️ Setup Instructions

### 📥 Clone Repository

```bash
git clone https://github.com/Aravindhkumar-17/Cron-Job-Health-Dashboard.git
cd Cron-Job-Health-Dashboard
```

### 📦 Install Dependencies

```bash
pip install -r requirements.txt
```

---

# ▶️ Run Instructions

### Step 1️⃣ Generate Sample Data

```bash
python sample_jobs.py
```

### Step 2️⃣ Launch Dashboard

```bash
streamlit run dashboard.py
```

### Step 3️⃣ Open Browser

```text
http://localhost:8501
```

---

# 📥 Sample Input

```text
Job Name        : ETLPipeline
Expected Runtime: 16 seconds
Actual Runtime  : 95 seconds
Status          : Success
```

---

# 📤 Sample Output

```text
🚨 Runtime Spike Detected

Severity: Warning

Observed Runtime: 95 seconds
Historical Median: 16 seconds

Possible Causes:
• Increased Data Volume
• Database Latency
• Resource Contention

Recommended Action:
Investigate system logs and database performance.
```

---

# 🤖 AI Capability Demonstrated

The system leverages AI to:

✅ Generate operational insights

✅ Explain anomalies in plain language

✅ Recommend remediation actions

✅ Assist incident investigation

### Example Insight

> 🚨 ETLPipeline experienced six consecutive failures. Check upstream dependencies, database connectivity, and application logs immediately.

---

# 📊 Dashboard Highlights

### 📌 KPI Metrics
- Total Jobs
- Success Count
- Failure Count
- Success Rate
- Average Runtime

### 🚨 Anomaly Cards
- Runtime Spikes
- Consecutive Failures
- Missing Executions

### 📈 Visualizations
- Success vs Failure Distribution
- Runtime Trend Analysis
- Execution Frequency
- Failure Timeline

---

# ⚠️ Assumptions

- Historical execution data is available.
- Runtime spikes indicate abnormal behavior.
- Scheduled jobs are configured correctly.
- Job execution logs are accessible.

---

# 🚧 Limitations

- SQLite is intended for small-scale deployments.
- AI-generated explanations require human validation.
- Sample data is used for demonstration.
- Not designed for distributed monitoring environments.

---

# 🎥 Demo Video

📹 Demo Video Link:

```text
(Add your Google Drive or YouTube link here)
```

Example:

```text
https://drive.google.com/your-demo-link
```

---

# 📸 Project Screenshots

### 🏠 Dashboard Overview

(Add Screenshot)

### 🚨 AI Insights

(Add Screenshot)

### 📈 Runtime Trend Analysis

(Add Screenshot)

### ⚠️ Active Anomaly Cards

(Add Screenshot)

---

# 🔮 Future Enhancements

- 📧 Email Alerts
- 💬 Slack Notifications
- ☁️ Cloud Deployment
- 🔐 User Authentication
- 🧠 Machine Learning-Based Anomaly Detection
- 🏢 Enterprise Monitoring Support

---

# 🏆 Key Achievements

✅ End-to-End Monitoring Solution

✅ AI-Powered Operational Insights

✅ Automated Anomaly Detection

✅ Interactive Dashboard

✅ Production-Inspired Architecture

---

## ⭐ If you found this project useful, please consider giving it a star!
