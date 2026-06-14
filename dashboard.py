import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, time
from database import get_logs_df, get_summary_stats, get_job_names, init_db
from anomaly_detector import detect_anomalies, generate_ai_narrative
from sample_jobs import seed_historical_data

# Set page configuration to wide layout and set title/icon
st.set_page_config(
    page_title="Cron-Job Health Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database on startup
init_db()

# --- CUSTOM CSS FOR HIGH-END AESTHETICS ---
st.markdown("""
<style>
    /* Premium Glassmorphism Card Style */
    .metric-box {
        background: rgba(30, 41, 59, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease-in-out;
    }
    .metric-box:hover {
        transform: translateY(-2px);
        border-color: rgba(99, 102, 241, 0.4);
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.15);
    }
    .metric-header {
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #94a3b8;
        margin-bottom: 8px;
        font-weight: 600;
    }
    .metric-num {
        font-size: 2.2rem;
        font-weight: 700;
        line-height: 1;
        margin-bottom: 5px;
    }
    .num-success { color: #10b981; }
    .num-failed { color: #f43f5e; }
    .num-neutral { color: #38bdf8; }
    .num-accent { color: #a78bfa; }
    
    /* AI Narrative Box Styling */
    .ai-narrative-container {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.8) 0%, rgba(30, 27, 75, 0.8) 100%);
        border: 1px solid rgba(124, 58, 237, 0.3);
        border-left: 5px solid #7c3aed;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 10px 25px rgba(124, 58, 237, 0.08);
        margin-bottom: 25px;
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR CONTROLS & SETTINGS ---
with st.sidebar:
    st.image("https://img.icons8.com/nolan/96/shield.png", width=70)
    st.title("SRE Control Panel")
    st.markdown("---")
    
    # 1. API Key Input
    st.subheader("🔑 AI Configuration")
    gemini_key = st.text_input(
        "Gemini API Key", 
        type="password",
        value=os.environ.get("GEMINI_API_KEY", ""),
        help="Input your Gemini API key. If left blank, it will check the GEMINI_API_KEY environment variable, then fallback to local rule-based diagnostics."
    )
    
    st.markdown("---")
    st.subheader("🔍 Filters")
    
    # Fetch job list
    available_jobs = get_job_names()
    
    # Job select filter
    selected_jobs = st.multiselect(
        "Job Name Filters",
        options=available_jobs,
        default=available_jobs,
        help="Filter dashboard metrics by specific jobs. Defaults to all if empty."
    )
    
    # Date range filter
    today = datetime.now().date()
    seven_days_ago = today - timedelta(days=7)
    
    date_range = st.date_input(
        "Date Range",
        value=(seven_days_ago, today),
        max_value=today,
        help="Select start and end dates for job executions."
    )
    
    st.markdown("---")
    st.subheader("⚙️ Quick Admin Actions")
    
    # Seed database option
    if st.button("🔄 Reset & Re-Seed Database", use_container_width=True):
        with st.spinner("Seeding database with historical anomalies..."):
            seed_historical_data()
        st.success("Database successfully seeded!")
        st.rerun()

# Handle date_range tuple properly (Streamlit returns a tuple of length 1 or 2 during selection)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_dt = datetime.combine(date_range[0], time.min)
    end_dt = datetime.combine(date_range[1], time.max)
else:
    start_dt = datetime.combine(seven_days_ago, time.min)
    end_dt = datetime.combine(today, time.max)

# Fetch data based on filters
jobs_filter = selected_jobs if selected_jobs else None
df_logs = get_logs_df(job_names=jobs_filter, start_date=start_dt, end_date=end_dt)
stats = get_summary_stats(job_names=jobs_filter, start_date=start_dt, end_date=end_dt)

# Header Section
st.title("🛡️ Cron-Job Health Dashboard")
st.markdown("Monitor real-time executions, identify resource spikes, and review automated SRE narratives.")

# --- METRIC CARDS SECTION ---
m_col1, m_col2, m_col3, m_col4, m_col5 = st.columns(5)

# Calculate unique jobs count
unique_jobs_count = df_logs['job_name'].nunique() if not df_logs.empty else 0

with m_col1:
    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-header">Total Jobs</div>
        <div class="metric-num num-neutral">{unique_jobs_count}</div>
    </div>
    """, unsafe_allow_html=True)

with m_col2:
    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-header">Success Count</div>
        <div class="metric-num num-success">{stats['success_runs']}</div>
    </div>
    """, unsafe_allow_html=True)

with m_col3:
    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-header">Failure Count</div>
        <div class="metric-num num-failed">{stats['failed_runs']}</div>
    </div>
    """, unsafe_allow_html=True)

