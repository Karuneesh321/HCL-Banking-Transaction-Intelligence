"""Automated integration checks for the Python ETL outputs."""

import unittest
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEANED = ROOT / "data" / "cleaned"
REPORTS = ROOT / "data" / "reports"

EXPECTED_RAW = {
    "Customers": 1000,
    "Branches": 20,
    "Accounts": 1200,
    "Transactions": 30000,
}

EXPECTED_CLEANED = {
    "Customers": 1000,
    "Branches": 20,
    "Accounts": 1190,
    "Transactions": 29561,
}

PRIMARY_KEYS = {
    "Customers": "customer_id",
    "Branches": "branch_id",
    "Accounts": "account_id",
    "Transactions": "transaction_id",
}

SCHEMAS = {
    "Customers": [
        "customer_id", "customer_name", "email",
        "phone_number", "city", "state",
        "registration_date"
    ],
    "Branches": [
        "branch_id", "branch_name", "city",
        "state", "branch_manager"
    ],
    "Accounts": [
        "account_id", "customer_id", "branch_name",
        "branch_id", "account_type", "account_open_date",
        "account_status", "available_balance"
    ],
    "Transactions": [
        "transaction_id", "account_id",
        "transaction_date", "transaction_time",
        "transaction_type", "transaction_amount",
        "transaction_mode", "merchant_name",
        "transaction_location", "transaction_status"
    ],
}



if __package__:
    from .python_pipeline_fixture import build_workspace
else:
    from python_pipeline_fixture import build_workspace

