
import os
import sys
import json

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.agents.tools import (
    get_financial_summary,
    get_category_breakdown,
    get_monthly_cash_flow,
    get_financial_forecast,
)

from app.chat import render_chat


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="FinSight AI | Financial Intelligence",
    page_icon="💹",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0B1120;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #263244;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: #F8FAFC !important;
}

p, label {
    color: #CBD5E1;
}

[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #172235,
        #111827
    );
    border: 1px solid #29384D;
    padding: 20px;
    border-radius: 14px;
}

[data-testid="stMetricLabel"] {
    color: #94A3B8 !important;
}

[data-testid="stMetricValue"] {
    color: #F8FAFC !important;
}

[data-testid="stMetricDelta"] {
    color: #34D399 !important;
}

div[data-testid="stPlotlyChart"] {
    background-color: #111827;
    border: 1px solid #29384D;
    border-radius: 14px;
    padding: 10px;
}

.stButton > button {
    background-color: #10B981;
    color: #07111F;
    border: none;
    border-radius: 8px;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #34D399;
    color: #07111F;
}

hr {
    border-color: #29384D;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 💹 FinSight AI")

    st.caption("FINANCIAL INTELLIGENCE PLATFORM")

    st.divider()

    profile = st.selectbox(
        "Financial Profile",
        ["personal", "business"],
    )

    st.divider()

    st.markdown("### Navigation")

    page = st.radio(
    "Select a page",
    [
        "Financial Overview",
        "What-If Analysis",
        "AI Financial Assistant",
    ],
    label_visibility="collapsed",
)

    st.divider()

    st.markdown("### Platform Status")

    st.success("Database Connected")
    st.success("Analytics Engine Active")
    st.success("Financial Agent Online")

    st.caption("FinSight AI | Development Mode")


# --------------------------------------------------
# LOAD FINANCIAL DATA
# --------------------------------------------------

@st.cache_data(ttl=60)
def load_dashboard_data(profile_type):

    summary = json.loads(
        get_financial_summary.invoke({
            "profile_type": profile_type
        })
    )

    categories = json.loads(
        get_category_breakdown.invoke({
            "profile_type": profile_type
        })
    )

    monthly = json.loads(
        get_monthly_cash_flow.invoke({
            "profile_type": profile_type
        })
    )

    forecast = json.loads(
        get_financial_forecast.invoke({
            "profile_type": profile_type,
            "forecast_months": 3
        })
    )

    return summary, categories, monthly, forecast


try:
    summary, categories, monthly, forecast = (
        load_dashboard_data(profile)
    )

except Exception as error:
    st.error(f"Unable to load financial data: {error}")
    st.stop()


# --------------------------------------------------
# PAGE: FINANCIAL OVERVIEW
# --------------------------------------------------

if page == "Financial Overview":

    st.markdown(
        "# Financial Overview"
    )

    st.caption(
        f"Your {profile} financial performance at a glance."
    )

    st.divider()

    income = summary["total_income"]
    expenses = summary["total_expenses"]
    net_cash_flow = summary["net_cash_flow"]

    # KPI CARDS

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Income",
        f"${income:,.2f}",
    )

    col2.metric(
        "Total Expenses",
        f"${expenses:,.2f}",
    )

    col3.metric(
        "Net Cash Flow",
        f"${net_cash_flow:,.2f}",
    )

    if profile == "personal":

        col4.metric(
            "Savings Rate",
            f"{summary['savings_rate']:.2f}%",
        )

    else:

        col4.metric(
            "Operating Margin",
            f"{summary['operating_margin']:.2f}%",
        )

    st.divider()

    # MONTHLY CASH FLOW

    st.markdown("## Cash Flow Performance")

    monthly_df = pd.DataFrame(monthly)

    cashflow_chart = px.line(
        monthly_df,
        x="month",
        y=[
            "total_income",
            "total_expenses",
            "net_cash_flow",
        ],
        markers=True,
        template="plotly_dark",
        color_discrete_sequence=[
            "#10B981",
            "#F87171",
            "#60A5FA",
        ],
        labels={
            "value": "Amount ($)",
            "month": "Month",
            "variable": "Financial Metric",
        },
    )

    cashflow_chart.update_layout(
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#E2E8F0",
        legend_title_text="",
        margin=dict(l=20, r=20, t=30, b=20),
    )

    st.plotly_chart(
        cashflow_chart,
        use_container_width=True,
    )

    st.divider()

    # CATEGORY ANALYSIS

    st.markdown("## Expense Analysis")

    expense_df = pd.DataFrame([
        item for item in categories
        if item["direction"] == "expense"
    ])

    col1, col2 = st.columns(2)

    with col1:

        category_chart = px.pie(
            expense_df,
            names="category",
            values="amount",
            hole=0.55,
            template="plotly_dark",
            color_discrete_sequence=px.colors.qualitative.Set2,
        )

        category_chart.update_layout(
            paper_bgcolor="#111827",
            plot_bgcolor="#111827",
            font_color="#E2E8F0",
            margin=dict(l=10, r=10, t=30, b=10),
        )

        st.plotly_chart(
            category_chart,
            use_container_width=True,
        )

    with col2:

        st.markdown("### Expense Breakdown")

        expense_df = expense_df.sort_values(
            "amount",
            ascending=False,
        )

        expense_df["amount"] = expense_df["amount"].map(
            lambda value: f"${value:,.2f}"
        )

        st.dataframe(
            expense_df,
            use_container_width=True,
            hide_index=True,
        )

    st.divider()

    # FINANCIAL FORECAST

    st.markdown("## Financial Forecast")

    forecast_df = pd.DataFrame(forecast)

    forecast_chart = px.bar(
        forecast_df,
        x="forecast_month",
        y=[
            "predicted_income",
            "predicted_expenses",
            "predicted_net_cash_flow",
        ],
        barmode="group",
        template="plotly_dark",
        color_discrete_sequence=[
            "#10B981",
            "#F87171",
            "#60A5FA",
        ],
        labels={
            "value": "Projected Amount ($)",
            "forecast_month": "Forecast Month",
            "variable": "Financial Metric",
        },
    )

    forecast_chart.update_layout(
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#E2E8F0",
        margin=dict(l=20, r=20, t=30, b=20),
    )

    st.plotly_chart(
        forecast_chart,
        use_container_width=True,
    )

    st.caption(
        "Forecasts are estimates based on historical synthetic "
        "transaction data, not guaranteed financial outcomes."
    )


