
import csv
import random
from datetime import date
from pathlib import Path

random.seed(42)

OUTPUT_DIR = Path("data/raw")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

FIELDS = [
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


def write_transactions(filename, transactions):
    path = OUTPUT_DIR / filename

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(transactions)

    print(f"Created {path}: {len(transactions)} records")


def generate_personal_transactions():
    transactions = []
    transaction_number = 1

    for month in range(1, 13):
        # Two monthly paychecks
        for day in [1, 15]:
            transactions.append({
                "transaction_id": f"P-{transaction_number:05d}",
                "profile_id": "personal_demo",
                "profile_type": "personal",
                "transaction_date": date(2025, month, day),
                "description": "Employment paycheck",
                "category": "salary",
                "direction": "income",
                "amount": round(random.uniform(2400, 2700), 2),
                "currency": "USD",
                "account_name": "Personal Checking",
            })
            transaction_number += 1

        expenses = {
            "rent": (1400, 1500),
            "groceries": (300, 500),
            "utilities": (120, 220),
            "transportation": (150, 300),
            "insurance": (150, 220),
            "dining": (100, 300),
            "subscriptions": (30, 80),
            "healthcare": (50, 200),
        }

        for category, (low, high) in expenses.items():
            transactions.append({
                "transaction_id": f"P-{transaction_number:05d}",
                "profile_id": "personal_demo",
                "profile_type": "personal",
                "transaction_date": date(2025, month, random.randint(2, 27)),
                "description": f"Personal {category} payment",
                "category": category,
                "direction": "expense",
                "amount": round(random.uniform(low, high), 2),
                "currency": "USD",
                "account_name": "Personal Checking",
            })
            transaction_number += 1

    return transactions


def generate_business_transactions():
    transactions = []
    transaction_number = 1

    for month in range(1, 13):
        # Monthly business revenue
        for payment in range(6):
            transactions.append({
                "transaction_id": f"B-{transaction_number:05d}",
                "profile_id": "business_demo",
                "profile_type": "business",
                "transaction_date": date(2025, month, random.randint(1, 27)),
                "description": "Client service revenue",
                "category": "service_revenue",
                "direction": "income",
                "amount": round(random.uniform(3000, 9000), 2),
                "currency": "USD",
                "account_name": "Business Operating Account",
            })
            transaction_number += 1

        expenses = {
            "payroll": (3500, 6000),
            "software": (150, 500),
            "marketing": (300, 1000),
            "office": (500, 1200),
            "travel": (150, 800),
            "professional_services": (200, 700),
        }

        for category, (low, high) in expenses.items():
            transactions.append({
                "transaction_id": f"B-{transaction_number:05d}",
                "profile_id": "business_demo",
                "profile_type": "business",
                "transaction_date": date(2025, month, random.randint(1, 27)),
                "description": f"Business {category} payment",
                "category": category,
                "direction": "expense",
                "amount": round(random.uniform(low, high), 2),
                "currency": "USD",
                "account_name": "Business Operating Account",
            })
            transaction_number += 1

    return transactions


if __name__ == "__main__":
    personal = generate_personal_transactions()
    business = generate_business_transactions()

    write_transactions("personal_transactions.csv", personal)
    write_transactions("business_transactions.csv", business)

    print("\nFinancial datasets generated successfully.")
    print(f"Total records: {len(personal) + len(business)}")
