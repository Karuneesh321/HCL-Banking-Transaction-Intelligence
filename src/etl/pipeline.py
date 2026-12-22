
from pathlib import Path
from datetime import datetime
import logging
import time

if __package__:
    from .load_data import load_all_datasets
else:
    from load_data import load_all_datasets
if __package__:
    from .clean_data import clean_all_datasets
else:
    from clean_data import clean_all_datasets


# Project directories
ROOT = Path(__file__).resolve().parents[2]

CLEANED_DIR = ROOT / "data" / "cleaned"
REPORTS_DIR = ROOT / "data" / "reports"

CLEANED_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


# Configure execution logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            REPORTS_DIR / "etl_execution.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def validate_cleaned_datasets(cleaned, summary):
    """Validate cleaned datasets before exporting."""

    primary_keys = {
        "Customers": "customer_id",
        "Branches": "branch_id",
        "Accounts": "account_id",
        "Transactions": "transaction_id"
    }

    # Primary key validation
    for name, key in primary_keys.items():

        df = cleaned[name]

        if df[key].isna().any():
            raise ValueError(
                f"Missing primary key in {name}"
            )

        if df[key].duplicated().any():
            raise ValueError(
                f"Duplicate primary key in {name}"
            )

    # Foreign key validation
    if not cleaned["Accounts"]["customer_id"].isin(
        cleaned["Customers"]["customer_id"]
    ).all():

        raise ValueError(
            "Invalid customer reference"
        )

    if not cleaned["Accounts"]["branch_id"].isin(
        cleaned["Branches"]["branch_id"]
    ).all():

        raise ValueError(
            "Invalid branch reference"
        )

    if not cleaned["Transactions"]["account_id"].isin(
        cleaned["Accounts"]["account_id"]
    ).all():

        raise ValueError(
            "Invalid account reference"
        )

    # Transaction amount validation
    amounts = cleaned["Transactions"]["transaction_amount"]

    if amounts.isna().any() or amounts.le(0).any():

        raise ValueError(
            "Invalid transaction amount"
        )

    # Record count reconciliation
    for _, row in summary.iterrows():

        expected = (
            row["valid_records"]
            + row["invalid_records"]
            + row["incomplete_records"]
        )

        if row["raw_records"] != expected:

            raise ValueError(
                f"Record count mismatch: {row['dataset']}"
            )

    logger.info("All ETL validation checks passed")


def export_csv(df, destination):
    """Export CSV using a temporary file."""

    temporary = destination.with_suffix(".csv.tmp")

    df.to_csv(
        temporary,
        index=False,
        encoding="utf-8",
        float_format="%.2f"
    )

    temporary.replace(destination)

    logger.info(
        "Exported %s | %s records",
        destination.name,
        f"{len(df):,}"
    )


def run_pipeline():
    """Execute the complete banking ETL pipeline."""

    start_time = time.perf_counter()

    logger.info("=" * 55)
    logger.info("BANKING ETL PIPELINE STARTED")
    logger.info("=" * 55)

    try:

        # STEP 1: EXTRACT
        logger.info("Step 1: Loading raw datasets")

        datasets = load_all_datasets()

        # STEP 2: TRANSFORM
        logger.info("Step 2: Cleaning datasets")

        (
            cleaned,
            quality_report,
            processing_summary,
            rejected_df
        ) = clean_all_datasets(datasets)

        # STEP 3: VALIDATE
        logger.info("Step 3: Validating cleaned datasets")

        validate_cleaned_datasets(
            cleaned,
            processing_summary
        )

        # STEP 4: EXPORT CLEANED DATA
        logger.info("Step 4: Exporting cleaned datasets")

        for name, df in cleaned.items():

            export_csv(
                df,
                CLEANED_DIR / f"{name}.csv"
            )

        # STEP 5: EXPORT REPORTS
        logger.info("Step 5: Exporting reports")

        export_csv(
            quality_report,
            REPORTS_DIR / "data_quality_report.csv"
        )

        export_csv(
            processing_summary,
            REPORTS_DIR / "processing_summary.csv"
        )

        export_csv(
            rejected_df,
            REPORTS_DIR / "quarantined_records.csv"
        )

        # STEP 6: PROCESSING STATISTICS
        total_raw = int(
            processing_summary["raw_records"].sum()
        )

        total_valid = int(
            processing_summary["valid_records"].sum()
        )

        total_invalid = int(
            processing_summary["invalid_records"].sum()
        )

        total_incomplete = int(
            processing_summary["incomplete_records"].sum()
        )

        total_rejected = int(
            processing_summary["rejected_records"].sum()
        )

        acceptance_rate = (
            total_valid / total_raw * 100
            if total_raw else 0
        )

        elapsed = time.perf_counter() - start_time

        execution_summary = (
            "BANKING ETL EXECUTION SUMMARY\n"
            + "=" * 55 + "\n"
            + f"Execution date: {datetime.now()}\n"
            + "Execution status: SUCCESS\n"
            + f"Raw records: {total_raw:,}\n"
            + f"Valid records: {total_valid:,}\n"
            + f"Invalid records: {total_invalid:,}\n"
            + f"Incomplete records: {total_incomplete:,}\n"
            + f"Rejected records: {total_rejected:,}\n"
            + f"Quality issues: {len(quality_report):,}\n"
            + f"Acceptance rate: {acceptance_rate:.2f}%\n"
            + f"Execution time: {elapsed:.2f} seconds\n"
            + "=" * 55 + "\n"
        )

        summary_path = (
            REPORTS_DIR / "etl_execution_summary.txt"
        )

        summary_path.write_text(
            execution_summary,
            encoding="utf-8"
        )

        print("\n" + execution_summary)

        print(
            processing_summary.to_string(index=False)
        )

        logger.info(
            "ETL pipeline completed successfully"
        )

        print(f"\nCleaned datasets: {CLEANED_DIR}")
        print(f"Reports: {REPORTS_DIR}")

        return cleaned

    except Exception:

        logger.exception("ETL PIPELINE FAILED")

        raise


if __name__ == "__main__":

    run_pipeline()
