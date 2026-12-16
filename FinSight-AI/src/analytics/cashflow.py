
import pandas as pd


def calculate_monthly_cash_flow(
    df: pd.DataFrame,
    profile_type: str
) -> list:
    """
    Calculate monthly income, expenses, and net transaction
    cash flow for a personal or business profile.
    """

    profile_type = profile_type.lower()

    if profile_type not in ["personal", "business"]:
        raise ValueError("Profile must be personal or business.")

    required_columns = [
        "profile_type",
        "transaction_date",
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

    data["transaction_date"] = pd.to_datetime(
        data["transaction_date"], errors="coerce"
    )

    data["amount"] = pd.to_numeric(
        data["amount"], errors="coerce"
    )

    data["profile_type"] = data["profile_type"].str.lower()
    data["direction"] = data["direction"].str.lower()

    data = data[
        (data["profile_type"] == profile_type)
        & (data["direction"].isin(["income", "expense"]))
        & (data["amount"] > 0)
        & (data["transaction_date"].notna())
    ].copy()

    if data.empty:
        return []

    data["month"] = (
        data["transaction_date"].dt.to_period("M")
    )

    monthly = (
        data.groupby(["month", "direction"])["amount"]
        .sum()
        .unstack(fill_value=0)
    )

    monthly = monthly.reindex(
        columns=["income", "expense"],
        fill_value=0
    )

    # Include months with no transactions between
    # the first and last recorded transaction.
    all_months = pd.period_range(
        monthly.index.min(),
        monthly.index.max(),
        freq="M"
    )

    monthly = monthly.reindex(
        all_months,
        fill_value=0
    )

    monthly["net_cash_flow"] = (
        monthly["income"] - monthly["expense"]
    )

    monthly["cumulative_net_cash_flow"] = (
        monthly["net_cash_flow"].cumsum()
    )

    results = []

    for month, row in monthly.iterrows():
        results.append({
            "month": str(month),
            "total_income": round(float(row["income"]), 2),
            "total_expenses": round(float(row["expense"]), 2),
            "net_cash_flow": round(
                float(row["net_cash_flow"]), 2
            ),
            "cumulative_net_cash_flow": round(
                float(row["cumulative_net_cash_flow"]), 2
            ),
        })

    return results
