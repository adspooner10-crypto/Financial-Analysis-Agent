
import pandas as pd

REQUIRED_COLUMNS = [
    "transaction_id",
    "profile_id",
    "profile_type",
    "transaction_date",
    "description",
    "category",
    "direction",
    "amount",
    "currency",
    "account_name",
]


def validate_transactions(df: pd.DataFrame):
    """Validate financial transactions and separate valid and rejected rows."""

    df = df.copy()

    # Ensure the expected schema exists
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Normalize text fields
    text_columns = [
        "transaction_id",
        "profile_id",
        "profile_type",
        "description",
        "category",
        "direction",
        "currency",
        "account_name",
    ]

    for column in text_columns:
        df[column] = df[column].astype("string").str.strip()

    df["profile_type"] = df["profile_type"].str.lower()
    df["direction"] = df["direction"].str.lower()
    df["currency"] = df["currency"].str.upper()
    df["category"] = df["category"].str.lower()

    # Normalize dates and amounts
    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    # Each row can accumulate multiple validation errors
    errors = [[] for _ in range(len(df))]

    def flag(condition, message):
        for index, invalid in enumerate(condition.fillna(True)):
            if invalid:
                errors[index].append(message)

    # Required field checks
    for column in REQUIRED_COLUMNS:
        if column == "transaction_date":
            flag(
                df[column].isna(),
                "Missing or invalid transaction date"
            )
        elif column == "amount":
            flag(
                df[column].isna(),
                "Missing or invalid amount"
            )
        else:
            flag(
                df[column].isna() | df[column].eq(""),
                f"Missing required field: {column}"
            )

    # Financial business rules
    flag(
        ~df["profile_type"].isin(["personal", "business"]),
        "Invalid profile type"
    )

    flag(
        ~df["direction"].isin(["income", "expense"]),
        "Invalid transaction direction"
    )

    flag(
        df["amount"].le(0),
        "Transaction amount must be greater than zero"
    )

    flag(
        df["currency"].ne("USD"),
        "Unsupported currency"
    )

    # Profile type must match the profile identifier
    flag(
        (
            df["profile_type"].eq("personal")
            & ~df["profile_id"].str.startswith("personal_", na=False)
        ) | (
            df["profile_type"].eq("business")
            & ~df["profile_id"].str.startswith("business_", na=False)
        ),
        "Profile identifier does not match profile type"
    )

    # Duplicate transaction detection
    duplicates = df["transaction_id"].duplicated(
        keep="first"
    )

    flag(duplicates, "Duplicate transaction ID")

    # Add validation results
    df["validation_errors"] = [
        "; ".join(row_errors) for row_errors in errors
    ]

    valid_mask = df["validation_errors"].eq("")

    valid_df = df.loc[valid_mask].copy()
    rejected_df = df.loc[~valid_mask].copy()

    report = {
        "total_records": len(df),
        "valid_records": len(valid_df),
        "rejected_records": len(rejected_df),
        "validation_pass_rate": round(
            len(valid_df) / len(df) * 100, 2
        ) if len(df) else 0,
        "duplicate_records": int(duplicates.sum()),
        "missing_or_invalid_amounts": int(
            df["amount"].isna().sum()
        ),
        "invalid_dates": int(
            df["transaction_date"].isna().sum()
        ),
    }

    return valid_df, rejected_df, report
