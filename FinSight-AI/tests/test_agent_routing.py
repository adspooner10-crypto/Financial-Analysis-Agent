from src.agents.graph import (
    select_financial_tool,
    get_requested_limit,
    is_scenario_question,
)


def test_summary_question():
    tool = select_financial_tool(
        "Give me my financial summary"
    )
    assert tool.name == "get_financial_summary"


def test_expense_question():
    tool = select_financial_tool(
        "Show my spending by category"
    )
    assert tool.name == "get_category_breakdown"


def test_monthly_cashflow_question():
    tool = select_financial_tool(
        "Show my monthly cash flow"
    )
    assert tool.name == "get_monthly_cash_flow"


def test_forecast_question():
    tool = select_financial_tool(
        "Forecast my future finances"
    )
    assert tool.name == "get_financial_forecast"


def test_scenario_question():
    question = "What if I reduce groceries by 15%?"
    assert is_scenario_question(question)

    tool = select_financial_tool(question)
    assert tool.name == "get_category_breakdown"


def test_top_three_detection():
    assert get_requested_limit(
        "Show my top three expenses"
    ) == 3


def test_top_five_detection():
    assert get_requested_limit(
        "Show my top 5 expenses"
    ) == 5


def test_default_ranking_limit():
    assert get_requested_limit(
        "Show my expenses"
    ) == 3