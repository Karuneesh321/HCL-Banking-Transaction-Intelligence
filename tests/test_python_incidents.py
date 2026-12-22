"""Controlled live incident simulations without modifying source CSVs."""

import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "src" / "etl"))
sys.path.insert(0, str(ROOT / "src" / "detection"))

from clean_data import clean_all_datasets
from detection_rules import detect_r03



if __package__:
    from .python_pipeline_fixture import build_workspace
else:
    from python_pipeline_fixture import build_workspace

class TestPythonIncidents(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.fixture_root = build_workspace(cls.addClassCleanup, detection=False)

        cls.baseline = {
            name: pd.read_csv(
                cls.fixture_root / "data" / "cleaned" / f"{name}.csv",
                dtype=str,
                keep_default_na=False
            )
            for name in [
                "Customers",
                "Branches",
                "Accounts",
                "Transactions"
            ]
        }

    def fresh_datasets(self):

        datasets = {
            name: df.copy(deep=True)
            for name, df in self.baseline.items()
        }

        datasets["Transactions"] = (
            datasets["Transactions"].iloc[:1].copy()
        )

        return datasets

    def test_01_duplicate_transaction_three_times(self):

        datasets = self.fresh_datasets()

        original = datasets["Transactions"].copy()

        transaction_id = original.iloc[0]["transaction_id"]

        datasets["Transactions"] = pd.concat(
            [original, original, original],
            ignore_index=True
        )

        cleaned, quality, summary, rejected = (
            clean_all_datasets(datasets)
        )

        retained = cleaned["Transactions"]

        self.assertEqual(len(retained), 1)
        self.assertEqual(len(rejected), 2)

        self.assertEqual(
            retained.iloc[0]["transaction_id"],
            transaction_id
        )

        print("\nINC-01: Duplicate transaction ID")
        print("Input records: 3")
        print("Valid records retained: 1")
        print("Duplicate records quarantined: 2")
        print("RESULT: PASS")

    def test_02_missing_account_id(self):

        datasets = self.fresh_datasets()

        datasets["Transactions"].loc[
            :, "account_id"
        ] = ""

        cleaned, quality, summary, rejected = (
            clean_all_datasets(datasets)
        )

        self.assertEqual(
            len(cleaned["Transactions"]), 0
        )

        self.assertEqual(len(rejected), 1)

        self.assertEqual(
            str(rejected.iloc[0]["classification"]).lower(),
            "incomplete"
        )

        print("\nINC-02: Missing account ID")
        print("Input records: 1")
        print("Valid records retained: 0")
        print("Incomplete records quarantined: 1")
        print("RESULT: PASS")

    def test_03_negative_transaction_amount(self):

        datasets = self.fresh_datasets()

        datasets["Transactions"].loc[
            :, "transaction_amount"
        ] = "-5000.00"

        cleaned, quality, summary, rejected = (
            clean_all_datasets(datasets)
        )

        self.assertEqual(
            len(cleaned["Transactions"]), 0
        )

        self.assertEqual(len(rejected), 1)

        self.assertEqual(
            str(rejected.iloc[0]["classification"]).lower(),
            "invalid"
        )

        print("\nINC-03: Negative transaction amount")
        print("Transaction amount: INR -5000")
        print("Valid records retained: 0")
        print("Invalid records quarantined: 1")
        print("Action: Review possible refund or reversal")
        print("RESULT: PASS")

    def test_04_excessive_daily_transactions(self):

        template = self.baseline[
            "Transactions"
        ].iloc[0].to_dict()

        records = []

        for number in range(25):

            row = template.copy()

            row["transaction_id"] = f"INC{number + 1:06d}"
            row["account_id"] = "ACC000003"
            row["transaction_date"] = "2026-11-25"
            row["transaction_time"] = f"10:{number:02d}:00"
            row["transaction_amount"] = 1000.0
            row["transaction_type"] = "Debit"
            row["transaction_status"] = "Success"

            records.append(row)

        transactions = pd.DataFrame(records)

        transactions["timestamp"] = pd.to_datetime(
            transactions["transaction_date"]
            + " "
            + transactions["transaction_time"]
        )

        alerts = pd.DataFrame(
            detect_r03(transactions)
        )

        self.assertEqual(len(alerts), 15)

        self.assertTrue(
            alerts["rule_id"].eq("R03").all()
        )

        expected_ids = set(
            transactions.iloc[10:]["transaction_id"]
        )

        self.assertEqual(
            set(alerts["transaction_id"]),
            expected_ids
        )

        print("\nINC-04: Excessive daily transactions")
        print("Transactions in one day: 25")
        print("Daily threshold: 10")
        print("Expected R03 alerts: 15")
        print("Actual R03 alerts:", len(alerts))
        print("RESULT: PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
