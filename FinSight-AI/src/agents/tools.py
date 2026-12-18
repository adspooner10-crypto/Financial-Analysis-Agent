
import json
from contextlib import contextmanager
from contextvars import ContextVar

import pandas as pd
from sqlalchemy import text
from langchain_core.tools import tool

from src.database.connection import get_engine
from src.analytics.profitability import (
    calculate_financial_summary,
    calculate_category_breakdown,
)
from src.analytics.cashflow import calculate_monthly_cash_flow
from src.analytics.forecasting import forecast_financial_performance


_request_data = ContextVar("request_financial_data", default=None)


@contextmanager
def use_financial_data(transactions):
    """Provide an isolated, user-scoped snapshot for one agent execution."""
    data = pd.DataFrame(transactions)
    if not data.empty:
        data["amount"] = pd.to_numeric(data["amount"], errors="raise")
    token = _request_data.set(data)
    try:
        yield
    finally:
        _request_data.reset(token)


def load_financial_data():
    """Load financial transactions from PostgreSQL."""

    request_data = _request_data.get()
    if request_data is not None:
        if request_data.empty:
            raise ValueError("No financial transactions found.")
        return request_data.copy()

    engine = get_engine()

    try:
        with engine.connect() as connection:
            df = pd.read_sql(
                text("SELECT * FROM financial_transactions"),
                connection
            )
    finally:
        engine.dispose()

    if df.empty:
        raise ValueError("No financial transactions found.")

    return df


def validate_profile(profile_type: str):
    """Validate the requested financial profile."""

    profile_type = profile_type.lower().strip()

    if profile_type not in ["personal", "business"]:
        raise ValueError(
            "Profile must be personal or business."
        )

    return profile_type


@tool
def get_financial_summary(profile_type: str) -> str:
    """Retrieve total income, expenses, and net cash flow."""

    profile = validate_profile(profile_type)
    df = load_financial_data()

    result = calculate_financial_summary(df, profile)

    return json.dumps(result, default=str)


@tool
def get_category_breakdown(profile_type: str) -> str:
    """Retrieve income and expense totals by category."""

    profile = validate_profile(profile_type)
    df = load_financial_data()

    result = calculate_category_breakdown(df, profile)

    return json.dumps(result, default=str)


@tool
def get_monthly_cash_flow(profile_type: str) -> str:
    """Retrieve monthly income, expenses, and cash flow."""

    profile = validate_profile(profile_type)
    df = load_financial_data()

    result = calculate_monthly_cash_flow(df, profile)

    return json.dumps(result, default=str)


@tool
def get_financial_forecast(
    profile_type: str,
    forecast_months: int = 3
) -> str:
    """Forecast future income, expenses, and net cash flow."""

    profile = validate_profile(profile_type)
    df = load_financial_data()

    result = forecast_financial_performance(
    df,
    profile,
    forecast_months,
    forecast_mode="current_date"
)

    return json.dumps(result, default=str)


FINANCIAL_TOOLS = [
    get_financial_summary,
    get_category_breakdown,
    get_monthly_cash_flow,
    get_financial_forecast,
]