# --------------------------------------------------
# PAGE: AI FINANCIAL ASSISTANT
# --------------------------------------------------


elif page == "What-If Analysis":

    st.markdown("# What-If Financial Analysis")

    st.caption(
        "Model expense reductions and see how they could "
        "impact your financial position."
    )

    st.divider()

    # Get available expense categories
    scenario_expenses = [
        item for item in categories
        if item["direction"] == "expense"
    ]

    scenario_expenses.sort(
        key=lambda item: item["amount"],
        reverse=True,
    )

    category_names = [
        item["category"]
        for item in scenario_expenses
    ]

    # User controls
    col1, col2 = st.columns(2)

    with col1:
        selected_category = st.selectbox(
            "Select expense category",
            category_names,
            format_func=lambda value: value.replace(
                "_", " "
            ).title(),
        )

    with col2:
        reduction = st.slider(
            "Expense reduction (%)",
            min_value=1,
            max_value=100,
            value=15,
            step=1,
        )

    # Find selected category amount
    selected_item = next(
        item for item in scenario_expenses
        if item["category"] == selected_category
    )

    current_category_expense = selected_item["amount"]

    # Scenario calculations
    annual_savings = (
        current_category_expense * reduction / 100
    )

    monthly_savings = annual_savings / 12

    current_expenses = summary["total_expenses"]
    current_income = summary["total_income"]
    current_net_cash_flow = summary["net_cash_flow"]

    revised_expenses = current_expenses - annual_savings

    revised_net_cash_flow = (
        current_net_cash_flow + annual_savings
    )

    revised_margin = (
        revised_net_cash_flow / current_income * 100
        if current_income > 0
        else 0
    )

    revised_category_expense = (
        current_category_expense - annual_savings
    )

    # Results
    st.divider()

    st.markdown("## Projected Savings")

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Monthly Savings",
        f"${monthly_savings:,.2f}",
    )

    metric2.metric(
        "Annual Savings",
        f"${annual_savings:,.2f}",
    )

    metric3.metric(
        "Reduction",
        f"{reduction}%",
    )

    st.divider()

    st.markdown("## Financial Position Comparison")

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Revised Expenses",
        f"${revised_expenses:,.2f}",
        delta=f"-${annual_savings:,.2f}",
        delta_color="inverse",
    )

    metric2.metric(
        "Revised Net Cash Flow",
        f"${revised_net_cash_flow:,.2f}",
        delta=f"+${annual_savings:,.2f}",
    )

    metric3.metric(
        "Revised Cash Flow Margin",
        f"{revised_margin:.2f}%",
    )

    st.divider()

    # Comparison charts
    st.markdown("## Before vs. After")

    comparison_df = pd.DataFrame({
        "Scenario": ["Current", "After Reduction"],
        "Total Expenses": [
            current_expenses,
            revised_expenses,
        ],
        "Net Cash Flow": [
            current_net_cash_flow,
            revised_net_cash_flow,
        ],
    })

    comparison_long = comparison_df.melt(
        id_vars="Scenario",
        var_name="Metric",
        value_name="Amount",
    )

    comparison_chart = px.bar(
        comparison_long,
        x="Scenario",
        y="Amount",
        color="Metric",
        barmode="group",
        template="plotly_dark",
        color_discrete_sequence=[
            "#F87171",
            "#10B981",
        ],
        title="Current vs. Revised Financial Position",
    )

    comparison_chart.update_layout(
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#E2E8F0",
    )

    st.plotly_chart(
        comparison_chart,
        use_container_width=True,
    )

    # Selected category comparison
    category_comparison = pd.DataFrame({
        "Scenario": ["Current", "After Reduction"],
        "Expense": [
            current_category_expense,
            revised_category_expense,
        ],
    })

    category_chart = px.bar(
        category_comparison,
        x="Scenario",
        y="Expense",
        title=(
            f"{selected_category.replace('_', ' ').title()} "
            "Expense Comparison"
        ),
        template="plotly_dark",
        color="Scenario",
        color_discrete_sequence=[
            "#60A5FA",
            "#10B981",
        ],
    )

    category_chart.update_layout(
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#E2E8F0",
        showlegend=False,
    )

    st.plotly_chart(
        category_chart,
        use_container_width=True,
    )

    st.info(
        "This is a hypothetical scenario based on the historical "
        "transaction dataset. Monthly savings equal annual savings "
        "divided by 12. Actual results may differ."
    )


elif page == "AI Financial Assistant":

    st.markdown("# FinSight AI Assistant")

    st.caption(
        "Explore your financial data using natural-language questions."
    )

    render_chat()

    
