
import pytest

from src.agents.advanced_analysis import (
    rank_expense_categories,
    identify_scenario_reductions,
    calculate_combined_scenario,
)


@pytest.fixture
def expense_items():
    return [
        {"category": "groceries", "amount": 5000.00},
        {"category": "rent", "amount": 17000.00},
        {"category": "transportation", "amount": 3000.00},
        {"category": "dining", "amount": 2000.00},
    ]


@pytest.fixture
def summary():
    return {
        "total_income": 60000.00,
        "total_expenses": 27000.00,
        "net_cash_flow": 33000.00,
    }


def test_rank_expenses_highest_first(expense_items):
    ranked = rank_expense_categories(expense_items)

    assert ranked[0]["category"] == "rent"
    assert ranked[1]["category"] == "groceries"
    assert ranked[2]["category"] == "transportation"


def test_identify_two_ranked_reductions(expense_items):
    question = (
        "Reduce my largest expense by 15% "
        "and my second-largest expense by 10%."
    )

    result = identify_scenario_reductions(
        question,
        expense_items,
    )

    assert len(result) == 2
    assert result[0]["category"] == "rent"
    assert result[0]["percentage"] == 15
    assert result[1]["category"] == "groceries"
    assert result[1]["percentage"] == 10


def test_combined_savings(expense_items, summary):
    question = (
        "Reduce my largest expense by 15% "
        "and my second-largest expense by 10%."
    )

    result = calculate_combined_scenario(
        question,
        expense_items,
        summary,
    )

    assert "$3,050.00" in result
    assert "$254.17" in result
    assert "$23,950.00" in result
    assert "$36,050.00" in result


def test_invalid_percentage_rejected(expense_items):
    question = "Reduce my largest expense by 150%."

    with pytest.raises(ValueError):
        identify_scenario_reductions(
            question,
            expense_items,
        )


def test_missing_ranked_reduction_rejected(expense_items):
    question = "Analyze my financial performance."

    with pytest.raises(ValueError):
        identify_scenario_reductions(
            question,
            expense_items,
        )


def test_insufficient_categories_rejected():
    expenses = [
        {"category": "rent", "amount": 1000.00}
    ]

    question = "Reduce my second-largest expense by 10%."

    with pytest.raises(ValueError):
        identify_scenario_reductions(
            question,
            expenses,
        )
