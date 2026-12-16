# FinSight AI — Financial Intelligence Platform

An end-to-end financial analytics platform built with Python, PostgreSQL, LangGraph, FastAPI, and Streamlit. FinSight AI transforms financial transaction data into actionable insights through automated data validation, financial analytics, forecasting, and interactive what-if scenario analysis.

## Project Overview

FinSight AI provides personal and business financial analysis through a unified application. It combines data engineering, analytics, backend API development, and an interactive dashboard.

The project uses synthetic financial transaction data for demonstration purposes.

## Key Features

- **Financial Data Engineering:** Ingests personal and business transaction datasets into PostgreSQL.
- **Data Quality Validation:** Checks transaction validity, duplicate records, missing values, and invalid amounts.
- **Financial Analytics:** Calculates income, expenses, net cash flow, category breakdowns, and financial ratios.
- **Forecasting:** Generates baseline financial projections using historical trends.
- **Scenario Analysis:** Models potential expense reductions and calculates estimated savings and revised cash flow.
- **Financial Assistant:** Uses deterministic question routing and financial tools to answer supported financial questions.
- **REST API:** Exposes financial analysis functionality through FastAPI.
- **Interactive Dashboard:** Provides financial visualizations, KPI summaries, and what-if analysis through Streamlit.
- **Automated Testing:** Includes a pytest suite and GitHub Actions CI workflow.

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Agent Framework | LangGraph |
| API | FastAPI, Uvicorn |
| Dashboard | Streamlit, Plotly |
| Containerization | Docker, Docker Compose |
| Testing | Pytest |
| CI/CD | GitHub Actions |
| Version Control | Git, GitHub |

## Architecture

```text
Synthetic Financial Data
          |
          v
  Data Ingestion
          |
          v
 Data Quality Validation
          |
          v
     PostgreSQL
          |
          v
 Financial Analytics
          |
          v
 Financial Tools
          |
          v
 Deterministic Agent Routing
          |
     +----+----+
     |         |
     v         v
  FastAPI   Streamlit
     |         |
     +----+----+
          |
   Financial Insights
```

## Application Capabilities

### Financial Overview
- Income and expense summaries
- Net cash flow analysis
- Monthly financial trends
- Expense category visualizations
- Baseline forecasting

### What-If Analysis
- Select an expense category
- Apply a hypothetical percentage reduction
- Estimate annual and monthly savings
- Calculate revised expenses and cash flow

### Financial Assistant
- Financial summary questions
- Expense category questions
- Monthly cash flow questions
- Forecasting questions
- Supported expense-reduction scenarios

**Implementation note:** The current assistant uses deterministic routing and financial tools. Live LLM-powered reasoning is not enabled in the default development configuration.

## Running Locally

### Prerequisites
- Python 3.11+
- Docker Desktop
- Git

### 1. Clone the repository

```bash
git clone https://github.com/sharp7joe97-sys/Financial-Analysis-Agent.git
cd Financial-Analysis-Agent/FinSight-AI
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference. Configure the PostgreSQL connection settings for your environment.

Do not commit `.env` or expose database credentials.

### 5. Start PostgreSQL

From the project directory:

```bash
docker compose up -d
```

### 6. Launch the dashboard

```bash
streamlit run app/dashboard.py
```

### 7. Launch the API

In a separate terminal:

```bash
uvicorn src.api.main:app --reload
```

API documentation is available at:

`http://localhost:8000/docs`

The Streamlit dashboard is available at:

`http://localhost:8501`

## Testing

Run the test suite from the project directory:

```bash
pytest -v
```

The project has **37 passing tests** in the current development environment.

GitHub Actions automatically runs the test suite on pushes and pull requests targeting `main`.

## Project Structure

```text
FinSight-AI/
├── app/
│   ├── chat.py
│   └── dashboard.py
├── data/
├── src/
│   ├── agents/
│   ├── analytics/
│   ├── api/
│   ├── database/
│   └── ingestion/
├── tests/
├── .env.example
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Development Status

- [x] Project foundation
- [x] Financial data ingestion and validation
- [x] PostgreSQL integration
- [x] Financial analytics and forecasting
- [x] Financial assistant and scenario analysis
- [x] FastAPI backend
- [x] Streamlit dashboard
- [x] Automated tests
- [x] GitHub Actions CI/CD
- [ ] Optional cloud deployment

## Author

Developed by **Joe Sharp**

GitHub: https://github.com/sharp7joe97-sys

---

*FinSight AI is a portfolio and educational project using synthetic financial data. Its forecasts and scenario calculations are illustrative and are not professional financial advice.*