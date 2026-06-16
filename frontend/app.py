import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import os
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Client Insights Portal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Backend service configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:5000")

# Custom styling for glassmorphic elements and modern look
st.markdown("""
<style>
    /* Premium font and main layout improvements */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Title gradient */
    .title-gradient {
        background: linear-gradient(135deg, #6366F1 0%, #A855F7 50%, #EC4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
        font-size: 2.8rem;
        margin-bottom: 0.2rem;
    }
    
    /* Connection Badge */
    .status-badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
        text-align: center;
        margin-bottom: 1rem;
    }
    
    /* Custom KPI Cards */
    .kpi-container {
        display: flex;
        gap: 1.5rem;
        margin-bottom: 2rem;
        flex-wrap: wrap;
    }
    
    .kpi-card {
        flex: 1;
        min-width: 200px;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    
    .kpi-card:hover {
        transform: translateY(-4px);
        border-color: rgba(99, 102, 241, 0.4);
    }
    
    .kpi-label {
        font-size: 0.85rem;
        font-weight: 500;
        color: #9CA3AF;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .kpi-value {
        font-size: 2rem;
        font-weight: 700;
        margin-top: 0.5rem;
        color: #F9FAFB;
    }
    
    .kpi-subtext {
        font-size: 0.75rem;
        color: #6B7280;
        margin-top: 0.25rem;
    }
    
    /* Card borders/styling in Light mode */
    @media (prefers-color-scheme: light) {
        .kpi-card {
            background: rgba(255, 255, 255, 0.8);
            border: 1px solid rgba(0, 0, 0, 0.08);
            box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.04);
        }
        .kpi-value {
            color: #111827;
        }
        .kpi-label {
            color: #4B5563;
        }
    }
</style>
""", unsafe_allow_html=True)

# Helper functions to query the backend
def check_health():
    try:
        r = requests.get(f"{BACKEND_URL}/api/health", timeout=3)
        return r.status_code == 200, r.json()
    except Exception:
        return False, None

def get_clients(filters=None):
    try:
        r = requests.get(f"{BACKEND_URL}/api/clients", params=filters, timeout=5)
        if r.status_code == 200:
            return pd.DataFrame(r.json())
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error fetching clients: {e}")
        return pd.DataFrame()

def get_analysis():
    try:
        r = requests.get(f"{BACKEND_URL}/api/analysis", timeout=5)
        if r.status_code == 200:
            return r.json()
        return None
    except Exception as e:
        st.error(f"Error fetching analysis summary: {e}")
        return None

def ingest_clients(client_data):
    try:
        r = requests.post(f"{BACKEND_URL}/api/clients", json=client_data, timeout=5)
        return r.status_code == 201, r.json()
    except Exception as e:
        return False, str(e)

# Check backend status
is_healthy, health_data = check_health()

# Main Title Section
st.markdown('<div class="title-gradient">Client Insights & Retention Portal</div>', unsafe_allow_html=True)

if is_healthy:
    st.markdown('<div class="status-badge" style="background-color: rgba(16, 185, 129, 0.15); color: #10B981; border: 1px solid rgba(16, 185, 129, 0.3);">🟢 API Connected</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="status-badge" style="background-color: rgba(239, 68, 68, 0.15); color: #EF4444; border: 1px solid rgba(239, 68, 68, 0.3);">🔴 API Offline</div>', unsafe_allow_html=True)
    st.error(f"Could not connect to Node.js backend at **{BACKEND_URL}**. Please check if the backend service is running.")
    st.info("💡 **Troubleshooting**: If running with docker-compose, wait a few seconds for Node.js to spin up. If running locally, start the backend with `npm start` in the `backend/` directory.")
    if st.button("🔄 Try Reconnecting"):
        st.rerun()
    st.stop()

# ----------------- SIDEBAR FILTER CONTROLS -----------------
st.sidebar.image("https://img.icons8.com/isometric/512/database.png", width=80)
st.sidebar.title("Configuration & Filters")

# Ingestion mock generator
st.sidebar.subheader("Quick Ingestion Tools")
if st.sidebar.button("⚡ Ingest 5 Mock Clients"):
    mock_clients = [
        {"name": "Dynacorp Ltd", "revenue": 115000, "churnRisk": 0.28, "segment": "Enterprise", "industry": "Finance"},
        {"name": "Spectre Media", "revenue": 24000, "churnRisk": 0.81, "segment": "SMB", "industry": "Education"},
        {"name": "LexCorp", "revenue": 340000, "churnRisk": 0.08, "segment": "Enterprise", "industry": "Tech"},
        {"name": "Cyberlife", "revenue": 92000, "churnRisk": 0.42, "segment": "Mid-Market", "industry": "Healthcare"},
        {"name": "Weyland-Yutani", "revenue": 480000, "churnRisk": 0.03, "segment": "Enterprise", "industry": "Tech"}
    ]
    success, res = ingest_clients(mock_clients)
    if success:
        st.sidebar.success(res.get("message", "Ingested successfully!"))
        st.rerun()
    else:
        st.sidebar.error(f"Ingestion failed: {res}")

