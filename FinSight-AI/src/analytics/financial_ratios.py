
import pandas as pd


def calculate_financial_ratios(
    df: pd.DataFrame,
    profile_type: str
) -> dict:
    """Calculate financial ratios for personal or business profiles."""

    profile_type = profile_type.lower()

    if profile_type not in ["personal", "business"]:
        raise ValueError("Profile must be personal or business.")

    required = ["profile_type", "direction", "amount"]

    missing = [column for column in required if column not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    data = df.copy()

    data["amount"] = pd.to_numeric(
        data["amount"], errors="coerce"
    )

    data["profile_type"] = data["profile_type"].str.lower()
    data["direction"] = data["direction"].str.lower()

    data = data[
        (data["profile_type"] == profile_type)
        & (data["direction"].isin(["income", "expense"]))
        & (data["amount"] > 0)
    ]

    income = data.loc[
        data["direction"] == "income", "amount"
    ].sum()

    expenses = data.loc[
        data["direction"] == "expense", "amount"
    ].sum()

    net_cash_flow = income - expenses

    if income == 0:
        return {
            "profile_type": profile_type,
            "total_income": 0.0,
            "total_expenses": round(float(expenses), 2),
            "net_cash_flow": round(float(net_cash_flow), 2),
            "expense_ratio": None,
            "net_cash_flow_ratio": None,
        }

    expense_ratio = expenses / income * 100
    net_cash_flow_ratio = net_cash_flow / income * 100

    return {
        "profile_type": profile_type,
        "total_income": round(float(income), 2),
        "total_expenses": round(float(expenses), 2),
        "net_cash_flow": round(float(net_cash_flow), 2),
        "expense_ratio": round(float(expense_ratio), 2),
        "net_cash_flow_ratio": round(
            float(net_cash_flow_ratio), 2
        ),
    }


def identify_top_expense_categories(
    df: pd.DataFrame,
    profile_type: str,
    limit: int = 5
) -> list:
    """Identify the largest expense categories."""

    if profile_type.lower() not in ["personal", "business"]:
        raise ValueError("Profile must be personal or business.")

    if limit < 1:
        raise ValueError("Limit must be at least 1.")

    required = ["profile_type", "direction", "category", "amount"]

    missing = [column for column in required if column not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    data = df.copy()

    data["amount"] = pd.to_numeric(
        data["amount"], errors="coerce"
    )

    data = data[
        (data["profile_type"].str.lower() == profile_type.lower())
        & (data["direction"].str.lower() == "expense")
        & (data["amount"] > 0)
    ]

    results = (
        data.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
        .head(limit)
    )

    return [
        {
            "category": category,
            "total_expenses": round(float(amount), 2),
        }
        for category, amount in results.items()
    ]
