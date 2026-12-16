
import os

import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine, text


load_dotenv()


def get_engine():
    """Create a PostgreSQL database connection."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL is not configured.")

    return create_engine(
        database_url,
        pool_pre_ping=True,
        echo=False,
    )


def initialize_database(engine):
    """Create the financial transactions table."""

    create_table_sql = """
    CREATE TABLE IF NOT EXISTS financial_transactions (
        transaction_id VARCHAR(100) PRIMARY KEY,
        profile_id VARCHAR(100) NOT NULL,
        profile_type VARCHAR(20) NOT NULL
            CHECK (profile_type IN ('personal', 'business')),
        transaction_date DATE NOT NULL,
        description TEXT NOT NULL,
        category VARCHAR(100) NOT NULL,
        direction VARCHAR(20) NOT NULL
            CHECK (direction IN ('income', 'expense')),
        amount NUMERIC(14, 2) NOT NULL CHECK (amount > 0),
        currency VARCHAR(3) NOT NULL,
        account_name VARCHAR(150) NOT NULL,
        created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
    );

    CREATE INDEX IF NOT EXISTS idx_financial_profile
    ON financial_transactions(profile_id);

    CREATE INDEX IF NOT EXISTS idx_financial_date
    ON financial_transactions(transaction_date);

    CREATE INDEX IF NOT EXISTS idx_financial_category
    ON financial_transactions(category);
    """

    with engine.begin() as connection:
        connection.execute(text(create_table_sql))

    print("Financial database initialized successfully.")


def load_transactions(engine, df):
    """Load validated transactions without duplicating existing records."""

    if df.empty:
        print("No valid transactions to load.")
        return 0

    records = df.to_dict(orient="records")

    for record in records:
        record["transaction_date"] = pd.Timestamp(
            record["transaction_date"]
        ).date()

        record["amount"] = float(record["amount"])

    insert_sql = text("""
        INSERT INTO financial_transactions (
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
        )
        VALUES (
            :transaction_id,
            :profile_id,
            :profile_type,
            :transaction_date,
            :description,
            :category,
            :direction,
            :amount,
            :currency,
            :account_name
        )
        ON CONFLICT (transaction_id) DO NOTHING
    """)

    with engine.begin() as connection:
        result = connection.execute(insert_sql, records)

    inserted = result.rowcount

    print(f"Successfully inserted {inserted} new transactions.")

    return inserted


def get_transaction_count(engine):
    """Return the number of stored financial transactions."""

    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT COUNT(*) FROM financial_transactions")
        )

        return result.scalar_one()