st.sidebar.markdown("---")
st.sidebar.subheader("Data Filters")

# Fetch full client list to populate filter limits dynamically
raw_df = get_clients()

if not raw_df.empty:
    # Segments list
    available_segments = sorted(raw_df['segment'].unique())
    selected_segments = st.sidebar.multiselect(
        "Client Segments",
        options=available_segments,
        default=available_segments
    )

    # Industries list
    available_industries = sorted(raw_df['industry'].unique())
    selected_industries = st.sidebar.multiselect(
        "Industries",
        options=available_industries,
        default=available_industries
    )

    # Churn Risk Categories
    risk_options = ["Low (0-30%)", "Medium (30-70%)", "High (70-100%)"]
    selected_risk_cats = st.sidebar.multiselect(
        "Churn Risk Categories",
        options=risk_options,
        default=risk_options
    )

    # Revenue Slider
    min_rev = float(raw_df['revenue'].min())
    max_rev = float(raw_df['revenue'].max())
    revenue_range = st.sidebar.slider(
        "Revenue Range (ARR)",
        min_value=min_rev,
        max_value=max_rev,
        value=(min_rev, max_rev),
        format="$%,.0f"
    )
else:
    selected_segments = []
    selected_industries = []
    selected_risk_cats = []
    revenue_range = (0.0, 1000000.0)

# Fetch latest analytics aggregate summary
analysis_summary = get_analysis()

# ----------------- MAIN PORTAL TABS -----------------
tab_dashboard, tab_clients = st.tabs(["📊 Analytics Dashboard", "📋 Client Registry & Ingestion"])

# Helper to filter pandas DataFrame client-side (for matched sync with filters)
def filter_dataframe(df):
    if df.empty:
        return df
    
    # Filter by segment
    if selected_segments:
        df = df[df['segment'].isin(selected_segments)]
    
    # Filter by industry
    if selected_industries:
        df = df[df['industry'].isin(selected_industries)]
        
    # Filter by revenue
    df = df[(df['revenue'] >= revenue_range[0]) & (df['revenue'] <= revenue_range[1])]
    
    # Filter by risk category
    def map_risk_to_cat(risk):
        if risk < 0.3: return "Low (0-30%)"
        if risk < 0.7: return "Medium (30-70%)"
        return "High (70-100%)"
        
    df['risk_cat'] = df['churnRisk'].apply(map_risk_to_cat)
    if selected_risk_cats:
        df = df[df['risk_cat'].isin(selected_risk_cats)]
        
    return df

# Filter the raw clients for our dashboards
filtered_df = filter_dataframe(raw_df)

