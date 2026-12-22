
import pandas as pd
import numpy as np


PRIMARY_KEYS = {
    "Customers": "customer_id",
    "Branches": "branch_id",
    "Accounts": "account_id",
    "Transactions": "transaction_id"
}


def clean_all_datasets(datasets):

    issues = []
    summaries = []
    rejected_records = []

    def log_issue(
        dataset, record_id, column,
        original_value, issue, action
    ):
        issues.append({
            "dataset": dataset,
            "record_id": record_id,
            "column": column,
            "original_value": original_value,
            "issue": issue,
            "action": action
        })

    def prepare(name, raw):

        df = raw.copy()

        for col in df.columns:
            df[col] = df[col].astype("string").str.strip()

        df = df.replace("", pd.NA)

        key = PRIMARY_KEYS[name]

        # Identify exact duplicates.
        duplicate_mask = df.duplicated(keep="first")

        for _, row in df[duplicate_mask].iterrows():

            log_issue(
                name, row[key], key,
                row[key],
                "Exact duplicate record",
                "Duplicate excluded"
            )

            rejected_records.append({
                "dataset": name,
                "record_id": row[key],
                "classification": "Invalid",
                "reason": "Exact duplicate record",
                **row.to_dict()
            })

        df = df[~duplicate_mask].copy()

        df["_classification"] = "Valid"
        df["_reason"] = ""

        # Conflicting records with identical primary keys.
        conflict_mask = (
            df[key].notna()
            & df[key].duplicated(keep=False)
        )

        flag(
            df, name, conflict_mask, key,
            "Conflicting primary key",
            "Invalid"
        )

        flag(
            df, name, df[key].isna(), key,
            "Missing primary key",
            "Incomplete"
        )

        return df, int(duplicate_mask.sum())

    def flag(
        df, name, mask, column,
        reason, classification
    ):

        mask = mask.fillna(False)
        key = PRIMARY_KEYS[name]

        for _, row in df[mask].iterrows():

            log_issue(
                name, row[key], column,
                row[column], reason,
                f"Quarantined: {classification}"
            )

        df.loc[mask, "_reason"] = (
            df.loc[mask, "_reason"]
            + reason + "; "
        )

        # Invalid takes priority over Incomplete.
        if classification == "Invalid":

            df.loc[
                mask, "_classification"
            ] = "Invalid"

        else:

            eligible = (
                mask
                & df["_classification"].ne("Invalid")
            )

            df.loc[
                eligible, "_classification"
            ] = classification

    def required(df, name, columns):

        for column in columns:

            flag(
                df, name,
                df[column].isna(),
                column,
                f"Missing {column}",
                "Incomplete"
            )

    def standardise_datetime(
        df, name, column, formats, output_format
    ):

        original = df[column].copy()

        parsed = pd.Series(
            pd.NaT,
            index=df.index,
            dtype="datetime64[ns]"
        )

        for fmt in formats:

            converted = pd.to_datetime(
                original,
                format=fmt,
                errors="coerce"
            )

            parsed = parsed.fillna(converted)

        invalid = original.notna() & parsed.isna()

        flag(
            df, name, invalid, column,
            f"Invalid {column} format",
            "Invalid"
        )

        formatted = parsed.dt.strftime(
            output_format
        ).astype("string")

        corrected = (
            original.notna()
            & formatted.notna()
            & original.ne(formatted)
        )

        for index in df[corrected].index:

            log_issue(
                name,
                df.loc[index, PRIMARY_KEYS[name]],
                column,
                original.loc[index],
                "Inconsistent date/time format",
                f"Standardised to {formatted.loc[index]}"
            )

        df[column] = formatted

    def validate_category(
        df, name, column, allowed
    ):

        original = df[column].copy()

        lookup = {
            value.lower(): value
            for value in allowed
        }

        normalised = (
            original.str.lower().map(lookup)
        )

        invalid = (
            original.notna()
            & normalised.isna()
        )

        flag(
            df, name, invalid, column,
            f"Invalid {column}",
            "Invalid"
        )

        df[column] = normalised

    def validate_number(
        df, name, column,
        allow_zero=True
    ):

        original = df[column].copy()

        numeric = pd.to_numeric(
            original,
            errors="coerce"
        )

        invalid = (
            original.notna()
            & (
                numeric.isna()
                | ~np.isfinite(
                    numeric.astype(float)
                )
            )
        )

        flag(
            df, name, invalid, column,
            f"Invalid numeric {column}",
            "Invalid"
        )

        negative = numeric.lt(0)

        flag(
            df, name, negative, column,
            "Negative amount requires verification",
            "Invalid"
        )

        if not allow_zero:

            flag(
                df, name, numeric.eq(0),
                column,
                "Zero transaction amount",
                "Invalid"
            )

        df[column] = numeric.round(2)

    def finalise(name, df, raw_count, duplicates):

        valid_mask = df["_classification"].eq("Valid")

        invalid_count = int(
            df["_classification"].eq("Invalid").sum()
        )

        incomplete_count = int(
            df["_classification"].eq("Incomplete").sum()
        )

        for _, row in df[~valid_mask].iterrows():

            record = row.to_dict()

            classification = record.pop(
                "_classification"
            )

            reason = record.pop("_reason")

            rejected_records.append({
                "dataset": name,
                "record_id": row[PRIMARY_KEYS[name]],
                "classification": classification,
                "reason": reason,
                **record
            })

        cleaned = df.loc[valid_mask].drop(
            columns=["_classification", "_reason"]
        ).copy()

        summaries.append({
            "dataset": name,
            "raw_records": raw_count,
            "valid_records": len(cleaned),
            "invalid_records":
                invalid_count + duplicates,
            "incomplete_records": incomplete_count,
            "duplicate_records": duplicates,
            "rejected_records":
                invalid_count
                + incomplete_count
                + duplicates
        })

        assert raw_count == (
            len(cleaned)
            + invalid_count
            + incomplete_count
            + duplicates
        )

        return cleaned.reset_index(drop=True)

    date_formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d"
    ]

    time_formats = [
        "%H:%M:%S",
        "%H:%M",
        "%I:%M:%S %p",
        "%I:%M %p"
    ]

    cleaned = {}

    # ==============================================
    # 1. CLEAN CUSTOMERS
    # ==============================================

    name = "Customers"

    df, duplicates = prepare(name, datasets[name])

    required(df, name, [
        "customer_name", "email",
        "phone_number", "city", "state",
        "registration_date"
    ])

    standardise_datetime(
        df, name, "registration_date",
        date_formats, "%Y-%m-%d"
    )

    cleaned[name] = finalise(
        name, df, len(datasets[name]), duplicates
    )

    # ==============================================
    # 2. CLEAN BRANCHES
    # ==============================================

    name = "Branches"

    df, duplicates = prepare(name, datasets[name])

    required(df, name, [
        "branch_name", "city",
        "state", "branch_manager"
    ])

    cleaned[name] = finalise(
        name, df, len(datasets[name]), duplicates
    )

    # ==============================================
    # 3. CLEAN ACCOUNTS
    # ==============================================

    name = "Accounts"

    df, duplicates = prepare(name, datasets[name])

    required(df, name, [
        "customer_id", "branch_id",
        "account_type", "account_open_date",
        "account_status", "available_balance"
    ])

    valid_customers = set(
        cleaned["Customers"]["customer_id"]
    )

    valid_branches = set(
        cleaned["Branches"]["branch_id"]
    )

    flag(
        df, name,
        df["customer_id"].notna()
        & ~df["customer_id"].isin(valid_customers),
        "customer_id",
        "Customer reference does not exist",
        "Invalid"
    )

    flag(
        df, name,
        df["branch_id"].notna()
        & ~df["branch_id"].isin(valid_branches),
        "branch_id",
        "Branch reference does not exist",
        "Invalid"
    )

    branch_lookup = (
        cleaned["Branches"]
        .set_index("branch_id")["branch_name"]
        .to_dict()
    )

    expected_branch = df["branch_id"].map(
        branch_lookup
    )

    mismatch = (
        expected_branch.notna()
        & (
            df["branch_name"].isna()
            | df["branch_name"].ne(
                expected_branch
            ).fillna(False)
        )
    )

    for index in df[mismatch].index:

        log_issue(
            name,
            df.loc[index, "account_id"],
            "branch_name",
            df.loc[index, "branch_name"],
            "Branch name mismatch",
            "Corrected using Branch Master"
        )

    df.loc[mismatch, "branch_name"] = (
        expected_branch[mismatch]
    )

    validate_category(
        df, name, "account_type",
        ["Savings", "Current"]
    )

    validate_category(
        df, name, "account_status",
        ["Active", "Inactive", "Blocked"]
    )

    standardise_datetime(
        df, name, "account_open_date",
        date_formats, "%Y-%m-%d"
    )

    validate_number(
        df, name, "available_balance"
    )

    cleaned[name] = finalise(
        name, df, len(datasets[name]), duplicates
    )

    # ==============================================
    # 4. CLEAN TRANSACTIONS
    # ==============================================

    name = "Transactions"

    df, duplicates = prepare(name, datasets[name])

    required(df, name, [
        "account_id", "transaction_date",
        "transaction_time", "transaction_type",
        "transaction_amount", "transaction_mode",
        "transaction_location",
        "transaction_status"
    ])

    valid_accounts = set(
        cleaned["Accounts"]["account_id"]
    )

    flag(
        df, name,
        df["account_id"].notna()
        & ~df["account_id"].isin(valid_accounts),
        "account_id",
        "Account reference missing or invalid",
        "Invalid"
    )

    standardise_datetime(
        df, name, "transaction_date",
        date_formats, "%Y-%m-%d"
    )

    standardise_datetime(
        df, name, "transaction_time",
        time_formats, "%H:%M:%S"
    )

    validate_category(
        df, name, "transaction_type",
        ["Credit", "Debit"]
    )

    validate_category(
        df, name, "transaction_mode",
        ["UPI", "ATM", "NEFT", "IMPS", "Card"]
    )

    validate_category(
        df, name, "transaction_status",
        ["Success", "Failed", "Pending"]
    )

    validate_number(
        df, name, "transaction_amount",
        allow_zero=False
    )

    # Validate transaction date against account opening.
    opening_dates = (
        cleaned["Accounts"]
        .set_index("account_id")["account_open_date"]
        .to_dict()
    )

    account_open = pd.to_datetime(
        df["account_id"].map(opening_dates),
        errors="coerce"
    )

    transaction_date = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    flag(
        df, name,
        transaction_date.lt(account_open),
        "transaction_date",
        "Transaction predates account opening",
        "Invalid"
    )

    # Do not exclude failed or pending transactions.
    # Do not exclude blocked or inactive accounts.
    # These are required for suspicious activity analysis.

    cleaned[name] = finalise(
        name, df, len(datasets[name]), duplicates
    )

    # ==============================================
    # 5. GENERATE REPORTS
    # ==============================================

    quality_report = pd.DataFrame(
        issues,
        columns=[
            "dataset",
            "record_id",
            "column",
            "original_value",
            "issue",
            "action"
        ]
    )

    processing_summary = pd.DataFrame(summaries)

    rejected_df = pd.DataFrame(rejected_records)

    return (
        cleaned,
        quality_report,
        processing_summary,
        rejected_df
    )


# Standalone execution for testing
if __name__ == "__main__":

    if __package__:
        from .load_data import load_all_datasets
    else:
        from load_data import load_all_datasets

    datasets = load_all_datasets()

    (
        cleaned,
        quality_report,
        processing_summary,
        rejected_df
    ) = clean_all_datasets(datasets)

    print("\n" + "=" * 65)
    print("DATA CLEANING COMPLETED")
    print("=" * 65)

    print(
        processing_summary.to_string(index=False)
    )

    print("\nTotal quality issues:",
          len(quality_report))

    print("Total quarantined records:",
          len(rejected_df))

    print("\nCleaned dataset sizes:")

    for name, df in cleaned.items():

        print(
            f"{name}: {len(df):,} rows"
        )

    print("\nCleaning completed successfully.")
