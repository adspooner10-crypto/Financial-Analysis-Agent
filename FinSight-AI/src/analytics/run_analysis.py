from src.analytics.cashflow import calculate_monthly_cash_flow
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import text

from src.database.connection import get_engine
from src.analytics.profitability import (
    calculate_financial_summary,
    calculate_category_breakdown,
)
from src.analytics.forecasting import forecast_financial_performance

def run_financial_analysis():
    """Analyze financial transactions stored in PostgreSQL."""

    load_dotenv()

    engine = get_engine()

    try:
        query = text("""
            SELECT
                transaction_id,
                profile_id,
                profile_type,
                transaction_date,
                description,
                category,
                direction,
                amount,
                currency,
                account_name
            FROM financial_transactions
            ORDER BY transaction_date
        """)

        with engine.connect() as connection:
            df = pd.read_sql(query, connection)

        if df.empty:
            print("No financial transactions found.")
            return

        print("\n========== FINSIGHT AI ANALYTICS ==========")

        
        for profile in ["personal", "business"]:

            summary = calculate_financial_summary(
                df, profile
            )
            

            print(f"\n========== {profile.upper()} FINANCIAL SUMMARY ==========")

            for metric, value in summary.items():
                print(f"{metric}: {value}")

            print(f"\n{profile.upper()} CATEGORY BREAKDOWN")

            categories = calculate_category_breakdown(
                df, profile
            )

            for item in categories:
                print(
                    f"{item['direction']} | "
                    f"{item['category']} | "
                    f"${item['amount']:,.2f}"
                )

            print(f"\n{profile.upper()} MONTHLY CASH FLOW")

            monthly_results = calculate_monthly_cash_flow(
                df, profile
            )
            print(f"\n{profile.upper()} FINANCIAL FORECAST")

            forecasts = forecast_financial_performance(
                df,
                profile,
                forecast_months=3
            )

            for item in forecasts:
                print(
                    f"{item['forecast_month']} | "
                    f"Income: ${item['predicted_income']:,.2f} | "
                    f"Expenses: ${item['predicted_expenses']:,.2f} | "
                    f"Net: ${item['predicted_net_cash_flow']:,.2f}"
                )
            for month in monthly_results:
                print(
                    f"{month['month']} | "
                    f"Income: ${month['total_income']:,.2f} | "
                    f"Expenses: ${month['total_expenses']:,.2f} | "
                    f"Net: ${month['net_cash_flow']:,.2f} | "
                    f"Cumulative: ${month['cumulative_net_cash_flow']:,.2f}"
                )


            categories = calculate_category_breakdown(
                df, profile
            )

            for item in categories:
                print(
                    f"{item['direction']} | "
                    f"{item['category']} | "
                    f"${item['amount']:,.2f}"
                )
                

        print("\nFinancial analysis completed successfully.")

    finally:
        engine.dispose()


if __name__ == "__main__":
    run_financial_analysis()

