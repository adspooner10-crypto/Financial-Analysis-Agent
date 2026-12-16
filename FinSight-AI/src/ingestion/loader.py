from src.database.connection import (
    get_engine,
    initialize_database,
    load_transactions,
    get_transaction_count,
)
import json
from pathlib import Path

import pandas as pd

from src.ingestion.quality import validate_transactions


BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def extract_data(filename):
    """Read a raw financial CSV file."""

    file_path = RAW_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Source file not found: {file_path}"
        )

    df = pd.read_csv(
        file_path,
        dtype={"transaction_id": "string"}
    )

    print(f"Extracted {len(df)} records from {filename}")

    return df


def transform_data(df):
    """Standardize the extracted financial data."""

    df = df.copy()

    df.columns = [
        column.strip().lower()
        for column in df.columns
    ]

    df["description"] = df["description"].str.strip()

    return df


def run_pipeline():
    """Execute the complete financial ingestion pipeline."""

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    datasets = [
        "personal_transactions.csv",
        "business_transactions.csv",
    ]

    all_data = []

    # Extract and transform
    for filename in datasets:
        df = extract_data(filename)
        df = transform_data(df)
        all_data.append(df)

    combined_df = pd.concat(
        all_data,
        ignore_index=True
    )

    print("\nRunning financial data-quality checks...")

    # Validate across both datasets so transaction IDs
    # are also checked globally.
    valid_df, rejected_df, report = validate_transactions(
        combined_df
    )

    # Load validated data into processed CSV files
    valid_df.to_csv(
        PROCESSED_DIR / "validated_transactions.csv",
        index=False
    )

    rejected_df.to_csv(
        PROCESSED_DIR / "rejected_transactions.csv",
        index=False
    )

    # Save quality report

    with (
        PROCESSED_DIR / "quality_report.json"
    ).open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n========== PIPELINE RESULTS ==========")

    for key, value in report.items():
        print(f"{key}: {value}")

    print("\nOutput files generated:")
    print("- validated_transactions.csv")
    print("- rejected_transactions.csv")
    print("- quality_report.json")

    print("\nConnecting to PostgreSQL...")

    engine = get_engine()

    initialize_database(engine)

    load_transactions(engine, valid_df)

    total_stored = get_transaction_count(engine)

    print("\n========== DATABASE RESULTS ==========")
    print(f"Total stored transactions: {total_stored}")

    engine.dispose()

    print("\nPipeline completed successfully.")


if __name__ == "__main__":
    run_pipeline()
