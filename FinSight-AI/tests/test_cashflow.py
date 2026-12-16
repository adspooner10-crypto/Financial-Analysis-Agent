
import pandas as pd
import pytest

from src.analytics.cashflow import calculate_monthly_cash_flow


@pytest.fixture
def cashflow_data():
    return pd.DataFrame([
        {
            "profile_type": "personal",
            "transaction_date": "2025-01-05",
            "direction": "income",
            "amount": 5000.00,
        },
        {
            "profile_type": "personal",
            "transaction_date": "2025-01-10",
            "direction": "expense",
            "amount": 2000.00,
        },
        {
            "profile_type": "personal",
            "transaction_date": "2025-02-05",
            "direction": "income",
            "amount": 5000.00,
        },
        {
            "profile_type": "personal",
            "transaction_date": "2025-02-10",
            "direction": "expense",
            "amount": 3000.00,
        },
        {
            "profile_type": "business",
            "transaction_date": "2025-01-15",
            "direction": "income",
            "amount": 10000.00,
        },
    ])


def test_monthly_cash_flow(cashflow_data):
    result = calculate_monthly_cash_flow(
        cashflow_data, "personal"
    )

    assert len(result) == 2
    assert result[0]["month"] == "2025-01"
    assert result[0]["total_income"] == 5000.00
    assert result[0]["total_expenses"] == 2000.00
    assert result[0]["net_cash_flow"] == 3000.00


def test_cumulative_cash_flow(cashflow_data):
    result = calculate_monthly_cash_flow(
        cashflow_data, "personal"
    )

    assert result[0]["cumulative_net_cash_flow"] == 3000.00
    assert result[1]["cumulative_net_cash_flow"] == 5000.00


def test_business_cash_flow(cashflow_data):
    result = calculate_monthly_cash_flow(
        cashflow_data, "business"
    )

    assert len(result) == 1
    assert result[0]["total_income"] == 10000.00
    assert result[0]["net_cash_flow"] == 10000.00


def test_invalid_profile(cashflow_data):
    with pytest.raises(ValueError):
        calculate_monthly_cash_flow(
            cashflow_data, "unknown"
        )