with tab_dashboard:
    if analysis_summary and not filtered_df.empty:
        # Display Glassmorphic KPI Cards
        # Calculate local KPI numbers based on current filters for better interaction
        local_total_rev = filtered_df['revenue'].sum()
        local_avg_risk = filtered_df['churnRisk'].mean() * 100
        local_client_count = len(filtered_df)
        local_avg_rev = filtered_df['revenue'].mean()
        
        st.markdown(f"""
        <div class="kpi-container">
            <div class="kpi-card">
                <div class="kpi-label">Active Clients</div>
                <div class="kpi-value">{local_client_count}</div>
                <div class="kpi-subtext">Filtered count / {analysis_summary.get('clientCount')} total</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Annual Recurring Revenue</div>
                <div class="kpi-value">${local_total_rev:,.2f}</div>
                <div class="kpi-subtext">Sum of active client contracts</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Average ARR</div>
                <div class="kpi-value">${local_avg_rev:,.2f}</div>
                <div class="kpi-subtext">Revenue per client average</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Avg Churn Risk</div>
                <div class="kpi-value" style="background: linear-gradient(45deg, #EF4444, #F59E0B); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{local_avg_risk:.1f}%</div>
                <div class="kpi-subtext">Risk coefficient indicator</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Charts Row 1
        col_charts_1, col_charts_2 = st.columns(2)
        
        with col_charts_1:
            st.subheader("Revenue by Segment")
            segment_data = filtered_df.groupby('segment')['revenue'].sum().reset_index()
            fig_segment = px.bar(
                segment_data, 
                x='segment', 
                y='revenue',
                color='segment',
                color_discrete_sequence=px.colors.qualitative.Pastel,
                labels={'revenue': 'Total Revenue ($)', 'segment': 'Segment'},
                text_auto='.2s'
            )
            fig_segment.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=20, r=20, t=20, b=20),
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
                showlegend=False
            )
            st.plotly_chart(fig_segment, use_container_width=True)
            
        with col_charts_2:
            st.subheader("Churn Risk Distribution")
            risk_counts = filtered_df['risk_cat'].value_index = filtered_df.groupby('risk_cat').size().reset_index(name='count')
            # Order categories properly
            risk_order = {"Low (0-30%)": 0, "Medium (30-70%)": 1, "High (70-100%)": 2}
            risk_counts['order'] = risk_counts['risk_cat'].map(risk_order)
            risk_counts = risk_counts.sort_values('order')
            
            fig_risk = px.pie(
                risk_counts,
                values='count',
                names='risk_cat',
                color='risk_cat',
                color_discrete_map={
                    "Low (0-30%)": "#10B981",
                    "Medium (30-70%)": "#F59E0B",
                    "High (70-100%)": "#EF4444"
                },
                hole=0.4
            )
            fig_risk.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=20, r=20, t=20, b=20)
            )
            st.plotly_chart(fig_risk, use_container_width=True)
            
        # Row 2 Scatter Plot
        st.markdown("---")
        st.subheader("Risk Matrix (Revenue vs. Churn Risk)")
        st.write("Clients in the **top-right** quadrant are high-revenue and high-risk. Focus retention efforts here.")
        
        fig_scatter = px.scatter(
            filtered_df,
            x='churnRisk',
            y='revenue',
            color='segment',
            size='revenue',
            hover_name='name',
            hover_data=['industry', 'joinedDate', 'lastActive'],
            labels={'churnRisk': 'Churn Risk Score', 'revenue': 'Revenue (ARR)'},
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        
        # Add risk zone shading or lines
        fig_scatter.add_vline(x=0.3, line_dash="dash", line_color="#F59E0B", opacity=0.7)
        fig_scatter.add_vline(x=0.7, line_dash="dash", line_color="#EF4444", opacity=0.7)
        
        fig_scatter.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)', range=[-0.05, 1.05]),
            yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
            margin=dict(l=20, r=20, t=20, b=20)
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
    else:
        st.info("📥 No client data available. Please generate mock clients in the sidebar or ingest client records to start analyzing.")

with tab_clients:
    # Split client registry and manual ingestion
    col_reg, col_ing = st.columns([2, 1])
    
    with col_reg:
        st.subheader("Client Directory")
        if not filtered_df.empty:
            # Format display copy
            display_df = filtered_df.copy()
            display_df['revenue'] = display_df['revenue'].map('${:,.2f}'.format)
            display_df['churnRisk'] = display_df['churnRisk'].apply(lambda x: f"{x*100:.1f}%")
            
            # Show table
            st.dataframe(
                display_df[['id', 'name', 'segment', 'industry', 'revenue', 'churnRisk', 'joinedDate', 'lastActive']],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No records matched your filter criteria.")
            
    with col_ing:
        st.subheader("Register New Client")
        with st.form("ingestion_form", clear_on_submit=True):
            new_name = st.text_input("Company/Client Name", placeholder="e.g. Wayne Corp")
            new_revenue = st.number_input("Annual Revenue (ARR in USD)", min_value=0.0, value=50000.0, step=5000.0)
            new_risk = st.slider("Churn Risk Probability", min_value=0.0, max_value=1.0, value=0.2, step=0.05)
            new_segment = st.selectbox("Market Segment", ["SMB", "Mid-Market", "Enterprise"])
            new_industry = st.selectbox("Industry Vertical", ["Tech", "Finance", "Healthcare", "Retail", "Education", "Other"])
            
            submitted = st.form_submit_value = st.form_submit_button("Add Client")
            if submitted:
                if not new_name.strip():
                    st.error("Client name cannot be empty.")
                else:
                    new_client = {
                        "name": new_name,
                        "revenue": new_revenue,
                        "churnRisk": new_risk,
                        "segment": new_segment,
                        "industry": new_industry
                    }
                    success, res = ingest_clients(new_client)
                    if success:
                        st.success(f"Client '{new_name}' ingested successfully!")
                        st.rerun()
                    else:
                        st.error(f"Ingestion failed: {res}")
