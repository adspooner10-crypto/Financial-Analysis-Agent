
import pytest

from src.agents.graph import analyze_financial_scenario


@pytest.fixture
def personal_data():
    expenses = [
        {"category": "groceries", "amount": 5063.47},
        {"category": "rent", "amount": 17356.62},
        {"category": "transportation", "amount": 2776.71},
    ]

    summary = {
        "total_income": 60712.20,
        "total_expenses": 34188.48,
        "net_cash_flow": 26523.72,
    }

    return expenses, summary


@pytest.fixture
def business_data():
    expenses = [
        {"category": "payroll", "amount": 56155.40},
        {"category": "office", "amount": 8933.20},
        {"category": "marketing", "amount": 7732.23},
    ]

    summary = {
        "total_income": 419906.44,
        "total_expenses": 87764.40,
        "net_cash_flow": 332142.04,
    }

    return expenses, summary


def test_personal_grocery_reduction(personal_data):
    expenses, summary = personal_data

    result = analyze_financial_scenario(
        "What if I reduce groceries by 15%?",
        "personal",
        expenses,
        summary,
    )

    assert "$759.52" in result
    assert "$33,428.96" in result
    assert "$27,283.24" in result


def test_business_payroll_reduction(business_data):
    expenses, summary = business_data

    result = analyze_financial_scenario(
        "What if I reduce payroll by 10%?",
        "business",
        expenses,
        summary,
    )

    assert "$5,615.54" in result
    assert "$82,148.86" in result
    assert "$337,757.58" in result


def test_zero_percent_rejected(personal_data):
    expenses, summary = personal_data

    result = analyze_financial_scenario(
        "What if I reduce groceries by 0%?",
        "personal",
        expenses,
        summary,
    )

    assert "no more than 100%" in result


def test_over_100_percent_rejected(personal_data):
    expenses, summary = personal_data

    result = analyze_financial_scenario(
        "What if I reduce groceries by 150%?",
        "personal",
        expenses,
        summary,
    )

    assert "no more than 100%" in result


def test_missing_percentage_rejected(personal_data):
    expenses, summary = personal_data

    result = analyze_financial_scenario(
        "What if I reduce groceries?",
        "personal",
        expenses,
        summary,
    )

    assert "specify a percentage" in result


def test_unsupported_category(personal_data):
    expenses, summary = personal_data

    result = analyze_financial_scenario(
        "What if I reduce entertainment by 15%?",
        "personal",
        expenses,
        summary,
    )

    assert "couldn't identify the expense category" in result