with m_col4:
    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-header">Success Rate</div>
        <div class="metric-num num-success">{stats['success_rate']}%</div>
    </div>
    """, unsafe_allow_html=True)

with m_col5:
    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-header">Average Runtime</div>
        <div class="metric-num num-accent">{stats['avg_duration']}s</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- AI ANOMALY NARRATOR & INSIGHTS CARDS SECTION ---
st.subheader("🧠 GenAI SRE Insights & Diagnostics")
if not df_logs.empty:
    with st.spinner("Analyzing historical execution patterns for anomalies..."):
        # Run anomaly detection
        anomalies = detect_anomalies(df_logs)
        # Generate Narrative
        narrative = generate_ai_narrative(anomalies, api_key=gemini_key)
        
    # 1. Primary AI Summary Narrative Container
    st.markdown(f"""
    <div class="ai-narrative-container">
        {narrative}
    </div>
    """, unsafe_allow_html=True)
    
    # 2. Display Individual Anomaly Findings as Visual Cards
if anomalies:

    # Summary Metrics
    total_jobs = len(anomalies)

    critical_count = len([
        a for a in anomalies
        if a.get("severity") == "Critical"
    ])

    warning_count = total_jobs - critical_count

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Anomalies", total_jobs)

    with col2:
        st.metric("Critical", critical_count)

    with col3:
        st.metric("Warnings", warning_count)
        report = f"""
Cron Job Health Report