class TestPythonETL(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.fixture_root = build_workspace(cls.addClassCleanup, detection=False)
        cls.raw = {
            name: pd.read_csv(
                cls.fixture_root / "data" / "raw" / f"{name}.csv", dtype=str
            )
            for name in EXPECTED_RAW
        }

        cls.cleaned = {
            name: pd.read_csv(
                cls.fixture_root / "data" / "cleaned" / f"{name}.csv", dtype=str
            )
            for name in EXPECTED_CLEANED
        }

        cls.customers = cls.cleaned["Customers"]
        cls.branches = cls.cleaned["Branches"]
        cls.accounts = cls.cleaned["Accounts"]
        cls.transactions = cls.cleaned["Transactions"]

        cls.summary = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "processing_summary.csv"
        )

        cls.quarantine = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "quarantined_records.csv"
        )

        cls.quality = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "data_quality_report.csv"
        )

    def test_01_raw_dataset_availability(self):
        for name in EXPECTED_RAW:
            with self.subTest(dataset=name):
                self.assertTrue(
                    (self.fixture_root / "data" / "raw" / f"{name}.csv").is_file()
                )

    def test_02_raw_record_counts(self):
        for name, expected in EXPECTED_RAW.items():
            with self.subTest(dataset=name):
                self.assertEqual(
                    len(self.raw[name]), expected
                )

    def test_03_dataset_schema_validation(self):
        for name, columns in SCHEMAS.items():
            with self.subTest(dataset=name):
                self.assertEqual(
                    list(self.raw[name].columns),
                    columns
                )
                self.assertEqual(
                    list(self.cleaned[name].columns),
                    columns
                )

    def test_04_cleaned_record_counts(self):
        for name, expected in EXPECTED_CLEANED.items():
            with self.subTest(dataset=name):
                self.assertEqual(
                    len(self.cleaned[name]), expected
                )

    def test_05_primary_key_uniqueness(self):
        for name, key in PRIMARY_KEYS.items():
            with self.subTest(dataset=name):
                self.assertTrue(
                    self.cleaned[name][key].is_unique
                )

    def test_06_missing_primary_keys(self):
        for name, key in PRIMARY_KEYS.items():
            with self.subTest(dataset=name):
                values = self.cleaned[name][key]
                self.assertFalse(values.isna().any())
                self.assertTrue(
                    values.str.strip().ne("").all()
                )

    def test_07_customer_foreign_keys(self):
        self.assertTrue(
            self.accounts["customer_id"].isin(
                self.customers["customer_id"]
            ).all()
        )

    def test_08_branch_foreign_keys(self):
        self.assertTrue(
            self.accounts["branch_id"].isin(
                self.branches["branch_id"]
            ).all()
        )

    def test_09_account_foreign_keys(self):
        self.assertTrue(
            self.transactions["account_id"].isin(
                self.accounts["account_id"]
            ).all()
        )

    def test_10_positive_transaction_amounts(self):
        amounts = pd.to_numeric(
            self.transactions["transaction_amount"],
            errors="coerce"
        )

        self.assertTrue(np.isfinite(amounts).all())
        self.assertTrue((amounts > 0).all())

    def test_11_nonnegative_account_balances(self):
        balances = pd.to_numeric(
            self.accounts["available_balance"],
            errors="coerce"
        )

        self.assertTrue(np.isfinite(balances).all())
        self.assertTrue((balances >= 0).all())

    def test_12_transaction_date_standardization(self):
        dates = self.transactions["transaction_date"]

        self.assertTrue(
            dates.str.fullmatch(
                r"\d{4}-\d{2}-\d{2}"
            ).fillna(False).all()
        )

        parsed = pd.to_datetime(
            dates,
            format="%Y-%m-%d",
            errors="coerce"
        )

        self.assertFalse(parsed.isna().any())

    def test_13_transaction_time_standardization(self):
        times = self.transactions["transaction_time"]

        self.assertTrue(
            times.str.fullmatch(
                r"\d{2}:\d{2}:\d{2}"
            ).fillna(False).all()
        )

        parsed = pd.to_datetime(
            times,
            format="%H:%M:%S",
            errors="coerce"
        )

        self.assertFalse(parsed.isna().any())

    def test_14_transaction_type_validation(self):
        self.assertTrue(
            self.transactions["transaction_type"].isin(
                ["Credit", "Debit"]
            ).all()
        )

    def test_15_transaction_status_validation(self):
        self.assertTrue(
            self.transactions["transaction_status"].isin(
                ["Success", "Failed", "Pending"]
            ).all()
        )

    def test_16_record_reconciliation(self):
        summary = self.summary

        self.assertTrue(
            (
                summary["raw_records"]
                == summary["valid_records"]
                + summary["rejected_records"]
            ).all()
        )

        self.assertTrue(
            (
                summary["rejected_records"]
                == summary["invalid_records"]
                + summary["incomplete_records"]
            ).all()
        )

        self.assertEqual(
            summary["raw_records"].sum(), 32220
        )

        self.assertEqual(
            summary["valid_records"].sum(), 31771
        )

        self.assertEqual(
            summary["rejected_records"].sum(), 449
        )

    def test_17_quarantined_records(self):
        self.assertEqual(len(self.quarantine), 449)

        self.assertTrue(
            {
                "dataset",
                "record_id",
                "classification",
                "reason"
            }.issubset(self.quarantine.columns)
        )

        self.assertFalse(
            self.quarantine["reason"].isna().any()
        )

    def test_18_data_quality_report(self):
        self.assertEqual(len(self.quality), 494)

        self.assertTrue(
            {
                "dataset",
                "record_id",
                "column",
                "original_value",
                "issue",
                "action"
            }.issubset(self.quality.columns)
        )

    def test_19_branch_name_consistency(self):
        branch_mapping = self.branches.set_index(
            "branch_id"
        )["branch_name"]

        expected_names = self.accounts[
            "branch_id"
        ].map(branch_mapping)

        self.assertTrue(
            (
                self.accounts["branch_name"]
                == expected_names
            ).all()
        )

    def test_20_account_opening_date_validation(self):
        opening_dates = self.accounts.set_index(
            "account_id"
        )["account_open_date"]

        transaction_dates = pd.to_datetime(
            self.transactions["transaction_date"],
            errors="coerce"
        )

        account_dates = pd.to_datetime(
            self.transactions["account_id"].map(
                opening_dates
            ),
            errors="coerce"
        )

        self.assertFalse(account_dates.isna().any())

        self.assertTrue(
            (transaction_dates >= account_dates).all()
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
