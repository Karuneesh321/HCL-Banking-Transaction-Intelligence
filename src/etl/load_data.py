
from pathlib import Path

import pandas as pd


# Project directory
ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"


# Expected dataset schemas
SCHEMAS = {
    "Customers": [
        "customer_id",
        "customer_name",
        "email",
        "phone_number",
        "city",
        "state",
        "registration_date"
    ],

    "Branches": [
        "branch_id",
        "branch_name",
        "city",
        "state",
        "branch_manager"
    ],

    "Accounts": [
        "account_id",
        "customer_id",
        "branch_name",
        "branch_id",
        "account_type",
        "account_open_date",
        "account_status",
        "available_balance"
    ],

    "Transactions": [
        "transaction_id",
        "account_id",
        "transaction_date",
        "transaction_time",
        "transaction_type",
        "transaction_amount",
        "transaction_mode",
        "merchant_name",
        "transaction_location",
        "transaction_status"
    ]
}


def load_dataset(dataset_name):
    """Load a CSV file and validate its schema."""

    file_path = RAW_DIR / f"{dataset_name}.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    # Preserve original values and leading zeros.
    df = pd.read_csv(
        file_path,
        dtype="string",
        keep_default_na=False
    )

    expected_columns = SCHEMAS[dataset_name]

    missing_columns = [
        col for col in expected_columns
        if col not in df.columns
    ]

    unexpected_columns = [
        col for col in df.columns
        if col not in expected_columns
    ]

    if missing_columns or unexpected_columns:
        raise ValueError(
            f"Schema mismatch in {dataset_name}: "
            f"Missing={missing_columns}, "
            f"Unexpected={unexpected_columns}"
        )

    # Maintain agreed column order.
    df = df[expected_columns].copy()

    print(
        f"{dataset_name}: "
        f"{len(df):,} rows, "
        f"{len(df.columns)} columns"
    )

    return df


def load_all_datasets():
    """Load all four banking datasets."""

    print("\n" + "=" * 55)
    print("BANKING DATASET LOADING")
    print("=" * 55)

    datasets = {
        name: load_dataset(name)
        for name in SCHEMAS
    }

    return datasets


def inspect_dataset(name, df):
    """Display initial dataset quality information."""

    print("\n" + "-" * 55)
    print(f"DATASET: {name}")
    print("-" * 55)

    print(f"Total rows: {len(df):,}")
    print(f"Total columns: {len(df.columns)}")

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nFirst five records:")
    print(df.head().to_string(index=False))

    print("\nMissing values by column:")

    missing = (
        df.isna()
        | df.apply(
            lambda col: col.str.strip().eq("")
        )
    ).sum()

    print(missing.to_string())

    print("\nExact duplicate rows:")
    print(df.duplicated().sum())

    primary_keys = {
        "Customers": "customer_id",
        "Branches": "branch_id",
        "Accounts": "account_id",
        "Transactions": "transaction_id"
    }

    key = primary_keys[name]

    print(f"\nDuplicate {key} values:")
    print(df.duplicated(subset=[key]).sum())


def inspect_all_datasets(datasets):
    """Inspect every loaded dataset."""

    for name, df in datasets.items():
        inspect_dataset(name, df)


if __name__ == "__main__":

    datasets = load_all_datasets()

    inspect_all_datasets(datasets)

    print("\n" + "=" * 55)
    print("ALL DATASETS LOADED SUCCESSFULLY")
    print("=" * 55)

    print(
        "Total records:",
        sum(len(df) for df in datasets.values())
    )
