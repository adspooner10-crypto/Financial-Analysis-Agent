
import pandas as pd

from src.ingestion.quality import validate_transactions


def sample_transaction():
    return {
        "transaction_id": "P-00001",
        "profile_id": "personal_demo",
        "profile_type": "personal",
        "transaction_date": "2025-01-01",
        "description": "Test paycheck",
        "category": "salary",
        "direction": "income",
        "amount": 2500.00,
        "currency": "USD",
        "account_name": "Personal Checking",
    }


def test_valid_transaction_passes():
    df = pd.DataFrame([sample_transaction()])

    valid, rejected, report = validate_transactions(df)

    assert len(valid) == 1
    assert len(rejected) == 0
    assert report["validation_pass_rate"] == 100.0


def test_negative_amount_is_rejected():
    transaction = sample_transaction()
    transaction["amount"] = -500

    df = pd.DataFrame([transaction])

    valid, rejected, report = validate_transactions(df)

    assert len(valid) == 0
    assert len(rejected) == 1
    assert "greater than zero" in rejected.iloc[0]["validation_errors"]


def test_duplicate_transaction_is_rejected():
    transaction = sample_transaction()

    df = pd.DataFrame([
        transaction,
        transaction.copy()
    ])

    valid, rejected, report = validate_transactions(df)

    assert len(valid) == 1
    assert len(rejected) == 1
    assert report["duplicate_records"] == 1


def test_invalid_direction_is_rejected():
    transaction = sample_transaction()
    transaction["direction"] = "transfer"

    df = pd.DataFrame([transaction])

    valid, rejected, report = validate_transactions(df)

    assert len(valid) == 0
    assert len(rejected) == 1
