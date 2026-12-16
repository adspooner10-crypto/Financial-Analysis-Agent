
import pandas as pd
import pytest

from src.analytics.financial_ratios import (
    calculate_financial_ratios,
    identify_top_expense_categories,
)


@pytest.fixture
def sample_data():
    return pd.DataFrame([
        {
            "profile_type": "personal",
            "direction": "income",
            "category": "salary",
            "amount": 5000.00,
        },
        {
            "profile_type": "personal",
            "direction": "expense",
            "category": "rent",
            "amount": 1500.00,
        },
        {
            "profile_type": "personal",
            "direction": "expense",
            "category": "groceries",
            "amount": 500.00,
        },
        {
            "profile_type": "business",
            "direction": "income",
            "category": "revenue",
            "amount": 10000.00,
        },
        {
            "profile_type": "business",
            "direction": "expense",
            "category": "payroll",
            "amount": 4000.00,
        },
    ])


def test_personal_financial_ratios(sample_data):
    result = calculate_financial_ratios(
        sample_data, "personal"
    )

    assert result["expense_ratio"] == 40.0
    assert result["net_cash_flow_ratio"] == 60.0


def test_business_financial_ratios(sample_data):
    result = calculate_financial_ratios(
        sample_data, "business"
    )

    assert result["expense_ratio"] == 40.0
    assert result["net_cash_flow_ratio"] == 60.0


def test_top_expense_categories(sample_data):
    result = identify_top_expense_categories(
        sample_data, "personal"
    )

    assert result[0]["category"] == "rent"
    assert result[0]["total_expenses"] == 1500.00


def test_invalid_profile(sample_data):
    with pytest.raises(ValueError):
        calculate_financial_ratios(
            sample_data, "unknown"
        )


def test_zero_income(sample_data):
    df = sample_data[
        sample_data["profile_type"] == "personal"
    ].copy()

    df = df[df["direction"] == "expense"]

    result = calculate_financial_ratios(df, "personal")

    assert result["expense_ratio"] is None
