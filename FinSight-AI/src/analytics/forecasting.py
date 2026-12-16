
import numpy as np
import pandas as pd


def forecast_financial_performance(
    df: pd.DataFrame,
    profile_type: str,
    forecast_months: int = 3,
forecast_mode: str = "historical",
) -> list:
    """
    Forecast future income, expenses, and net cash flow
    using linear regression on historical monthly data.
    """

    profile_type = profile_type.lower()

    if profile_type not in ["personal", "business"]:
        raise ValueError("Profile must be personal or business.")

    if forecast_months < 1 or forecast_months > 24:
        raise ValueError(
            "Forecast horizon must be between 1 and 24 months."
        )

    if forecast_mode not in ["historical", "current_date"]:
        raise ValueError(
            "Forecast mode must be historical or current_date."
        )
    required = [
        "profile_type",
        "transaction_date",
        "direction",
        "amount",
    ]

    missing = [
        column for column in required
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
        & data["transaction_date"].notna()
    ].copy()

    if data.empty:
        raise ValueError("No valid financial data available.")

    data["month"] = data["transaction_date"].dt.to_period("M")

    monthly = (
        data.groupby(["month", "direction"])["amount"]
        .sum()
        .unstack(fill_value=0)
    )

    monthly = monthly.reindex(
        columns=["income", "expense"],
        fill_value=0
    )

    all_months = pd.period_range(
        monthly.index.min(),
        monthly.index.max(),
        freq="M"
    )

    monthly = monthly.reindex(
        all_months,
        fill_value=0
    )

    if len(monthly) < 3:
        raise ValueError(
            "At least three months of historical data are required."
        )

    x = np.arange(len(monthly))

    future_x = np.arange(
        len(monthly),
        len(monthly) + forecast_months
    )

    income_model = np.polyfit(
        x, monthly["income"].values, 1
    )

    expense_model = np.polyfit(
        x, monthly["expense"].values, 1
    )

    predicted_income = np.maximum(
        np.polyval(income_model, future_x), 0
    )

    predicted_expenses = np.maximum(
        np.polyval(expense_model, future_x), 0
    )

    forecast = []
    # Track historical data freshness.
    historical_data_through = str(monthly.index[-1])

    forecast_generated_on = pd.Timestamp.now().strftime("%Y-%m-%d")

    current_month = pd.Timestamp.now().to_period("M")

    data_age_months = max(
        0,
        (current_month.year - monthly.index[-1].year) * 12
        + (current_month.month - monthly.index[-1].month)
    )

    # Forecast starts after the current calendar month.
       # Track historical data freshness.
    historical_data_through = str(monthly.index[-1])

    forecast_generated_on = pd.Timestamp.now().strftime("%Y-%m-%d")

    current_month = pd.Timestamp.now().to_period("M")

    data_age_months = max(
        0,
        (current_month.year - monthly.index[-1].year) * 12
        + (current_month.month - monthly.index[-1].month)
    )

    # Forecast starts after the current calendar month.
    if forecast_mode == "current_date":
        forecast_start_month = current_month + 1
    else:
        forecast_start_month = monthly.index[-1] + 1
    last_month = monthly.index[-1]

    for i in range(forecast_months):
        forecast_month = forecast_start_month + i

        income = round(float(predicted_income[i]), 2)
        expenses = round(float(predicted_expenses[i]), 2)

        forecast.append({
            "profile_type": profile_type,
            "forecast_month": str(forecast_month),
            "predicted_income": income,
            "predicted_expenses": expenses,
            "predicted_net_cash_flow": round(
                income - expenses, 2
            ),
            "historical_data_through": historical_data_through,
            "forecast_generated_on": forecast_generated_on,
            "data_age_months": data_age_months,    
        })

    return forecast
