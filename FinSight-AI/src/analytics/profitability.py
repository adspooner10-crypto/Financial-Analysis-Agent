
import pandas as pd


def calculate_financial_summary(
    df: pd.DataFrame,
    profile_type: str
) -> dict:
    """
    Calculate financial performance metrics
    for personal or business transactions.
    """

    profile_type = profile_type.lower()

    if profile_type not in ["personal", "business"]:
        raise ValueError("Profile must be personal or business.")

    required_columns = [
        "profile_type",
        "direction",
        "amount",
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    data = df.copy()

    data["amount"] = pd.to_numeric(
        data["amount"], errors="coerce"
    )

    data = data[
        (data["profile_type"].str.lower() == profile_type)
        & (data["direction"].str.lower().isin(["income", "expense"]))
        & (data["amount"] > 0)
    ]

    income = data.loc[
        data["direction"].str.lower() == "income",
        "amount"
    ].sum()

    expenses = data.loc[
        data["direction"].str.lower() == "expense",
        "amount"
    ].sum()

    net_cash_flow = income - expenses

    summary = {
        "profile_type": profile_type,
        "total_income": round(float(income), 2),
        "total_expenses": round(float(expenses), 2),
        "net_cash_flow": round(float(net_cash_flow), 2),
    }

    if profile_type == "business":
        summary["operating_margin"] = (
            round(float(net_cash_flow / income * 100), 2)
            if income > 0 else None
        )

        summary["expense_to_revenue_ratio"] = (
            round(float(expenses / income * 100), 2)
            if income > 0 else None
        )

    else:
        summary["savings_rate"] = (
            round(float(net_cash_flow / income * 100), 2)
            if income > 0 else None
        )

        summary["expense_to_income_ratio"] = (
            round(float(expenses / income * 100), 2)
            if income > 0 else None
        )

    return summary


def calculate_category_breakdown(
    df: pd.DataFrame,
    profile_type: str
) -> list:
    """Calculate income and expenses by category."""

    data = df[
        df["profile_type"].str.lower() == profile_type.lower()
    ].copy()

    result = (
        data.groupby(["direction", "category"])["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
    )

    result["amount"] = result["amount"].round(2)

    return result.to_dict(orient="records")
