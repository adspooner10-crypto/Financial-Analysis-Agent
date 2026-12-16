
import pandas as pd
import pytest

from src.analytics.forecasting import forecast_financial_performance


@pytest.fixture
def historical_data():
    return pd.DataFrame([
        {
            "profile_type": "personal",
            "transaction_date": f"2025-{month:02d}-05",
            "direction": "income",
            "amount": 5000 + (month - 1) * 100,
        }
        for month in range(1, 7)
    ] + [
        {
            "profile_type": "personal",
            "transaction_date": f"2025-{month:02d}-10",
            "direction": "expense",
            "amount": 2000 + (month - 1) * 50,
        }
        for month in range(1, 7)
    ])


def test_forecast_returns_requested_months(historical_data):
    result = forecast_financial_performance(
        historical_data, "personal", 3
    )

    assert len(result) == 3


def test_forecast_calculates_net_cash_flow(historical_data):
    result = forecast_financial_performance(
        historical_data, "personal", 3
    )

    for month in result:
        assert month["predicted_net_cash_flow"] == round(
            month["predicted_income"]
            - month["predicted_expenses"], 2
        )


def test_forecast_months_are_sequential(historical_data):
    result = forecast_financial_performance(
        historical_data, "personal", 3
    )

    assert result[0]["forecast_month"] == "2025-07"
    assert result[1]["forecast_month"] == "2025-08"
    assert result[2]["forecast_month"] == "2025-09"


def test_invalid_profile(historical_data):
    with pytest.raises(ValueError):
        forecast_financial_performance(
            historical_data, "unknown"
        )


def test_insufficient_history():
    df = pd.DataFrame([
        {
            "profile_type": "personal",
            "transaction_date": "2025-01-05",
            "direction": "income",
            "amount": 5000,
        },
        {
            "profile_type": "personal",
            "transaction_date": "2025-02-05",
            "direction": "income",
            "amount": 5100,
        },
    ])

    with pytest.raises(ValueError):
        forecast_financial_performance(df, "personal")


def test_invalid_forecast_horizon(historical_data):
    with pytest.raises(ValueError):
        forecast_financial_performance(
            historical_data, "personal", 0
        )


def test_historical_mode_uses_last_transaction_month(historical_data):
    result = forecast_financial_performance(
        historical_data,
        "personal",
        3,
        forecast_mode="historical",
    )

    assert result[0]["forecast_month"] == "2025-07"
    assert result[1]["forecast_month"] == "2025-08"
    assert result[2]["forecast_month"] == "2025-09"


def test_current_date_mode_starts_after_current_month(historical_data):
    current_month = pd.Timestamp.now().to_period("M")
    expected_month = str(current_month + 1)

    result = forecast_financial_performance(
        historical_data,
        "personal",
        3,
        forecast_mode="current_date",
    )

    assert result[0]["forecast_month"] == expected_month


def test_forecast_includes_data_freshness_metadata(historical_data):
    result = forecast_financial_performance(
        historical_data,
        "personal",
        3,
        forecast_mode="historical",
    )

    for item in result:
        assert item["historical_data_through"] == "2025-06"
        assert item["forecast_generated_on"] == pd.Timestamp.now().strftime("%Y-%m-%d")
        assert item["data_age_months"] >= 0