Total Jobs: {total_jobs}
Critical: {critical_count}
Warnings: {warning_count}
"""

st.download_button(
    "📥 Download Report",
    report,
    file_name="cron_report.txt"
)

st.markdown("### ⚠️ Active Anomaly Cards")
    # Grid layout: 3 cards per row
cols = st.columns(3)
for idx, a in enumerate(anomalies):
        col = cols[idx % 3]
            
            # Determine card style based on severity
        is_critical = a.get('severity') == 'Critical'
        border_color = "#f43f5e" if is_critical else "#fbbf24"
        bg_color = "rgba(244, 63, 94, 0.05)" if is_critical else "rgba(251, 191, 36, 0.05)"
        badge_color = "#f43f5e" if is_critical else "#fbbf24"
        icon = "🚨" if is_critical else "⚠️"
            
        with col:
            st.markdown(f"""
                <div style="
                    border: 1px solid {border_color};
                    border-radius: 10px;
                    padding: 18px;
                    background-color: {bg_color};
                    margin-bottom: 16px;
                    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                    transition: transform 0.2s ease-in-out;
                ">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                        <span style="font-weight: 700; font-size: 1.1rem; color: #f8fafc;">
                            {icon} {a['job_name']}
                        </span>
                        <span style="
                            font-size: 0.75rem; 
                            font-weight: 700; 
                            background-color: {badge_color}; 
                            color: #0f172a; 
                            padding: 2px 8px; 
                            border-radius: 12px;
                            text-transform: uppercase;
                        ">
                            {a['severity']}
                        </span>
                    </div>
                    <div style="font-size: 0.8rem; color: #94a3b8; margin-bottom: 8px;">
                        <b>{a['type']}</b> • {a['timestamp']}
                    </div>
                    <p style="font-size: 0.9rem; color: #cbd5e1; line-height: 1.4; margin: 0;">
                        {a['message']}
                    </p>
                </div>
                """, unsafe_allow_html=True)
else:
        st.success("No anomalies detected in the selected data range.")
        #else:
        st.info("No logs found for the selected filter criteria. Seed the database to view mock anomaly reports.")

# --- INTERACTIVE VISUALIZATIONS SECTION ---
st.subheader("📊 Execution Visualizations")
viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    # Chart 1: Success vs Failure (Donut Chart)
    st.markdown("### Success vs Failure Breakdown")
    if not df_logs.empty:
        success_fail_data = df_logs['status'].value_counts().reset_index()
        success_fail_data.columns = ['Status', 'Count']
        
        # Color mapping matching CSS
        color_map = {'Success': '#10b981', 'Failed': '#f43f5e'}
        
        fig_donut = px.pie(
            success_fail_data,
            values='Count',
            names='Status',
            hole=0.5,
            color='Status',
            color_discrete_map=color_map,
        )
        fig_donut.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            legend=dict(font=dict(color='white')),
            margin=dict(t=10, b=10, l=10, r=10),
            height=300
        )
        st.plotly_chart(fig_donut, use_container_width=True)
    else:
        st.caption("No data to plot")

with viz_col2:
    # Chart 2: Job Execution Frequency by Hour (Bar Chart)
    st.markdown("### Execution Frequency by Hour of Day")
    if not df_logs.empty:
        freq_df = df_logs.copy()
        freq_df['Hour'] = freq_df['start_time'].dt.hour
        hourly_counts = freq_df.groupby(['Hour', 'status']).size().reset_index(name='Runs')
        
        fig_bar = px.bar(
            hourly_counts,
            x='Hour',
            y='Runs',
            color='status',
            color_discrete_map={'Success': '#10b981', 'Failed': '#f43f5e'},
            labels={'Hour': 'Hour of Day (24h)', 'Runs': 'Number of Executions'},
            barmode='stack'
        )
        fig_bar.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(gridcolor='rgba(255,255,255,0.05)', title_font=dict(color='white'), tickfont=dict(color='white')),
            yaxis=dict(gridcolor='rgba(255,255,255,0.05)', title_font=dict(color='white'), tickfont=dict(color='white')),
            legend=dict(font=dict(color='white')),
            margin=dict(t=10, b=10, l=10, r=10),
            height=300
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.caption("No data to plot")

viz_col3, viz_col4 = st.columns(2)

with viz_col3:
    # Chart 3: Runtime Trends over time with Anomaly markers (Line Chart)
    st.markdown("### Runtime History & Duration Trends")
    if not df_logs.empty:
        # Create interactive line chart
        fig_trend = px.line(
            df_logs,
            x='start_time',
            y='duration',
            color='job_name',
            symbol='status',
            symbol_sequence=['circle', 'x'],
            labels={'start_time': 'Execution Start Time', 'duration': 'Duration (seconds)', 'job_name': 'Job Name'},
        )
        
        # Color line plots with vibrant hues
        fig_trend.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(gridcolor='rgba(255,255,255,0.05)', title_font=dict(color='white'), tickfont=dict(color='white')),
            yaxis=dict(gridcolor='rgba(255,255,255,0.05)', title_font=dict(color='white'), tickfont=dict(color='white')),
            legend=dict(font=dict(color='white')),
            margin=dict(t=10, b=10, l=10, r=10),
            height=350
        )
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.caption("No data to plot")

with viz_col4:
    # Chart 4: Failure Timeline (Scatter plot of failed jobs)
    st.markdown("### Failure Timeline & Exit Codes")
    if not df_logs.empty:
        failed_df = df_logs[df_logs['status'] == 'Failed']
        if not failed_df.empty:
            fig_fail = px.scatter(
                failed_df,
                x='start_time',
                y='job_name',
                size='duration',
                color='exit_code',
                color_continuous_scale=px.colors.sequential.Reds,
                labels={'start_time': 'Failure Time', 'job_name': 'Job Name', 'duration': 'Duration (s)', 'exit_code': 'Exit Code'},
                hover_data=['error_message']
            )
            fig_fail.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)', title_font=dict(color='white'), tickfont=dict(color='white')),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)', title_font=dict(color='white'), tickfont=dict(color='white')),
                margin=dict(t=10, b=10, l=10, r=10),
                height=350
            )
            st.plotly_chart(fig_fail, use_container_width=True)
        else:
            st.success("🎉 No job failures logged within the filtered date range!")
    else:
        st.caption("No data to plot")

st.markdown("<br>", unsafe_allow_html=True)

# --- EMAIL ALERT SIMULATOR & ACTION CENTER ---
st.subheader("🚨 Incident Management & Simulation")
alert_box_col1, alert_box_col2 = st.columns([2, 1])

with alert_box_col1:
    st.markdown("""
    **Simulated Incident Alerting System**  
    In a production setting, this module connects to an SMTP relay or PagerDuty API. In this dashboard, 
    you can trigger a simulated email dispatch to see the notification that would be dispatched to the on-call engineer 
    in response to critical system anomalies.
    """)
    
with alert_box_col2:
    if st.button("📢 Simulate Email Alert Dispatch", type="primary", use_container_width=True):
        # Scan for critical anomalies to construct a report
        critical_anomalies = [a for a in anomalies if a['severity'] == 'Critical'] if 'anomalies' in locals() else []
        
        st.toast("Dispatched SRE Alert Notification!", icon="📧")
        
        # Display simulated email box
        st.markdown("### 📧 Outbox Simulation (SRE Dispatch)")
        email_recipient = "sre-oncall@company.com"
        email_subject = f"CRITICAL ALERT: {len(critical_anomalies)} Cron Anomalies Detected" if critical_anomalies else "ALERT NOTICE: Cron-Job Health Dashboard Check"
        
        email_body = f"""
        **To**: `{email_recipient}`  
        **Subject**: `[{email_subject}]`  
        **Timestamp**: `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`  
        
        ---
        **Dear SRE Team,**
        
        The automated SRE Cron Anomaly Engine has detected events requiring immediate review.
        
        **Active Incident Summary:**
        """
        if critical_anomalies:
            for item in critical_anomalies:
                email_body += f"\n- **CRITICAL**: Job `{item['job_name']}` reports `{item['type']}`. Details: {item['message']}"
        else:
            email_body += "\n- *System Alert*: No critical failure loops active. Minor warnings or schedules should be reviewed in the main UI."
            
        email_body += f"\n\n👉 **Access SRE Panel**: [Cron-Job Health Dashboard](http://localhost:8501)  \n\n*This is an automated simulation from the Cron-Job Health Dashboard.*"
        
        st.info(email_body)

# --- DETAILED LOGS TABLE WITH CSV EXPORT ---
st.subheader("📋 Historical Execution Logs")

if not df_logs.empty:
    # Columns to show in the table
    display_df = df_logs[['id', 'job_name', 'start_time', 'end_time', 'duration', 'status', 'exit_code', 'error_message']]
    
    # Text search on logs
    search_query = st.text_input("🔍 Search Logs by Job Name or Error Message", "")
    if search_query:
        display_df = display_df[
            display_df['job_name'].str.contains(search_query, case=False) |
            display_df['error_message'].str.contains(search_query, case=False, na=False)
        ]
        
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    # Export to CSV action
    csv_data = display_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Export Filtered Logs to CSV",
        data=csv_data,
        file_name=f"cron_logs_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime='text/csv',
    )
else:
    st.info("No logs are currently available.")
