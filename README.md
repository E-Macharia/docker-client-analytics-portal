# Client Insights & Churn Analytics Portal

A containerized client analytics portal combining a **Node.js Express REST API backend** and a **Streamlit Python frontend** with interactive **Plotly dashboards**, multi-dimensional cohort filtering, and churn risk analysis. 

Orchestrated completely via **Docker Compose**.

## 📊 Features
* **Interactive KPI Metrics**: View real-time Active Clients, ARR, Avg ARR, and Average Churn Risk.
* **Risk Matrix (Revenue vs. Churn Risk)**: Hover-ready scatter plot mapping clients into quadrants to identify high-revenue, high-risk accounts.
* **Visual Breakdown Charts**: Plotly bar charts of Revenue by Segment and pie charts showing Churn Risk distribution.
* **Granular Filters**: Filter dataset by market segment (Enterprise, Mid-Market, SMB), industry vertical, revenue range, or churn risk.
* **Client Registry Registry & Ingestion**:
  * Form to manually register and ingest individual clients.
  * Ingest 5 mock client records in one click to seed data.
* **In-Memory Store**: Node.js backend managing clients in memory, pre-seeded with 15 mock client records.

## 🏗️ Architecture
```
User Browser --> (Port 8501) Streamlit Dashboard
                                     |
                                (REST API)
                                     v
                  (Port 5000) Express Backend API
                                     |
                              (In-Memory DB)
```

## 🚀 Quick Start (Docker Compose)
Ensure you have Docker and Docker Compose installed.

1. **Clone the repository**:
   ```bash
   git clone https://github.com/E-Macharia/docker-client-analytics-portal.git
   cd docker-client-analytics-portal
   ```

2. **Start the applications**:
   ```bash
   docker compose up -d
   ```

3. **Access the web application**:
   * Frontend Dashboard: [http://localhost:8501](http://localhost:8501)
   * Backend Health: [http://localhost:5000/api/health](http://localhost:5000/api/health)

4. **Shutdown services**:
   ```bash
   docker compose down
   ```

## 🛠️ REST API Endpoints (Node.js)
* `GET /api/health` - Check health status and active client count.
* `GET /api/clients` - List all clients. Supports optional filters: `?segment=...&riskCategory=...&industry=...`.
* `POST /api/clients` - Ingest client records (accepts a single client object or array of client objects).
* `GET /api/analysis` - Returns aggregate statistics and group breakdowns.
