
import pandas as pd
import pytest

from src.analytics.profitability import (
    calculate_financial_summary,
    calculate_category_breakdown,
)


@pytest.fixture
def financial_data():
    return pd.DataFrame([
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
    ])


def test_business_profitability(financial_data):
    result = calculate_financial_summary(
        financial_data, "business"
    )

    assert result["total_income"] == 10000.00
    assert result["total_expenses"] == 4000.00
    assert result["net_cash_flow"] == 6000.00
    assert result["operating_margin"] == 60.0


def test_personal_savings_rate(financial_data):
    result = calculate_financial_summary(
        financial_data, "personal"
    )

    assert result["total_income"] == 5000.00
    assert result["total_expenses"] == 1500.00
    assert result["net_cash_flow"] == 3500.00
    assert result["savings_rate"] == 70.0


def test_invalid_profile(financial_data):
    with pytest.raises(ValueError):
        calculate_financial_summary(
            financial_data, "unknown"
        )


def test_category_breakdown(financial_data):
    result = calculate_category_breakdown(
        financial_data, "personal"
    )

    assert len(result) == 2

    categories = {
        item["category"]: item["amount"]
        for item in result
    }

    assert categories["rent"] == 1500.00
    assert categories["salary"] == 5000.00
